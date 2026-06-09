"""
============================================================
Aditya AI — Voice Listener
Handles microphone input, wake word detection,
speech recognition in English/Hindi/Hinglish.
============================================================
"""

import threading
import time
import queue
from loguru import logger

import config


class VoiceListener:
    """
    Always-on voice listener with wake word detection.
    Uses SpeechRecognition for STT.
    Supports: English, Hindi, Hinglish.
    """

    def __init__(self, callback):
        """
        Args:
            callback: Function called with recognized text (str)
        """
        self.callback = callback
        self.is_listening = False
        self._stop_event = threading.Event()
        self._recognizer = None
        self._microphone = None
        self._active_session = False  # True after wake word detected

        self._init_recognizer()

    def _init_recognizer(self):
        """Initialize speech recognition engine."""
        try:
            import speech_recognition as sr
            self._recognizer = sr.Recognizer()
            self._recognizer.energy_threshold = config.NOISE_THRESHOLD
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.pause_threshold = 0.8
            self._recognizer.phrase_threshold = 0.3
            self._sr = sr
            logger.info("Speech recognizer initialized.")
        except ImportError:
            logger.error("SpeechRecognition not installed. Voice disabled.")
            self._recognizer = None

    def start_listening(self):
        """Main listening loop — runs in background thread."""
        if not self._recognizer:
            logger.warning("Speech recognition unavailable.")
            return

        self.is_listening = True
        self._stop_event.clear()
        logger.info(f"Voice listener started. Wake words: {config.WAKE_WORDS}")

        try:
            with self._sr.Microphone() as source:
                logger.info("Adjusting for ambient noise...")
                self._recognizer.adjust_for_ambient_noise(source, duration=1)
                logger.info("Microphone ready. Listening for wake word...")

                while not self._stop_event.is_set():
                    try:
                        audio = self._recognizer.listen(
                            source,
                            timeout=1,
                            phrase_time_limit=config.PHRASE_LIMIT,
                        )
                        # Process in separate thread to keep listener responsive
                        threading.Thread(
                            target=self._process_audio,
                            args=(audio,),
                            daemon=True,
                        ).start()

                    except self._sr.WaitTimeoutError:
                        continue
                    except Exception as e:
                        logger.debug(f"Listen error: {e}")
                        time.sleep(0.1)

        except Exception as e:
            logger.error(f"Microphone error: {e}")
        finally:
            self.is_listening = False
            logger.info("Voice listener stopped.")

    def stop_listening(self):
        """Stop the listening loop."""
        self._stop_event.set()
        self.is_listening = False

    def _process_audio(self, audio):
        """Recognize speech and check for wake word or active session."""
        try:
            # Try English + Hindi (Hinglish works with en-IN)
            text = self._recognizer.recognize_google(
                audio,
                language=config.VOICE_LANGUAGE,
            ).lower().strip()

            if not text:
                return

            logger.debug(f"Heard: '{text}'")

            # Check for wake word
            if self._contains_wake_word(text):
                # Strip wake word from command
                command = self._strip_wake_word(text)
                self._active_session = True
                logger.info(f"Wake word detected! Command: '{command or '(empty)'}'")

                if command:
                    self.callback(command)
                else:
                    # Just wake word alone — assistant acknowledges
                    self.callback("__wake__")

            elif self._active_session:
                # Continue active conversation without needing wake word
                logger.info(f"Active session input: '{text}'")
                self.callback(text)

        except Exception as e:
            # Ignore recognition errors (background noise, etc.)
            logger.debug(f"Recognition error: {e}")

    def _contains_wake_word(self, text: str) -> bool:
        """Check if text contains any configured wake word."""
        for wake_word in config.WAKE_WORDS:
            if wake_word in text:
                return True
        return False

    def _strip_wake_word(self, text: str) -> str:
        """Remove wake word from the recognized text."""
        for wake_word in config.WAKE_WORDS:
            if wake_word in text:
                return text.replace(wake_word, "").strip(" ,.")
        return text

    def end_session(self):
        """End the active voice session (require wake word again)."""
        self._active_session = False

    def listen_once(self, timeout: int = 10) -> str | None:
        """
        Listen for a single phrase (for confirmation dialogs etc.)
        Returns recognized text or None.
        """
        if not self._recognizer:
            return None
        try:
            with self._sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self._recognizer.listen(source, timeout=timeout, phrase_time_limit=8)
                text = self._recognizer.recognize_google(
                    audio, language=config.VOICE_LANGUAGE
                ).lower().strip()
                return text
        except Exception as e:
            logger.debug(f"listen_once error: {e}")
            return None
