"""
============================================================
Aditya AI — Assistant Core
The central brain: ties together voice, AI, automation,
memory, and GUI communication.
============================================================
"""

import threading
import queue
import time
from loguru import logger
from PyQt6.QtCore import QObject, pyqtSignal

import config
from voice.listener import VoiceListener
from voice.speaker import Speaker
from ai.provider import AIProvider
from memory.manager import MemoryManager
from automation.dispatcher import CommandDispatcher
from utils.helpers import clean_text


class AssistantCore(QObject):
    """
    Central orchestrator for Aditya AI.
    Manages all subsystems and routes commands.
    """

    # ── Qt Signals (for GUI updates) ─────────────────────────
    message_received = pyqtSignal(str, str)     # (role, content)
    status_changed = pyqtSignal(str)            # status text
    listening_started = pyqtSignal()
    listening_stopped = pyqtSignal()
    thinking_started = pyqtSignal()
    thinking_stopped = pyqtSignal()
    action_logged = pyqtSignal(str)             # action description
    confirmation_required = pyqtSignal(str, str)  # (action, details)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._running = False
        self._paused = False
        self._command_queue = queue.Queue()
        self._confirmation_event = threading.Event()
        self._confirmation_result = False

        # Initialize subsystems
        logger.info("Initializing memory manager...")
        self.memory = MemoryManager()

        logger.info("Initializing AI provider...")
        self.ai = AIProvider()

        logger.info("Initializing speaker...")
        self.speaker = Speaker()

        logger.info("Initializing command dispatcher...")
        self.dispatcher = CommandDispatcher(self)

        logger.info("Initializing voice listener...")
        self.listener = VoiceListener(self._on_voice_input)

        # Conversation history
        self._conversation: list[dict] = []

        logger.info("Assistant core initialized.")

    # ── Lifecycle ────────────────────────────────────────────

    def start(self):
        """Start the assistant and all background threads."""
        self._running = True
        logger.info("Starting assistant...")

        # Start voice listener
        if config.ALWAYS_LISTENING:
            threading.Thread(
                target=self.listener.start_listening,
                daemon=True,
                name="VoiceListener",
            ).start()

        # Start command processor
        threading.Thread(
            target=self._process_commands,
            daemon=True,
            name="CommandProcessor",
        ).start()

        self.status_changed.emit("Ready")
        logger.info("Assistant started successfully.")

        # Greet user
        self._enqueue_command("__greet__", source="system")

    def shutdown(self):
        """Gracefully shut down all subsystems."""
        logger.info("Shutting down assistant...")
        self._running = False
        self.listener.stop_listening()
        self.speaker.stop()
        self.memory.save()
        logger.info("Shutdown complete.")

    def pause(self):
        """Pause voice listening."""
        self._paused = True
        self.status_changed.emit("Paused")

    def resume(self):
        """Resume voice listening."""
        self._paused = False
        self.status_changed.emit("Ready")

    # ── Command Routing ──────────────────────────────────────

    def _enqueue_command(self, text: str, source: str = "voice"):
        """Add a command to the processing queue."""
        self._command_queue.put({"text": text, "source": source})

    def _process_commands(self):
        """Background thread: process commands from queue."""
        while self._running:
            try:
                cmd = self._command_queue.get(timeout=1.0)
                self._handle_command(cmd["text"], cmd["source"])
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Command processing error: {e}")
                self.error_occurred.emit(str(e))

    def _handle_command(self, text: str, source: str = "voice"):
        """
        Main command handler.
        Routes to AI → dispatcher → response.
        """
        # System greeting
        if text == "__greet__":
            greeting = self._build_greeting()
            self._respond(greeting, speak=True)
            return

        text = clean_text(text)
        if not text:
            return

        logger.info(f"[{source.upper()}] Command: {text}")
        self.message_received.emit("user", text)
        self.status_changed.emit("Thinking...")
        self.thinking_started.emit()

        # Add to conversation history
        self._conversation.append({"role": "user", "content": text})
        if len(self._conversation) > config.MAX_CONVERSATION_HISTORY * 2:
            self._conversation = self._conversation[-config.MAX_CONVERSATION_HISTORY * 2:]

        # Check for direct automation commands first
        action_result = self.dispatcher.try_dispatch(text)

        if action_result is not None:
            # Direct command executed
            self.thinking_stopped.emit()
            response = action_result
        else:
            # Route to AI with context
            response = self._ask_ai(text)

        self._respond(response, speak=(source == "voice"))

        # Save to memory
        self.memory.add_interaction(text, response)

    # ── Voice Input ──────────────────────────────────────────

    def _on_voice_input(self, text: str):
        """Callback from VoiceListener when speech is detected."""
        if self._paused or not self._running:
            return
        self.listening_stopped.emit()
        self._enqueue_command(text, source="voice")

    def process_text_input(self, text: str):
        """Handle text input from GUI chat box."""
        self._enqueue_command(text, source="text")

    # ── AI Integration ───────────────────────────────────────

    def _ask_ai(self, user_input: str) -> str:
        """Send user input to AI provider with full context."""
        try:
            # Build messages with history
            messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]

            # Add conversation history (last N turns)
            history = self._conversation[-config.MAX_CONVERSATION_HISTORY * 2:-1]
            messages.extend(history)

            # Add current input
            messages.append({"role": "user", "content": user_input})

            response = self.ai.chat(messages)

            # Add AI response to history
            self._conversation.append({"role": "assistant", "content": response})

            return response

        except Exception as e:
            logger.error(f"AI error: {e}")
            return f"I'm having trouble connecting to AI right now. Error: {e}"

    # ── Response ─────────────────────────────────────────────

    def _respond(self, text: str, speak: bool = True):
        """Emit response to GUI and optionally speak it."""
        self.thinking_stopped.emit()
        self.status_changed.emit("Ready")
        self.message_received.emit("assistant", text)

        if speak and text:
            # Speak in background to not block
            threading.Thread(
                target=self.speaker.speak,
                args=(text,),
                daemon=True,
                name="Speaker",
            ).start()

    # ── Confirmation Dialog ──────────────────────────────────

    def request_confirmation(self, action: str, details: str) -> bool:
        """
        Request user confirmation for dangerous actions.
        Blocks until user responds or timeout.
        """
        logger.warning(f"Confirmation required: {action}")
        self._confirmation_event.clear()
        self._confirmation_result = False
        self.confirmation_required.emit(action, details)

        # Wait for GUI response (max 30 seconds)
        self._confirmation_event.wait(timeout=config.CONFIRMATION_TIMEOUT)
        return self._confirmation_result

    def confirm_action(self, result: bool):
        """Called by GUI when user confirms or cancels."""
        self._confirmation_result = result
        self._confirmation_event.set()

    # ── Helpers ──────────────────────────────────────────────

    def _build_greeting(self) -> str:
        """Build a contextual greeting."""
        import datetime
        hour = datetime.datetime.now().hour
        if hour < 12:
            period = "morning"
        elif hour < 17:
            period = "afternoon"
        else:
            period = "evening"

        return (
            f"Good {period}, {config.USER_NAME}! "
            f"I'm {config.ASSISTANT_NAME}, your personal AI assistant. "
            f"I'm fully operational and ready to help. "
            f"You can speak to me or type your commands."
        )

    def get_status(self) -> dict:
        """Return current system status."""
        return {
            "running": self._running,
            "paused": self._paused,
            "ai_provider": self.ai.current_provider,
            "listening": self.listener.is_listening,
            "memory_count": self.memory.get_interaction_count(),
        }

    def switch_ai_provider(self, provider: str):
        """Switch AI provider (ollama/openai)."""
        self.ai.set_provider(provider)
        logger.info(f"Switched AI provider to: {provider}")
        self.action_logged.emit(f"AI provider switched to {provider}")

    def clear_conversation(self):
        """Clear conversation history."""
        self._conversation.clear()
        self.memory.clear_session()
        logger.info("Conversation history cleared.")
