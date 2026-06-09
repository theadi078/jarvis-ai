"""
============================================================
Aditya AI — Screen Manager
Take screenshots, analyze screen content,
detect active window, read screen text.
============================================================
"""

import os
from pathlib import Path
from datetime import datetime
from loguru import logger
import config


class ScreenManager:
    """Screen awareness: screenshots, OCR, visual analysis."""

    SCREENSHOT_DIR = config.LOGS_DIR / "screenshots"

    @classmethod
    def _ensure_dir(cls):
        cls.SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def take_screenshot(cls, filename: str = None) -> str:
        """Take a screenshot and save to disk."""
        cls._ensure_dir()
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{ts}.png"

        path = cls.SCREENSHOT_DIR / filename

        try:
            import mss
            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Primary monitor
                sct_img = sct.grab(monitor)
                mss.tools.to_png(sct_img.rgb, sct_img.size, output=str(path))
            logger.info(f"Screenshot saved: {path}")
            return str(path)
        except ImportError:
            # Fallback to pyautogui
            try:
                import pyautogui
                img = pyautogui.screenshot()
                img.save(str(path))
                return str(path)
            except Exception as e:
                logger.error(f"Screenshot error: {e}")
                return ""

    @classmethod
    def analyze_screen(cls, ai_provider) -> str:
        """Take screenshot and analyze with AI vision."""
        screenshot_path = cls.take_screenshot()
        if not screenshot_path:
            return "Could not take screenshot."

        prompt = (
            "You are analyzing a screenshot of a Windows PC. "
            "Describe what's on the screen: what application is open, "
            "what content is visible, and what the user appears to be doing. "
            "Be concise and specific."
        )
        result = ai_provider.analyze_image(screenshot_path, prompt)
        return f"📸 Screen Analysis:\n{result}"

    @classmethod
    def read_screen_text(cls) -> str:
        """
        Extract text from current screen using OCR.
        Requires pytesseract + Tesseract installed.
        """
        screenshot_path = cls.take_screenshot()
        if not screenshot_path:
            return "Could not take screenshot."

        try:
            import pytesseract
            from PIL import Image
            img = Image.open(screenshot_path)
            text = pytesseract.image_to_string(img)
            return f"Screen text:\n{text[:1000]}" if text.strip() else "No readable text found on screen."
        except ImportError:
            return "OCR not available. Install pytesseract and Tesseract-OCR."
        except Exception as e:
            return f"OCR error: {e}"

    @classmethod
    def get_active_window_info(cls) -> str:
        """Get info about the currently active window."""
        try:
            import win32gui
            import win32process
            import psutil

            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)

            proc = psutil.Process(pid)
            exe = proc.name()
            return f"Active window: '{title}' ({exe}, PID: {pid})"
        except Exception as e:
            return f"Active window info unavailable: {e}"

    @classmethod
    def open_screenshot(cls, path: str):
        """Open a screenshot with default viewer."""
        try:
            os.startfile(path)
        except Exception as e:
            logger.error(f"Open screenshot error: {e}")
