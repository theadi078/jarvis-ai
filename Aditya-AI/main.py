"""
============================================================
Aditya AI (Jarvis) - Main Entry Point
============================================================
Run this file to launch the assistant:
    python main.py
============================================================
"""

import sys
import os
import threading
import signal
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).parent))

from loguru import logger
from config import LOG_FILE, LOG_LEVEL, LOG_ROTATION, LOG_RETENTION, ASSISTANT_NAME

# ── Configure Logger ─────────────────────────────────────────
logger.remove()
logger.add(
    sys.stderr,
    level=LOG_LEVEL,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
    colorize=True,
)
logger.add(
    str(LOG_FILE),
    level="DEBUG",
    rotation=LOG_ROTATION,
    retention=LOG_RETENTION,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
)


def check_dependencies():
    """
    Check dependencies before startup.
    Critical packages block startup. Optional ones just warn.
    """
    # (module_to_import, pip_package_name, is_critical)
    packages = [
        ("PyQt6",              "PyQt6",            True),
        ("psutil",             "psutil",           True),
        ("loguru",             "loguru",           True),
        ("speech_recognition", "SpeechRecognition", False),
        ("pyttsx3",            "pyttsx3",          False),
        ("sqlalchemy",         "SQLAlchemy",       False),
    ]

    missing_critical = []
    missing_optional = []

    for module, package, critical in packages:
        try:
            __import__(module)
        except ImportError:
            if critical:
                missing_critical.append(package)
            else:
                missing_optional.append(package)

    if missing_optional:
        logger.warning(
            f"Optional packages not installed: {', '.join(missing_optional)} — "
            "some features may be limited. Run: pip install -r requirements.txt"
        )

    if missing_critical:
        logger.error(f"Critical packages missing: {', '.join(missing_critical)}")
        logger.error("Run: pip install -r requirements.txt")
        return False

    return True


def main():
    """Application entry point."""
    logger.info(f"{'='*60}")
    logger.info(f"  {ASSISTANT_NAME} — Starting up...")
    logger.info(f"{'='*60}")

    if not check_dependencies(): 
        sys.exit(1)

    # Import Qt application (must be after dependency check)
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt

    from gui.main_window import MainWindow
    from assistant.core import AssistantCore

    app = QApplication(sys.argv)
    app.setApplicationName(ASSISTANT_NAME)
    app.setApplicationVersion("1.0.0")
    app.setStyle("Fusion")

    # Create and initialize assistant core
    logger.info("Initializing assistant core...")
    assistant = AssistantCore()

    # Create and show main window
    logger.info("Launching GUI...")
    window = MainWindow(assistant)
    window.show()

    # Handle Ctrl+C gracefully
    def handle_sigint(*args):
        logger.info("Received interrupt signal. Shutting down...")
        assistant.shutdown()
        app.quit()

    signal.signal(signal.SIGINT, handle_sigint)

    # Start assistant in background
    assistant.start()

    logger.info(f"{ASSISTANT_NAME} is ready!")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
