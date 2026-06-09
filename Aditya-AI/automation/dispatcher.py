"""
============================================================
Aditya AI — Command Dispatcher
Parses natural language commands and routes them to
the correct automation module.
============================================================
"""

import re
from loguru import logger
from typing import Optional


class CommandDispatcher:
    """
    Pattern-based NLP command router.
    Tries to match user input to known automation commands.
    Falls through to AI if no pattern matches.
    """

    def __init__(self, core):
        """
        Args:
            core: AssistantCore instance (for access to all subsystems)
        """
        self.core = core
        self._patterns = self._build_patterns()
        logger.info(f"Command dispatcher ready. {len(self._patterns)} patterns loaded.")

    def try_dispatch(self, text: str) -> Optional[str]:
        """
        Try to match and execute a direct command.

        Returns:
            Response string if command matched and executed.
            None if no pattern matched (falls through to AI).
        """
        text_lower = text.lower().strip()

        for pattern, handler in self._patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                logger.info(f"Dispatching: pattern='{pattern[:40]}...' handler={handler.__name__}")
                try:
                    return handler(text, match)
                except Exception as e:
                    logger.error(f"Handler error ({handler.__name__}): {e}")
                    return f"I encountered an error: {e}"

        return None  # No pattern matched → let AI handle it

    # ── Pattern Registry ──────────────────────────────────────

    def _build_patterns(self) -> list:
        """Build list of (regex_pattern, handler) tuples."""
        return [
            # ── System Commands ──────────────────────────────
            (r"\b(shutdown|shut down|power off)\b.*\bpc\b|\bshutdown\b", self._handle_shutdown),
            (r"\b(restart|reboot)\b.*\b(pc|computer|windows)\b", self._handle_restart),
            (r"\b(sleep|hibernate)\b.*\b(pc|computer)\b", self._handle_sleep),
            (r"\block\b.*\b(screen|pc|computer)\b|\block screen\b", self._handle_lock),
            (r"\b(volume|sound)\b.*\b(up|increase|louder|raise)\b|\bincrease volume\b", self._handle_volume_up),
            (r"\b(volume|sound)\b.*\b(down|decrease|lower|mute)\b|\blower volume\b|\bmute\b", self._handle_volume_down),
            (r"\bset volume\b.*?(\d+)", self._handle_set_volume),
            (r"\b(battery|charge)\b.*\bstatus\b|\bhow.*battery\b", self._handle_battery),
            (r"\b(cpu|processor)\b.*\b(usage|status|speed)\b|\bcpu\b", self._handle_cpu),
            (r"\b(ram|memory)\b.*\b(usage|status)\b|\bram usage\b", self._handle_ram),
            (r"\bsystem\b.*\binfo\b|\bsystem info\b|\bpc status\b", self._handle_system_info),

            # ── App Control ──────────────────────────────────
            (r"\b(open|launch|start)\b\s+(chrome|google chrome)\b", self._handle_open_chrome),
            (r"\b(open|launch|start)\b\s+(edge|microsoft edge)\b", self._handle_open_edge),
            (r"\b(open|launch|start)\b\s+(firefox)\b", self._handle_open_firefox),
            (r"\b(open|launch|start)\b\s+(vs\s*code|visual studio code|vscode)\b", self._handle_open_vscode),
            (r"\b(open|launch|start)\b\s+(notepad)\b", self._handle_open_notepad),
            (r"\b(open|launch|start)\b\s+(spotify)\b", self._handle_open_spotify),
            (r"\b(open|launch|start)\b\s+(discord)\b", self._handle_open_discord),
            (r"\b(open|launch|start)\b\s+(steam)\b", self._handle_open_steam),
            (r"\b(open|launch|start)\b\s+(calculator|calc)\b", self._handle_open_calculator),
            (r"\b(open|launch|start)\b\s+(task manager|taskmgr)\b", self._handle_open_taskmgr),
            (r"\b(open|launch|start)\b\s+(file explorer|explorer)\b", self._handle_open_explorer),
            (r"\b(open|launch|start)\b\s+(paint)\b", self._handle_open_paint),
            (r"\b(open|launch|start)\b\s+(cmd|command prompt)\b", self._handle_open_cmd),
            (r"\b(open|launch|start)\b\s+(powershell)\b", self._handle_open_powershell),
            (r"\b(close|quit|exit)\b\s+(.+)", self._handle_close_app),
            (r"\b(open|launch|start)\b\s+(.+?)(?:\s+app|\s+application)?\s*$", self._handle_open_generic_app),

            # ── Browser Automation ───────────────────────────
            (r"\b(search|google)\b\s+(.+?)(?:\s+on\s+google)?\s*$", self._handle_google_search),
            (r"\bsearch\s+youtube\b.*?for\s+(.+)|\byoutube\b.*?\bsearch\b.*?(.+)", self._handle_youtube_search),
            (r"\bopen\s+youtube\b", self._handle_open_youtube),
            (r"\bopen\s+gmail\b", self._handle_open_gmail),
            (r"\bopen\s+chatgpt\b", self._handle_open_chatgpt),
            (r"\bopen\s+(https?://\S+|www\.\S+|\S+\.\S+)", self._handle_open_url),
            (r"\bgo\s+to\s+(https?://\S+|www\.\S+|\S+\.\S+)", self._handle_open_url),

            # ── File System ──────────────────────────────────
            (r"\b(create|make|new)\s+(folder|directory)\s+(?:called\s+|named\s+)?(.+)", self._handle_create_folder),
            (r"\b(create|make|new)\s+(file)\s+(?:called\s+|named\s+)?(.+)", self._handle_create_file),
            (r"\bopen\s+(folder|directory)\s+(.+)", self._handle_open_folder),
            (r"\bopen\s+(?:my\s+)?(downloads|documents|desktop|pictures|music|videos)\b", self._handle_open_special_folder),
            (r"\b(search|find|look for)\s+(files?|folders?)\s+(?:named\s+|called\s+)?(.+)", self._handle_search_files),
            (r"\bmove\s+(.+?)\s+to\s+(.+)", self._handle_move_files),
            (r"\bcopy\s+(.+?)\s+to\s+(.+)", self._handle_copy_files),
            (r"\bdelete\s+(.+)", self._handle_delete_files),
            (r"\brename\s+(.+?)\s+to\s+(.+)", self._handle_rename),
            (r"\btake\s+(?:a\s+)?screenshot\b", self._handle_screenshot),
            (r"\banalyze\s+(?:my\s+)?screen\b|\bwhat.{0,10}screen\b", self._handle_analyze_screen),

            # ── Productivity ─────────────────────────────────
            (r"\bcreate\s+(?:a\s+)?(?:new\s+)?note\b(.+)?", self._handle_create_note),
            (r"\bcreate\s+(?:a\s+)?to[\s-]?do\b(.+)?|\badd\s+task\b(.+)?", self._handle_create_todo),
            (r"\bremind\s+me\s+(.+)", self._handle_set_reminder),
            (r"\bwhat\s+time\s+is\s+it\b|\bcurrent\s+time\b|\btime\b\s*\?", self._handle_time),
            (r"\bwhat.*date\b|\btoday.*date\b|\bcurrent\s+date\b", self._handle_date),

            # ── Wake word only ────────────────────────────────
            (r"^__wake__$", self._handle_wake),

            # ── Stop/Pause ────────────────────────────────────
            (r"\b(stop|pause|quiet|shut up|stop talking)\b", self._handle_stop),
            (r"\bbye\b|\bgoodbye\b|\bsee you\b|\bthank you.*bye\b", self._handle_goodbye),
            (r"\bclear\s+(chat|conversation|history)\b", self._handle_clear_history),
        ]

    # ── System Handlers ───────────────────────────────────────

    def _handle_shutdown(self, text, match):
        if self.core.request_confirmation("Shutdown PC", "This will shut down your computer."):
            from automation.system import SystemControl
            SystemControl.shutdown()
            return "Shutting down your PC. Goodbye!"
        return "Shutdown cancelled."

    def _handle_restart(self, text, match):
        if self.core.request_confirmation("Restart PC", "This will restart your computer."):
            from automation.system import SystemControl
            SystemControl.restart()
            return "Restarting your PC..."
        return "Restart cancelled."

    def _handle_sleep(self, text, match):
        from automation.system import SystemControl
        SystemControl.sleep()
        return "Putting your PC to sleep. Sweet dreams!"

    def _handle_lock(self, text, match):
        from automation.system import SystemControl
        SystemControl.lock_screen()
        return "Screen locked."

    def _handle_volume_up(self, text, match):
        from automation.system import SystemControl
        new_vol = SystemControl.change_volume(+10)
        return f"Volume increased to {new_vol}%."

    def _handle_volume_down(self, text, match):
        from automation.system import SystemControl
        new_vol = SystemControl.change_volume(-10)
        if new_vol == 0:
            return "Muted."
        return f"Volume decreased to {new_vol}%."

    def _handle_set_volume(self, text, match):
        level = int(match.group(1))
        from automation.system import SystemControl
        SystemControl.set_volume(level)
        return f"Volume set to {level}%."

    def _handle_battery(self, text, match):
        from automation.system import SystemControl
        info = SystemControl.get_battery_info()
        return info

    def _handle_cpu(self, text, match):
        from automation.system import SystemControl
        return SystemControl.get_cpu_info()

    def _handle_ram(self, text, match):
        from automation.system import SystemControl
        return SystemControl.get_ram_info()

    def _handle_system_info(self, text, match):
        from automation.system import SystemControl
        return SystemControl.get_full_system_info()

    # ── App Handlers ──────────────────────────────────────────

    def _handle_open_chrome(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("chrome")
        return "Opening Google Chrome."

    def _handle_open_edge(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("edge")
        return "Opening Microsoft Edge."

    def _handle_open_firefox(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("firefox")
        return "Opening Firefox."

    def _handle_open_vscode(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("vscode")
        return "Opening VS Code."

    def _handle_open_notepad(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("notepad")
        return "Opening Notepad."

    def _handle_open_spotify(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("spotify")
        return "Opening Spotify. Enjoy the music!"

    def _handle_open_discord(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("discord")
        return "Opening Discord."

    def _handle_open_steam(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("steam")
        return "Opening Steam. Game on!"

    def _handle_open_calculator(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("calculator")
        return "Opening Calculator."

    def _handle_open_taskmgr(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("taskmgr")
        return "Opening Task Manager."

    def _handle_open_explorer(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("explorer")
        return "Opening File Explorer."

    def _handle_open_paint(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("paint")
        return "Opening Paint."

    def _handle_open_cmd(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("cmd")
        return "Opening Command Prompt."

    def _handle_open_powershell(self, text, match):
        from automation.apps import AppControl
        AppControl.open_app("powershell")
        return "Opening PowerShell."

    def _handle_close_app(self, text, match):
        app_name = match.group(2).strip()
        from automation.apps import AppControl
        result = AppControl.close_app(app_name)
        return result

    def _handle_open_generic_app(self, text, match):
        app_name = match.group(2).strip()
        from automation.apps import AppControl
        result = AppControl.open_app(app_name)
        return result or f"Trying to open {app_name}..."

    # ── Browser Handlers ──────────────────────────────────────

    def _handle_google_search(self, text, match):
        query = match.group(2).strip()
        from browser.controller import BrowserController
        BrowserController.google_search(query)
        return f"Searching Google for: {query}"

    def _handle_youtube_search(self, text, match):
        query = (match.group(1) or match.group(2) or "").strip()
        from browser.controller import BrowserController
        BrowserController.youtube_search(query)
        return f"Searching YouTube for: {query}"

    def _handle_open_youtube(self, text, match):
        from browser.controller import BrowserController
        BrowserController.open_url("https://www.youtube.com")
        return "Opening YouTube."

    def _handle_open_gmail(self, text, match):
        from browser.controller import BrowserController
        BrowserController.open_url("https://mail.google.com")
        return "Opening Gmail."

    def _handle_open_chatgpt(self, text, match):
        from browser.controller import BrowserController
        BrowserController.open_url("https://chat.openai.com")
        return "Opening ChatGPT."

    def _handle_open_url(self, text, match):
        url = match.group(1).strip()
        if not url.startswith("http"):
            url = "https://" + url
        from browser.controller import BrowserController
        BrowserController.open_url(url)
        return f"Opening {url}"

    # ── File System Handlers ──────────────────────────────────

    def _handle_create_folder(self, text, match):
        name = match.group(3).strip().strip('"\'')
        from automation.files import FileManager
        result = FileManager.create_folder(name)
        return result

    def _handle_create_file(self, text, match):
        name = match.group(3).strip().strip('"\'')
        from automation.files import FileManager
        result = FileManager.create_file(name)
        return result

    def _handle_open_folder(self, text, match):
        path = match.group(2).strip().strip('"\'')
        from automation.files import FileManager
        result = FileManager.open_folder(path)
        return result

    def _handle_open_special_folder(self, text, match):
        folder_name = match.group(1).lower()
        from automation.files import FileManager
        result = FileManager.open_special_folder(folder_name)
        return result

    def _handle_search_files(self, text, match):
        query = match.group(3).strip()
        from automation.files import FileManager
        results = FileManager.search_files(query)
        return results

    def _handle_move_files(self, text, match):
        source = match.group(1).strip().strip('"\'')
        dest = match.group(2).strip().strip('"\'')
        if self.core.request_confirmation("Move Files", f"Move '{source}' to '{dest}'?"):
            from automation.files import FileManager
            return FileManager.move_files(source, dest)
        return "Move cancelled."

    def _handle_copy_files(self, text, match):
        source = match.group(1).strip().strip('"\'')
        dest = match.group(2).strip().strip('"\'')
        from automation.files import FileManager
        return FileManager.copy_files(source, dest)

    def _handle_delete_files(self, text, match):
        target = match.group(1).strip().strip('"\'')
        if self.core.request_confirmation("Delete Files", f"Delete '{target}'? This cannot be undone."):
            from automation.files import FileManager
            return FileManager.delete_files(target)
        return "Deletion cancelled."

    def _handle_rename(self, text, match):
        source = match.group(1).strip().strip('"\'')
        new_name = match.group(2).strip().strip('"\'')
        from automation.files import FileManager
        return FileManager.rename(source, new_name)

    def _handle_screenshot(self, text, match):
        from automation.screen import ScreenManager
        path = ScreenManager.take_screenshot()
        return f"Screenshot saved to: {path}"

    def _handle_analyze_screen(self, text, match):
        from automation.screen import ScreenManager
        result = ScreenManager.analyze_screen(self.core.ai)
        return result

    # ── Productivity Handlers ─────────────────────────────────

    def _handle_create_note(self, text, match):
        content = (match.group(1) or "").strip()
        from automation.productivity import ProductivityManager
        return ProductivityManager.create_note(content)

    def _handle_create_todo(self, text, match):
        task = (match.group(1) or match.group(2) or "").strip()
        from automation.productivity import ProductivityManager
        return ProductivityManager.add_todo(task)

    def _handle_set_reminder(self, text, match):
        reminder_text = match.group(1).strip()
        from automation.productivity import ProductivityManager
        return ProductivityManager.set_reminder(reminder_text)

    def _handle_time(self, text, match):
        import datetime
        now = datetime.datetime.now()
        return f"It's {now.strftime('%I:%M %p')} right now."

    def _handle_date(self, text, match):
        import datetime
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    # ── Meta Handlers ─────────────────────────────────────────

    def _handle_wake(self, text, match):
        import config
        return f"Yes, {config.USER_NAME}? I'm here. What can I do for you?"

    def _handle_stop(self, text, match):
        self.core.speaker.stop()
        return None  # No response needed

    def _handle_goodbye(self, text, match):
        import config
        self.core.listener.end_session()
        return f"Goodbye, {config.USER_NAME}! Call me anytime you need help."

    def _handle_clear_history(self, text, match):
        self.core.clear_conversation()
        return "Conversation history cleared."
