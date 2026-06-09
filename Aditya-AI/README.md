# ⚡ Aditya AI (Jarvis)
### Your Personal Windows AI Assistant

A full Jarvis-style AI assistant for Windows 11 with voice control, PC automation, browser control, file management, coding assistance, and a modern dark UI.

---

## 🚀 Quick Start

```bash
# 1. Clone / extract the project
# 2. Run setup (creates venv + installs packages)
setup.bat

# 3. Start Ollama (for local AI)
ollama serve
ollama pull llama3.2

# 4. Launch Aditya AI
start.bat
# or: python main.py
```

---

## 🎙️ Wake Words
- **"Hey Aditya"**
- **"Aditya AI"**
- **"Jarvis"**

---

## 💬 Example Commands

| Command | What it does |
|---|---|
| `Open Chrome` | Launches Google Chrome |
| `Search YouTube for lo-fi music` | Opens YouTube search |
| `Create a folder called Projects` | Creates folder on Desktop |
| `Move all PDFs from Downloads to Documents` | Moves files |
| `Take a screenshot` | Saves screenshot |
| `What's my CPU usage?` | Shows system stats |
| `Shutdown my PC` | Shuts down (with confirmation) |
| `Open VS Code` | Launches VS Code |
| `Search for Python tutorials` | Google search |
| `What time is it?` | Current time |

---

## ⚙️ Configuration

Edit `config.py` to change:
- `USER_NAME` — your name
- `OLLAMA_MODEL` — e.g. `llama3.2`, `mistral`, `phi3`
- `DEFAULT_AI_PROVIDER` — `ollama` or `openai`
- `OPENAI_API_KEY` — paste your key (or set env var)
- `WAKE_WORDS` — customize wake words
- `VOICE_RATE` — TTS speed

---

## 📁 Project Structure

```
Aditya-AI/
├── main.py              # Entry point
├── config.py            # All settings
├── requirements.txt
├── setup.bat
├── start.bat
├── assistant/
│   └── core.py          # Central brain
├── voice/
│   ├── listener.py      # Speech recognition
│   └── speaker.py       # Text-to-speech
├── ai/
│   └── provider.py      # Ollama + OpenAI
├── automation/
│   ├── dispatcher.py    # NLP command router
│   ├── system.py        # Shutdown/volume/stats
│   ├── apps.py          # Open/close apps
│   ├── files.py         # File management
│   ├── screen.py        # Screenshots/OCR
│   └── productivity.py  # Notes/docs/todos
├── browser/
│   └── controller.py    # Web browsing
├── memory/
│   └── manager.py       # SQLite memory
├── gui/
│   └── main_window.py   # PyQt6 dark UI
└── utils/
    └── helpers.py
```

---

## 🔧 Requirements

- Windows 11
- Python 3.13+
- [Ollama](https://ollama.ai) (for local AI)
- Microphone (for voice)
- Optional: OpenAI API key

---

## 🛡️ Security

Dangerous actions (**delete, shutdown, restart, registry changes**) always require a confirmation dialog before execution.

---

## 📝 License

Personal use. Built by Aditya.
