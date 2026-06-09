"""
============================================================
Aditya AI — Speaker (Text-to-Speech)
Natural voice responses using pyttsx3.
============================================================
"""

import re
import threading
from loguru import logger
import config


class Speaker:
    """
    Text-to-speech engine.
    Strips markdown, speaks cleanly, supports interruption.
    """

    def __init__(self):
        self._engine = None
        self._lock = threading.Lock()
        self._speaking = False
        self._init_engine()

    def _init_engine(self):
        """Initialize pyttsx3 TTS engine."""
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", config.VOICE_RATE)
            self._engine.setProperty("volume", config.VOICE_VOLUME)

            # Select a good voice (prefer female/natural)
            voices = self._engine.getProperty("voices")
            chosen = None
            for v in voices:
                name = v.name.lower()
                # Prefer Zira (Windows female) or David
                if "zira" in name or "hazel" in name:
                    chosen = v.id
                    break
            if not chosen and voices:
                chosen = voices[0].id
            if chosen:
                self._engine.setProperty("voice", chosen)

            logger.info(f"TTS initialized. Voice: {chosen}")
        except Exception as e:
            logger.error(f"TTS init failed: {e}")
            self._engine = None

    def speak(self, text: str):
        """Convert text to speech (blocking)."""
        if not self._engine or not text:
            return

        clean = self._clean_for_speech(text)
        if not clean:
            return

        with self._lock:
            try:
                self._speaking = True
                self._engine.say(clean)
                self._engine.runAndWait()
            except Exception as e:
                logger.error(f"TTS error: {e}")
            finally:
                self._speaking = False

    def stop(self):
        """Stop current speech."""
        if self._engine and self._speaking:
            try:
                self._engine.stop()
            except Exception:
                pass

    @property
    def is_speaking(self) -> bool:
        return self._speaking

    @staticmethod
    def _clean_for_speech(text: str) -> str:
        """
        Remove markdown and other non-speakable formatting.
        """
        # Remove markdown headers
        text = re.sub(r"#{1,6}\s+", "", text)
        # Remove bold/italic
        text = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"\1", text)
        # Remove inline code
        text = re.sub(r"`{1,3}[^`]*`{1,3}", "code block", text)
        # Remove URLs
        text = re.sub(r"https?://\S+", "link", text)
        # Remove bullet points
        text = re.sub(r"^\s*[-*•]\s+", "", text, flags=re.MULTILINE)
        # Remove numbered lists
        text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text).strip()
        # Limit length for TTS (avoid reading an essay)
        if len(text) > 500:
            text = text[:500] + "... and more."
        return text

    def set_rate(self, rate: int):
        """Set speech rate (words per minute)."""
        if self._engine:
            self._engine.setProperty("rate", rate)

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)."""
        if self._engine:
            self._engine.setProperty("volume", max(0.0, min(1.0, volume)))
