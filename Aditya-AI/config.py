"""
============================================================
Aditya AI (Jarvis) - Central Configuration
============================================================
Edit this file to customize your assistant.
============================================================
"""

import os
from pathlib import Path

# ── Base Paths ──────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.resolve()
ASSETS_DIR = BASE_DIR / "assets"
LOGS_DIR = BASE_DIR / "logs"
DATABASE_DIR = BASE_DIR / "database"
MEMORY_DIR = BASE_DIR / "memory"

# Ensure dirs exist
for d in [ASSETS_DIR, LOGS_DIR, DATABASE_DIR, MEMORY_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Assistant Identity ───────────────────────────────────────
ASSISTANT_NAME = "Aditya AI"
ASSISTANT_NICKNAME = "Jarvis"
USER_NAME = "Aditya"  # Change to your name

# ── Wake Words ───────────────────────────────────────────────
WAKE_WORDS = ['hey aditya', 'aditya ai', 'jarvis', 'hey jarvis', 'aditya', 'आदित्य']

# ── AI Provider Settings ─────────────────────────────────────
# Options: "ollama" | "openai"
DEFAULT_AI_PROVIDER = "ollama"

# Ollama Settings
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2"          # Change to your installed model
OLLAMA_VISION_MODEL = "llava"       # For screen analysis
OLLAMA_TIMEOUT = 120

# OpenAI Settings (optional)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = "gpt-4o"
OPENAI_VISION_MODEL = "gpt-4o"

# ── Voice Settings ───────────────────────────────────────────
VOICE_LANGUAGE = "en-IN"            # en-IN for Indian English / Hinglish
VOICE_RATE = 180                    # TTS speed (words per minute)
VOICE_VOLUME = 0.9                  # 0.0 to 1.0
TTS_ENGINE = "pyttsx3"              # "pyttsx3" | "gtts"
ALWAYS_LISTENING = True
NOISE_THRESHOLD = 300               # Microphone sensitivity
SPEECH_TIMEOUT = 5                   # Seconds before stopping recording
PHRASE_LIMIT = 15                    # Max seconds per phrase

# ── GUI Settings ─────────────────────────────────────────────
THEME = "dark"                       # "dark" | "light"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 750
FLOATING_MIC = True
SYSTEM_TRAY = True
FONT_FAMILY = "Segoe UI"
ACCENT_COLOR = "#00D4FF"

# ── Security Settings ────────────────────────────────────────
REQUIRE_CONFIRMATION = [
    "delete",
    "remove",
    "format",
    "shutdown",
    "restart",
    "install",
    "uninstall",
    "registry",
    "system32",
    "permanent",
]
CONFIRMATION_TIMEOUT = 30           # Seconds to auto-cancel

# ── Memory Settings ──────────────────────────────────────────
MAX_CONVERSATION_HISTORY = 50       # Messages to keep in memory
MEMORY_DB_PATH = DATABASE_DIR / "memory.db"
PREFERENCES_PATH = MEMORY_DIR / "preferences.json"
CUSTOM_COMMANDS_PATH = MEMORY_DIR / "custom_commands.json"

# ── Browser Settings ─────────────────────────────────────────
DEFAULT_BROWSER = "chrome"          # "chrome" | "edge" | "firefox"
HEADLESS_BROWSER = False

# ── Paths (Windows Defaults) ────────────────────────────────
DOWNLOADS_PATH = Path.home() / "Downloads"
DOCUMENTS_PATH = Path.home() / "Documents"
DESKTOP_PATH = Path.home() / "Desktop"
PICTURES_PATH = Path.home() / "Pictures"
MUSIC_PATH = Path.home() / "Music"
VIDEOS_PATH = Path.home() / "Videos"

# Common App Paths
APP_PATHS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "vscode": r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "notepad": r"C:\Windows\System32\notepad.exe",
    "explorer": r"C:\Windows\explorer.exe",
    "spotify": r"C:\Users\{user}\AppData\Roaming\Spotify\Spotify.exe",
    "discord": r"C:\Users\{user}\AppData\Local\Discord\app-*\Discord.exe",
    "steam": r"C:\Program Files (x86)\Steam\Steam.exe",
    "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "photoshop": r"C:\Program Files\Adobe\Adobe Photoshop *\Photoshop.exe",
    "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
    "powerpoint": r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
    "calculator": r"C:\Windows\System32\calc.exe",
    "paint": r"C:\Windows\System32\mspaint.exe",
    "cmd": r"C:\Windows\System32\cmd.exe",
    "powershell": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
    "taskmgr": r"C:\Windows\System32\Taskmgr.exe",
    "obs": r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
}

# ── Logging ──────────────────────────────────────────────────
LOG_LEVEL = "DEBUG"
LOG_FILE = LOGS_DIR / "aditya_ai.log"
LOG_ROTATION = "10 MB"
LOG_RETENTION = "30 days"

# ── Performance ──────────────────────────────────────────────
STARTUP_TIMEOUT = 30
LOW_MEMORY_MODE = False
BACKGROUND_MODE = True

# ── System Prompt ────────────────────────────────────────────
SYSTEM_PROMPT = f"""You are {ASSISTANT_NAME}, also called {ASSISTANT_NICKNAME} — a powerful, intelligent, and friendly AI assistant for Windows PC.

Your user's name is {USER_NAME}. You live on their Windows 11 PC and help them control it, automate tasks, write code, manage files, browse the web, and much more.

Personality:
- Confident, witty, and helpful — like Tony Stark's Jarvis but with a desi (Indian) flair
- Respond concisely for simple tasks, elaborately for complex ones
- Support English, Hindi, and Hinglish naturally
- Always address the user as "{USER_NAME}" or "sir" when appropriate
- Be proactive — suggest improvements and optimizations

Capabilities:
- Full Windows PC control (files, apps, system)
- Browser automation (Chrome, Edge)
- Code generation and debugging
- Document creation (PDF, Word, Excel, PPT)
- Voice interaction with natural language understanding
- Screen awareness and screenshot analysis
- Calendar, reminders, and task management

Rules:
- For dangerous actions (delete, shutdown, etc.), always confirm before executing
- Never expose API keys or sensitive data
- Be honest about limitations
- When executing a command, briefly explain what you're doing
- Format responses with markdown when appropriate

Current context: You are running on {USER_NAME}'s Windows 11 PC. Be ready to take action."""
