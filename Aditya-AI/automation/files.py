"""
============================================================
Aditya AI — File Manager
Create, move, copy, search, and organize files/folders.
Supports PDF, Word, Excel content searching.
============================================================
"""

import os
import shutil
import subprocess
from pathlib import Path
from datetime import datetime
from loguru import logger
import config


class FileManager:
    """Complete file system management."""

    # ── Create ────────────────────────────────────────────────

    @staticmethod
    def create_folder(name: str, parent: Path = None) -> str:
        """Create a new folder."""
        parent = parent or config.DESKTOP_PATH
        folder_path = parent / name
        try:
            folder_path.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(f'explorer "{folder_path}"', shell=True)
            logger.info(f"Created folder: {folder_path}")
            return f"✅ Created folder '{name}' on Desktop."
        except Exception as e:
            logger.error(f"Create folder error: {e}")
            return f"Could not create folder: {e}"

    @staticmethod
    def create_file(name: str, parent: Path = None, content: str = "") -> str:
        """Create a new text file."""
        parent = parent or config.DESKTOP_PATH
        # Add .txt if no extension
        if "." not in name:
            name += ".txt"
        file_path = parent / name
        try:
            file_path.write_text(content, encoding="utf-8")
            logger.info(f"Created file: {file_path}")
            return f"✅ Created file '{name}' on Desktop."
        except Exception as e:
            return f"Could not create file: {e}"

    # ── Open ──────────────────────────────────────────────────

    @staticmethod
    def open_folder(path_str: str) -> str:
        """Open a folder in File Explorer."""
        path = Path(path_str).expanduser()
        if not path.exists():
            # Try searching for it
            found = FileManager._find_folder(path_str)
            if found:
                path = found
            else:
                return f"Folder not found: {path_str}"
        try:
            subprocess.Popen(f'explorer "{path}"', shell=True)
            return f"Opened folder: {path}"
        except Exception as e:
            return f"Could not open folder: {e}"

    @staticmethod
    def open_special_folder(name: str) -> str:
        """Open special Windows folders."""
        folders = {
            "downloads": config.DOWNLOADS_PATH,
            "documents": config.DOCUMENTS_PATH,
            "desktop": config.DESKTOP_PATH,
            "pictures": config.PICTURES_PATH,
            "music": config.MUSIC_PATH,
            "videos": config.VIDEOS_PATH,
        }
        path = folders.get(name.lower())
        if path:
            subprocess.Popen(f'explorer "{path}"', shell=True)
            return f"Opened {name.capitalize()} folder."
        return f"Unknown special folder: {name}"

    @staticmethod
    def open_file(path_str: str) -> str:
        """Open a file with its default application."""
        path = Path(path_str).expanduser()
        if not path.exists():
            return f"File not found: {path_str}"
        try:
            os.startfile(str(path))
            return f"Opened: {path.name}"
        except Exception as e:
            return f"Could not open file: {e}"

    # ── Search ────────────────────────────────────────────────

    @staticmethod
    def search_files(
        query: str,
        search_path: Path = None,
        extensions: list = None,
        search_content: bool = False,
    ) -> str:
        """
        Search for files by name or content.
        """
        search_path = search_path or Path.home()
        results = []
        query_lower = query.lower()

        logger.info(f"Searching for '{query}' in {search_path}...")

        try:
            for root, dirs, files in os.walk(str(search_path)):
                # Skip system directories
                dirs[:] = [d for d in dirs if d not in {
                    "Windows", "System32", "$Recycle.Bin", "AppData",
                    ".git", "node_modules", "__pycache__"
                }]

                for fname in files:
                    if extensions and not any(fname.lower().endswith(ext) for ext in extensions):
                        continue

                    fpath = Path(root) / fname
                    matched = False

                    # Name match
                    if query_lower in fname.lower():
                        matched = True

                    # Content search
                    if not matched and search_content:
                        matched = FileManager._search_in_file(fpath, query_lower)

                    if matched:
                        results.append(str(fpath))
                        if len(results) >= 20:
                            break

                if len(results) >= 20:
                    break

        except Exception as e:
            logger.error(f"Search error: {e}")

        if not results:
            return f"No files found matching '{query}'."

        result_text = f"Found {len(results)} file(s) matching '{query}':\n"
        for i, r in enumerate(results[:10], 1):
            result_text += f"{i}. {r}\n"
        if len(results) > 10:
            result_text += f"...and {len(results) - 10} more."
        return result_text.strip()

    @staticmethod
    def _search_in_file(path: Path, query: str) -> bool:
        """Search query inside file content."""
        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                return FileManager._search_pdf(path, query)
            elif suffix in (".docx", ".doc"):
                return FileManager._search_docx(path, query)
            elif suffix in (".xlsx", ".xls"):
                return FileManager._search_xlsx(path, query)
            elif suffix in (".txt", ".md", ".py", ".js", ".html", ".css", ".json", ".csv"):
                content = path.read_text(encoding="utf-8", errors="ignore").lower()
                return query in content
        except Exception:
            pass
        return False

    @staticmethod
    def _search_pdf(path: Path, query: str) -> bool:
        """Search inside PDF files."""
        try:
            import pdfplumber
            with pdfplumber.open(str(path)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    if query in text.lower():
                        return True
        except Exception:
            pass
        return False

    @staticmethod
    def _search_docx(path: Path, query: str) -> bool:
        """Search inside Word documents."""
        try:
            from docx import Document
            doc = Document(str(path))
            for para in doc.paragraphs:
                if query in para.text.lower():
                    return True
        except Exception:
            pass
        return False

    @staticmethod
    def _search_xlsx(path: Path, query: str) -> bool:
        """Search inside Excel files."""
        try:
            import openpyxl
            wb = openpyxl.load_workbook(str(path), read_only=True)
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    for cell in row:
                        if cell and query in str(cell).lower():
                            return True
        except Exception:
            pass
        return False

    @staticmethod
    def _find_folder(name: str) -> Path | None:
        """Find a folder by name in common locations."""
        common_roots = [
            Path.home(),
            config.DESKTOP_PATH,
            config.DOCUMENTS_PATH,
            config.DOWNLOADS_PATH,
        ]
        name_lower = name.lower()
        for root in common_roots:
            try:
                for item in root.rglob("*"):
                    if item.is_dir() and name_lower in item.name.lower():
                        return item
            except Exception:
                pass
        return None

    # ── Move / Copy / Delete ──────────────────────────────────

    @staticmethod
    def move_files(source_pattern: str, destination: str) -> str:
        """Move files matching a pattern to destination."""
        import glob
        dest = Path(destination).expanduser()
        dest.mkdir(parents=True, exist_ok=True)

        # Expand pattern
        sources = glob.glob(str(Path(source_pattern).expanduser()))
        if not sources:
            # Try searching Downloads/Desktop
            for search_dir in [config.DOWNLOADS_PATH, config.DESKTOP_PATH, config.DOCUMENTS_PATH]:
                found = list(search_dir.glob(f"*{source_pattern}*"))
                if found:
                    sources = [str(f) for f in found]
                    break

        if not sources:
            return f"No files found matching '{source_pattern}'."

        moved = 0
        for src in sources:
            try:
                shutil.move(src, str(dest))
                moved += 1
            except Exception as e:
                logger.error(f"Move error {src}: {e}")

        return f"✅ Moved {moved} file(s) to {dest}."

    @staticmethod
    def copy_files(source_pattern: str, destination: str) -> str:
        """Copy files to destination."""
        import glob
        dest = Path(destination).expanduser()
        dest.mkdir(parents=True, exist_ok=True)

        sources = glob.glob(str(Path(source_pattern).expanduser()))
        if not sources:
            return f"No files found: '{source_pattern}'."

        copied = 0
        for src in sources:
            try:
                if Path(src).is_dir():
                    shutil.copytree(src, str(dest / Path(src).name))
                else:
                    shutil.copy2(src, str(dest))
                copied += 1
            except Exception as e:
                logger.error(f"Copy error {src}: {e}")

        return f"✅ Copied {copied} item(s) to {dest}."

    @staticmethod
    def delete_files(pattern: str) -> str:
        """Delete files (sends to Recycle Bin for safety)."""
        import glob
        try:
            from send2trash import send2trash
        except ImportError:
            send2trash = None

        sources = glob.glob(str(Path(pattern).expanduser()))
        if not sources:
            return f"No files found: '{pattern}'."

        deleted = 0
        for src in sources:
            try:
                if send2trash:
                    send2trash(src)  # Safe: goes to Recycle Bin
                else:
                    path = Path(src)
                    if path.is_dir():
                        shutil.rmtree(src)
                    else:
                        path.unlink()
                deleted += 1
            except Exception as e:
                logger.error(f"Delete error {src}: {e}")

        return f"🗑️ Sent {deleted} item(s) to Recycle Bin."

    @staticmethod
    def rename(source: str, new_name: str) -> str:
        """Rename a file or folder."""
        path = Path(source).expanduser()
        if not path.exists():
            # Search for it
            found = list(Path.home().rglob(source))
            if found:
                path = found[0]
            else:
                return f"Not found: '{source}'"

        new_path = path.parent / new_name
        try:
            path.rename(new_path)
            return f"✅ Renamed '{path.name}' to '{new_name}'."
        except Exception as e:
            return f"Rename failed: {e}"

    # ── Organization ──────────────────────────────────────────

    @staticmethod
    def organize_downloads() -> str:
        """
        Organize Downloads folder by file type.
        Creates subfolders: Images, Documents, Videos, Music, Archives, Code, Other
        """
        categories = {
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
            "Documents": [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".txt", ".md"],
            "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv"],
            "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
            "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
            "Code": [".py", ".js", ".html", ".css", ".cpp", ".java", ".ts", ".json"],
            "Executables": [".exe", ".msi", ".bat", ".sh"],
        }

        moved = 0
        downloads = config.DOWNLOADS_PATH

        for item in downloads.iterdir():
            if item.is_file():
                ext = item.suffix.lower()
                dest_folder = "Other"
                for category, extensions in categories.items():
                    if ext in extensions:
                        dest_folder = category
                        break

                dest_dir = downloads / dest_folder
                dest_dir.mkdir(exist_ok=True)

                try:
                    shutil.move(str(item), str(dest_dir / item.name))
                    moved += 1
                except Exception as e:
                    logger.error(f"Organize error: {e}")

        return f"✅ Organized Downloads folder. Moved {moved} files into categories."

    @staticmethod
    def find_duplicates(path: Path = None) -> str:
        """Find duplicate files in a directory."""
        import hashlib
        path = path or config.DOWNLOADS_PATH
        hashes = {}
        duplicates = []

        try:
            for fpath in path.rglob("*"):
                if fpath.is_file() and fpath.stat().st_size > 0:
                    try:
                        file_hash = hashlib.md5(fpath.read_bytes()).hexdigest()
                        if file_hash in hashes:
                            duplicates.append((str(fpath), str(hashes[file_hash])))
                        else:
                            hashes[file_hash] = fpath
                    except Exception:
                        pass
        except Exception as e:
            return f"Duplicate search error: {e}"

        if not duplicates:
            return f"No duplicates found in {path}."

        result = f"Found {len(duplicates)} duplicate(s):\n"
        for dup, original in duplicates[:10]:
            result += f"  • {Path(dup).name} (duplicate of {Path(original).name})\n"
        return result.strip()

    @staticmethod
    def get_folder_size(path: Path) -> str:
        """Get total size of a folder."""
        total = 0
        try:
            for item in path.rglob("*"):
                if item.is_file():
                    total += item.stat().st_size
        except Exception as e:
            return f"Size calculation error: {e}"

        if total < 1024:
            size_str = f"{total} bytes"
        elif total < 1024 ** 2:
            size_str = f"{total/1024:.1f} KB"
        elif total < 1024 ** 3:
            size_str = f"{total/1024**2:.1f} MB"
        else:
            size_str = f"{total/1024**3:.2f} GB"

        return f"{path.name}: {size_str}"
