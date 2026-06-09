"""
============================================================
Aditya AI — Productivity Manager
Notes, to-dos, reminders, document creation.
============================================================
"""

import os
import json
from pathlib import Path
from datetime import datetime
from loguru import logger
import config


class ProductivityManager:
    """Notes, tasks, reminders, and document generation."""

    NOTES_DIR = config.DOCUMENTS_PATH / "Aditya AI Notes"
    TODO_FILE = config.MEMORY_DIR / "todos.json"
    REMINDERS_FILE = config.MEMORY_DIR / "reminders.json"

    @classmethod
    def _ensure_dirs(cls):
        cls.NOTES_DIR.mkdir(parents=True, exist_ok=True)
        config.MEMORY_DIR.mkdir(parents=True, exist_ok=True)

    # ── Notes ─────────────────────────────────────────────────

    @classmethod
    def create_note(cls, content: str = "", title: str = None) -> str:
        """Create a new text note."""
        cls._ensure_dirs()
        if not title:
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M")
            title = f"Note_{ts}"

        path = cls.NOTES_DIR / f"{title}.txt"
        ts_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        full_content = f"Created: {ts_str}\n{'='*40}\n{content}\n"

        path.write_text(full_content, encoding="utf-8")
        logger.info(f"Note created: {path}")

        # Open in Notepad
        os.startfile(str(path))
        return f"📝 Note created: {path.name}"

    # ── To-Do List ────────────────────────────────────────────

    @classmethod
    def _load_todos(cls) -> list:
        cls._ensure_dirs()
        if cls.TODO_FILE.exists():
            return json.loads(cls.TODO_FILE.read_text())
        return []

    @classmethod
    def _save_todos(cls, todos: list):
        cls._ensure_dirs()
        cls.TODO_FILE.write_text(json.dumps(todos, indent=2))

    @classmethod
    def add_todo(cls, task: str) -> str:
        """Add a task to the to-do list."""
        if not task:
            return "Please specify a task to add."
        todos = cls._load_todos()
        todos.append({
            "id": len(todos) + 1,
            "task": task,
            "done": False,
            "created": datetime.now().isoformat(),
        })
        cls._save_todos(todos)
        logger.info(f"Todo added: {task}")
        return f"✅ Added to your to-do list: '{task}'"

    @classmethod
    def get_todos(cls) -> str:
        """Get all pending to-do items."""
        todos = cls._load_todos()
        pending = [t for t in todos if not t["done"]]
        if not pending:
            return "Your to-do list is empty! 🎉"
        result = "📋 Your To-Do List:\n"
        for t in pending:
            result += f"  {t['id']}. {t['task']}\n"
        return result.strip()

    @classmethod
    def complete_todo(cls, task_id: int) -> str:
        """Mark a task as complete."""
        todos = cls._load_todos()
        for t in todos:
            if t["id"] == task_id:
                t["done"] = True
                t["completed_at"] = datetime.now().isoformat()
                cls._save_todos(todos)
                return f"✅ Marked task #{task_id} as complete: '{t['task']}'"
        return f"Task #{task_id} not found."

    # ── Reminders ─────────────────────────────────────────────

    @classmethod
    def set_reminder(cls, text: str) -> str:
        """Set a reminder (stored for display)."""
        cls._ensure_dirs()
        reminders = []
        if cls.REMINDERS_FILE.exists():
            reminders = json.loads(cls.REMINDERS_FILE.read_text())

        reminder = {
            "id": len(reminders) + 1,
            "text": text,
            "created": datetime.now().isoformat(),
        }
        reminders.append(reminder)
        cls.REMINDERS_FILE.write_text(json.dumps(reminders, indent=2))

        return f"⏰ Reminder set: '{text}'"

    # ── Document Creation ─────────────────────────────────────

    @classmethod
    def create_word_document(cls, title: str, content: str, filename: str = None) -> str:
        """Create a Word document."""
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            doc = Document()

            # Title
            title_para = doc.add_heading(title, level=1)
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Date
            date_para = doc.add_paragraph(datetime.now().strftime("%B %d, %Y"))
            date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

            doc.add_paragraph("")  # Spacer

            # Content
            for line in content.split("\n"):
                doc.add_paragraph(line)

            if not filename:
                filename = f"{title.replace(' ', '_')}.docx"

            save_path = config.DOCUMENTS_PATH / filename
            doc.save(str(save_path))
            os.startfile(str(save_path))
            return f"📄 Word document created: {save_path}"
        except ImportError:
            return "python-docx not installed. Run: pip install python-docx"
        except Exception as e:
            return f"Document creation error: {e}"

    @classmethod
    def create_pdf(cls, title: str, content: str, filename: str = None) -> str:
        """Create a PDF document."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.units import inch

            if not filename:
                filename = f"{title.replace(' ', '_')}.pdf"

            save_path = config.DOCUMENTS_PATH / filename
            doc = SimpleDocTemplate(str(save_path), pagesize=letter)
            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph(title, styles["Title"]))
            story.append(Spacer(1, 0.25 * inch))
            story.append(Paragraph(datetime.now().strftime("%B %d, %Y"), styles["Normal"]))
            story.append(Spacer(1, 0.25 * inch))

            for line in content.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, styles["Normal"]))
                    story.append(Spacer(1, 0.1 * inch))

            doc.build(story)
            os.startfile(str(save_path))
            return f"📄 PDF created: {save_path}"
        except ImportError:
            # Fallback: save as text
            return cls.create_note(content, title)
        except Exception as e:
            return f"PDF creation error: {e}"

    @classmethod
    def create_excel(cls, data: list[list], filename: str = "spreadsheet.xlsx", sheet_name: str = "Sheet1") -> str:
        """Create an Excel spreadsheet from data."""
        try:
            import openpyxl
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_name

            for row in data:
                ws.append(row)

            save_path = config.DOCUMENTS_PATH / filename
            wb.save(str(save_path))
            os.startfile(str(save_path))
            return f"📊 Excel file created: {save_path}"
        except ImportError:
            return "openpyxl not installed. Run: pip install openpyxl"
        except Exception as e:
            return f"Excel creation error: {e}"

    @classmethod
    def create_presentation(cls, title: str, slides_data: list[dict], filename: str = None) -> str:
        """
        Create a PowerPoint presentation.
        slides_data: [{"title": "...", "content": "..."}, ...]
        """
        try:
            from pptx import Presentation
            from pptx.util import Inches, Pt

            prs = Presentation()

            # Title slide
            slide_layout = prs.slide_layouts[0]
            slide = prs.slides.add_slide(slide_layout)
            slide.shapes.title.text = title
            if slide.placeholders:
                slide.placeholders[1].text = datetime.now().strftime("%B %d, %Y")

            # Content slides
            for slide_data in slides_data:
                layout = prs.slide_layouts[1]
                s = prs.slides.add_slide(layout)
                s.shapes.title.text = slide_data.get("title", "")
                if len(s.placeholders) > 1:
                    s.placeholders[1].text = slide_data.get("content", "")

            if not filename:
                filename = f"{title.replace(' ', '_')}.pptx"
            save_path = config.DOCUMENTS_PATH / filename
            prs.save(str(save_path))
            os.startfile(str(save_path))
            return f"📊 Presentation created: {save_path}"
        except ImportError:
            return "python-pptx not installed. Run: pip install python-pptx"
        except Exception as e:
            return f"Presentation error: {e}"
