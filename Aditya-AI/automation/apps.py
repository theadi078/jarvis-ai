"""
============================================================
Aditya AI — Application Control
Open, close, switch, and manage Windows applications.
============================================================
"""

import os
import subprocess
import glob
import time
from pathlib import Path
from loguru import logger
import config


class AppControl:
    """Open, close, and manage Windows applications."""

    # ── Open Applications ─────────────────────────────────────

    @staticmethod
    def open_app(app_name: str) -> str:
        """Open an application by name."""
        name_lower = app_name.lower().strip()

        # 0. Windows Store / URI protocol apps
        store_apps = {
            "instagram": "instagram:",
            "whatsapp": "whatsapp:",
            "snapchat": "snapchat:",
            "netflix": "netflix:",
            "spotify": "spotify:",
            "telegram": "tg:",
        }
        if name_lower in store_apps:
            try:
                subprocess.Popen(f'start "" "{store_apps[name_lower]}"', shell=True)
                logger.info(f"Opened '{app_name}' via URI: {store_apps[name_lower]}")
                return f"Opening {app_name}..."
            except Exception as e:
                logger.error(f"URI launch failed: {e}")

        # 1. Check known app paths
        known_path = AppControl._get_known_path(name_lower)
        if known_path:
            resolved = AppControl._resolve_path(known_path)
            if resolved:
                try:
                    subprocess.Popen([resolved])
                    logger.info(f"Opened '{app_name}' from: {resolved}")
                    return f"Opening {app_name}..."
                except Exception as e:
                    logger.error(f"Failed to open {app_name}: {e}")

        # 2. Try direct command (many apps are in PATH)
        commands_to_try = [
            name_lower,
            name_lower.replace(" ", ""),
            name_lower.replace(" ", "_"),
        ]
        for cmd in commands_to_try:
            try:
                subprocess.Popen(cmd, shell=True)
                logger.info(f"Opened '{app_name}' via command: {cmd}")
                return f"Opening {app_name}..."
            except Exception:
                pass

        # 3. Search in common locations
        common_dirs = [
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            str(Path.home() / "AppData" / "Local"),
            str(Path.home() / "AppData" / "Roaming"),
        ]
        found = AppControl._search_app(name_lower, common_dirs)
        if found:
            try:
                subprocess.Popen([found])
                logger.info(f"Found and opened '{app_name}' at: {found}")
                return f"Opening {app_name}..."
            except Exception as e:
                logger.error(f"Failed to open found app: {e}")

        # 4. Try Windows search
        try:
            subprocess.Popen(f'start "" "{app_name}"', shell=True)
            return f"Trying to open {app_name}..."
        except Exception:
            pass

        return f"I couldn't find '{app_name}'. Make sure it's installed."

    @staticmethod
    def _get_known_path(name: str) -> str | None:
        """Get path from config.APP_PATHS."""
        path = config.APP_PATHS.get(name)
        if path:
            # Replace {user} placeholder
            path = path.replace("{user}", os.environ.get("USERNAME", ""))
        return path

    @staticmethod
    def _resolve_path(path: str) -> str | None:
        """Resolve path including wildcards."""
        if "*" in path:
            matches = glob.glob(path)
            if matches:
                return sorted(matches)[-1]  # Latest version
            return None
        if os.path.exists(path):
            return path
        return None

    @staticmethod
    def _search_app(name: str, directories: list) -> str | None:
        """Search for an executable in common directories."""
        keywords = name.lower().split()
        for directory in directories:
            try:
                for root, dirs, files in os.walk(directory):
                    for f in files:
                        if f.lower().endswith(".exe"):
                            if all(kw in f.lower() or kw in root.lower() for kw in keywords):
                                return os.path.join(root, f)
            except PermissionError:
                continue
        return None

    # ── Close Applications ────────────────────────────────────

    @staticmethod
    def close_app(app_name: str) -> str:
        """Close an application by name."""
        import psutil

        name_lower = app_name.lower().strip()
        closed = 0

        for proc in psutil.process_iter(["pid", "name"]):
            try:
                proc_name = proc.info["name"].lower()
                if name_lower in proc_name or proc_name.replace(".exe", "") in name_lower:
                    proc.terminate()
                    closed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        if closed:
            logger.info(f"Closed {closed} process(es) for '{app_name}'")
            return f"Closed {app_name}."
        return f"No running process found for '{app_name}'."

    # ── Window Management ─────────────────────────────────────

    @staticmethod
    def get_active_window() -> str:
        """Get the title of the currently active window."""
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return title or "Unknown window"
        except Exception as e:
            logger.error(f"get_active_window error: {e}")
            return "Unknown"

    @staticmethod
    def focus_window(title_contains: str) -> bool:
        """Bring a window to foreground by title substring."""
        try:
            import win32gui
            import win32con

            def callback(hwnd, _):
                if title_contains.lower() in win32gui.GetWindowText(hwnd).lower():
                    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                    win32gui.SetForegroundWindow(hwnd)
                    return False  # Stop enumeration
                return True

            win32gui.EnumWindows(callback, None)
            return True
        except Exception as e:
            logger.error(f"focus_window error: {e}")
            return False

    @staticmethod
    def get_all_windows() -> list[str]:
        """Get list of all open window titles."""
        try:
            import win32gui
            windows = []

            def callback(hwnd, _):
                title = win32gui.GetWindowText(hwnd)
                if title and win32gui.IsWindowVisible(hwnd):
                    windows.append(title)

            win32gui.EnumWindows(callback, None)
            return windows
        except Exception as e:
            logger.error(f"get_all_windows error: {e}")
            return []

    @staticmethod
    def switch_to_next_window():
        """Alt+Tab to next window."""
        try:
            import pyautogui
            pyautogui.hotkey("alt", "tab")
        except Exception as e:
            logger.error(f"switch_to_next_window error: {e}")

    @staticmethod
    def minimize_all():
        """Show desktop (Win+D)."""
        try:
            import pyautogui
            pyautogui.hotkey("win", "d")
        except Exception as e:
            logger.error(f"minimize_all error: {e}")

    # ── Batch Automation ──────────────────────────────────────

    @staticmethod
    def open_vscode_project(project_path: str) -> str:
        """Open a project directory in VS Code."""
        path = Path(project_path).expanduser()
        if not path.exists():
            return f"Project path not found: {project_path}"
        try:
            subprocess.Popen(["code", str(path)], shell=True)
            logger.info(f"Opened VS Code project: {path}")
            return f"Opening '{path.name}' in VS Code."
        except Exception as e:
            return f"Could not open VS Code: {e}"

    @staticmethod
    def run_script(script_path: str) -> str:
        """Run a Python script."""
        path = Path(script_path).expanduser()
        if not path.exists():
            return f"Script not found: {script_path}"
        try:
            result = subprocess.run(
                ["python", str(path)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = result.stdout or result.stderr or "Script executed."
            return output[:500]  # Limit output
        except subprocess.TimeoutExpired:
            return "Script timed out after 30 seconds."
        except Exception as e:
            return f"Script execution error: {e}"
