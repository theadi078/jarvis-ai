"""
============================================================
Aditya AI — System Control
Shutdown, restart, sleep, lock, volume, battery,
CPU/RAM monitoring.
============================================================
"""

import os
import subprocess
import platform
from loguru import logger


class SystemControl:
    """Windows system control — power, audio, monitoring."""

    # ── Power Management ──────────────────────────────────────

    @staticmethod
    def shutdown(delay: int = 5):
        """Shutdown Windows PC."""
        logger.warning(f"Initiating shutdown in {delay} seconds...")
        os.system(f"shutdown /s /t {delay}")

    @staticmethod
    def restart(delay: int = 5):
        """Restart Windows PC."""
        logger.warning(f"Initiating restart in {delay} seconds...")
        os.system(f"shutdown /r /t {delay}")

    @staticmethod
    def sleep():
        """Put PC to sleep."""
        logger.info("Initiating sleep...")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

    @staticmethod
    def lock_screen():
        """Lock the Windows screen."""
        logger.info("Locking screen...")
        os.system("rundll32.exe user32.dll,LockWorkStation")

    @staticmethod
    def hibernate():
        """Hibernate PC."""
        logger.info("Initiating hibernate...")
        os.system("shutdown /h")

    # ── Volume Control ────────────────────────────────────────

    @staticmethod
    def get_current_volume() -> int:
        """Get current system volume percentage."""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            import math

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            db = volume.GetMasterVolumeLevel()
            # Convert from dB to 0-100
            min_db = volume.GetVolumeRange()[0]
            max_db = volume.GetVolumeRange()[1]
            pct = int((db - min_db) / (max_db - min_db) * 100)
            return max(0, min(100, pct))
        except Exception:
            # Fallback: just return estimate
            return 50

    @staticmethod
    def set_volume(level: int):
        """Set volume to a specific percentage (0-100)."""
        level = max(0, min(100, level))
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            # Convert 0-100 to scalar 0.0-1.0
            volume.SetMasterVolumeLevelScalar(level / 100.0, None)
            logger.info(f"Volume set to {level}%")
        except Exception as e:
            logger.error(f"Volume set error: {e}")
            # Fallback using nircmd or PowerShell
            subprocess.run(
                ["powershell", "-command",
                 f"(New-Object -ComObject WScript.Shell).SendKeys([char]174)"],
                capture_output=True
            )

    @staticmethod
    def change_volume(delta: int) -> int:
        """Change volume by delta (-100 to +100). Returns new level."""
        current = SystemControl.get_current_volume()
        new_level = max(0, min(100, current + delta))
        SystemControl.set_volume(new_level)
        return new_level

    @staticmethod
    def mute():
        """Toggle mute."""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            muted = volume.GetMute()
            volume.SetMute(not muted, None)
            return "Unmuted" if muted else "Muted"
        except Exception as e:
            logger.error(f"Mute error: {e}")
            return "Mute toggle failed."

    # ── System Monitoring ─────────────────────────────────────

    @staticmethod
    def get_battery_info() -> str:
        """Get battery status."""
        try:
            import psutil
            battery = psutil.sensors_battery()
            if battery is None:
                return "This device has no battery (desktop PC)."
            pct = battery.percent
            charging = battery.power_plugged
            secs_left = battery.secsleft

            status = "charging" if charging else "discharging"
            if secs_left == psutil.POWER_TIME_UNLIMITED:
                time_str = "fully charged"
            elif secs_left == psutil.POWER_TIME_UNKNOWN:
                time_str = "unknown time remaining"
            else:
                hours = secs_left // 3600
                mins = (secs_left % 3600) // 60
                time_str = f"{hours}h {mins}m remaining"

            emoji = "🔋" if not charging else "⚡"
            return f"{emoji} Battery: {pct:.0f}% — {status}, {time_str}."
        except Exception as e:
            return f"Battery info unavailable: {e}"

    @staticmethod
    def get_cpu_info() -> str:
        """Get CPU usage info."""
        try:
            import psutil
            cpu_pct = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            freq_str = f"{cpu_freq.current:.0f} MHz" if cpu_freq else "unknown"

            return (
                f"🖥️ CPU: {cpu_pct}% usage | "
                f"{cpu_count} cores | "
                f"Frequency: {freq_str}"
            )
        except Exception as e:
            return f"CPU info unavailable: {e}"

    @staticmethod
    def get_ram_info() -> str:
        """Get RAM usage info."""
        try:
            import psutil
            mem = psutil.virtual_memory()
            total_gb = mem.total / (1024 ** 3)
            used_gb = mem.used / (1024 ** 3)
            pct = mem.percent

            return (
                f"💾 RAM: {used_gb:.1f} GB used of {total_gb:.1f} GB "
                f"({pct}% used)"
            )
        except Exception as e:
            return f"RAM info unavailable: {e}"

    @staticmethod
    def get_disk_info() -> str:
        """Get disk usage info."""
        try:
            import psutil
            disk = psutil.disk_usage("C:\\")
            total_gb = disk.total / (1024 ** 3)
            used_gb = disk.used / (1024 ** 3)
            free_gb = disk.free / (1024 ** 3)
            pct = disk.percent

            return (
                f"💿 C: Drive — {used_gb:.1f} GB used of {total_gb:.1f} GB | "
                f"{free_gb:.1f} GB free ({pct}% used)"
            )
        except Exception as e:
            return f"Disk info unavailable: {e}"

    @staticmethod
    def get_full_system_info() -> str:
        """Get comprehensive system info."""
        try:
            import psutil
            import platform as pf

            cpu = SystemControl.get_cpu_info()
            ram = SystemControl.get_ram_info()
            disk = SystemControl.get_disk_info()
            battery = SystemControl.get_battery_info()

            # Network
            net = psutil.net_if_stats()
            connected = any(v.isup for v in net.values())
            net_str = "🌐 Network: Connected" if connected else "🌐 Network: Disconnected"

            # OS info
            os_info = f"💻 OS: {pf.system()} {pf.release()} ({pf.version()[:20]})"

            return "\n".join([os_info, cpu, ram, disk, battery, net_str])
        except Exception as e:
            return f"System info error: {e}"

    @staticmethod
    def get_running_processes() -> list[dict]:
        """Get list of running processes."""
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            # Sort by CPU usage
            processes.sort(key=lambda x: x.get("cpu_percent", 0), reverse=True)
            return processes[:20]  # Top 20
        except Exception as e:
            logger.error(f"Process list error: {e}")
            return []

    @staticmethod
    def kill_process(name: str) -> str:
        """Kill a process by name."""
        try:
            import psutil
            killed = 0
            for proc in psutil.process_iter(["name"]):
                if name.lower() in proc.info["name"].lower():
                    proc.kill()
                    killed += 1
            if killed:
                return f"Killed {killed} process(es) matching '{name}'."
            return f"No process found matching '{name}'."
        except Exception as e:
            return f"Kill process error: {e}"

    @staticmethod
    def set_brightness(level: int):
        """Set screen brightness (0-100)."""
        try:
            import screen_brightness_control as sbc
            sbc.set_brightness(max(0, min(100, level)))
            return f"Brightness set to {level}%."
        except Exception as e:
            return f"Brightness control error: {e}"
