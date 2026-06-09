"""
============================================================
Aditya AI (Jarvis) — Main Window
Modern dark glassmorphism UI built with PyQt6.
Jarvis-style HUD aesthetic with cyan accents.
============================================================
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea,
    QFrame, QSplitter, QSystemTrayIcon, QMenu, QSizePolicy,
    QStackedWidget, QApplication, QDialog, QDialogButtonBox,
    QTabWidget, QListWidget, QListWidgetItem, QComboBox,
    QSlider, QCheckBox, QGroupBox,
)
from PyQt6.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, QSize, QPropertyAnimation,
    QEasingCurve, QPoint, QRect, pyqtProperty,
)
from PyQt6.QtGui import (
    QFont, QColor, QPalette, QIcon, QPixmap, QPainter,
    QLinearGradient, QBrush, QPen, QTextCursor, QAction,
    QKeySequence, QShortcut,
)
import datetime
from loguru import logger


# ── Color Palette ─────────────────────────────────────────────
COLORS = {
    "bg_deep":      "#050a0f",
    "bg_main":      "#080e16",
    "bg_panel":     "#0d1520",
    "bg_card":      "#111c2a",
    "bg_hover":     "#162233",
    "border":       "#1a2d40",
    "border_glow":  "#00D4FF",
    "accent":       "#00D4FF",
    "accent_dim":   "#0099bb",
    "accent_glow":  "#00ffff",
    "text_primary": "#e8f4f8",
    "text_secondary":"#7a9db5",
    "text_dim":     "#3d5a70",
    "user_bubble":  "#0d2a3a",
    "ai_bubble":    "#081520",
    "success":      "#00ff88",
    "warning":      "#ffaa00",
    "danger":       "#ff4455",
}

STYLESHEET = f"""
/* ── Global ────────────────────────────────────────────── */
QMainWindow, QWidget {{
    background-color: {COLORS["bg_main"]};
    color: {COLORS["text_primary"]};
    font-family: 'Segoe UI', 'Consolas', monospace;
    font-size: 13px;
}}

/* ── Scrollbars ─────────────────────────────────────────── */
QScrollBar:vertical {{
    background: {COLORS["bg_panel"]};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS["accent_dim"]};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
QScrollBar:horizontal {{ height: 6px; background: {COLORS["bg_panel"]}; border-radius: 3px; }}
QScrollBar::handle:horizontal {{ background: {COLORS["accent_dim"]}; border-radius: 3px; }}

/* ── Input Fields ───────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {COLORS["bg_card"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 8px;
    padding: 8px 12px;
    color: {COLORS["text_primary"]};
    selection-background-color: {COLORS["accent_dim"]};
}}
QLineEdit:focus, QTextEdit:focus {{
    border: 1px solid {COLORS["accent"]};
    background-color: {COLORS["bg_hover"]};
}}

/* ── Buttons ────────────────────────────────────────────── */
QPushButton {{
    background-color: {COLORS["bg_card"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 8px;
    padding: 8px 18px;
    color: {COLORS["text_primary"]};
    font-weight: 500;
}}
QPushButton:hover {{
    background-color: {COLORS["bg_hover"]};
    border: 1px solid {COLORS["accent_dim"]};
    color: {COLORS["accent"]};
}}
QPushButton:pressed {{
    background-color: {COLORS["border"]};
}}
QPushButton#accent_btn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #005577, stop:1 #007799);
    border: 1px solid {COLORS["accent"]};
    color: white;
    font-weight: 600;
}}
QPushButton#accent_btn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #0077aa, stop:1 #009922);
    border: 1px solid {COLORS["accent_glow"]};
}}
QPushButton#danger_btn {{
    background-color: rgba(200, 50, 60, 0.2);
    border: 1px solid #cc3344;
    color: #ff6677;
}}
QPushButton#danger_btn:hover {{
    background-color: rgba(200, 50, 60, 0.4);
}}

/* ── Tabs ───────────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {COLORS["border"]};
    background: {COLORS["bg_panel"]};
    border-radius: 8px;
}}
QTabBar::tab {{
    background: {COLORS["bg_card"]};
    border: 1px solid {COLORS["border"]};
    padding: 8px 16px;
    color: {COLORS["text_secondary"]};
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    min-width: 80px;
}}
QTabBar::tab:selected {{
    background: {COLORS["bg_hover"]};
    color: {COLORS["accent"]};
    border-bottom: 2px solid {COLORS["accent"]};
}}
QTabBar::tab:hover {{
    color: {COLORS["text_primary"]};
    background: {COLORS["bg_hover"]};
}}

/* ── ComboBox ───────────────────────────────────────────── */
QComboBox {{
    background-color: {COLORS["bg_card"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 6px;
    padding: 6px 12px;
    color: {COLORS["text_primary"]};
    min-width: 120px;
}}
QComboBox:hover {{ border: 1px solid {COLORS["accent_dim"]}; }}
QComboBox QAbstractItemView {{
    background-color: {COLORS["bg_card"]};
    border: 1px solid {COLORS["border"]};
    selection-background-color: {COLORS["bg_hover"]};
    color: {COLORS["text_primary"]};
}}

/* ── Slider ─────────────────────────────────────────────── */
QSlider::groove:horizontal {{
    height: 4px;
    background: {COLORS["border"]};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {COLORS["accent"]};
    width: 14px; height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}
QSlider::sub-page:horizontal {{ background: {COLORS["accent_dim"]}; border-radius: 2px; }}

/* ── CheckBox ───────────────────────────────────────────── */
QCheckBox {{ color: {COLORS["text_primary"]}; spacing: 8px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid {COLORS["border"]};
    background: {COLORS["bg_card"]};
}}
QCheckBox::indicator:checked {{
    background: {COLORS["accent"]};
    border: 1px solid {COLORS["accent_glow"]};
}}

/* ── GroupBox ───────────────────────────────────────────── */
QGroupBox {{
    border: 1px solid {COLORS["border"]};
    border-radius: 8px;
    margin-top: 12px;
    padding: 12px;
    color: {COLORS["accent"]};
    font-weight: 600;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 6px; }}

/* ── ListWidget ─────────────────────────────────────────── */
QListWidget {{
    background: {COLORS["bg_panel"]};
    border: 1px solid {COLORS["border"]};
    border-radius: 8px;
    outline: none;
}}
QListWidget::item {{
    padding: 6px 12px;
    border-radius: 4px;
    color: {COLORS["text_secondary"]};
}}
QListWidget::item:selected {{
    background: {COLORS["bg_hover"]};
    color: {COLORS["accent"]};
}}
QListWidget::item:hover {{
    background: {COLORS["bg_card"]};
    color: {COLORS["text_primary"]};
}}

/* ── Frames ─────────────────────────────────────────────── */
QFrame#separator {{
    background: {COLORS["border"]};
    max-height: 1px;
}}
"""


class ChatBubble(QFrame):
    """A single chat message bubble."""

    def __init__(self, role: str, content: str, parent=None):
        super().__init__(parent)
        self.role = role
        self._setup_ui(role, content)

    def _setup_ui(self, role: str, content: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        # Header row
        header = QHBoxLayout()
        header.setSpacing(8)

        if role == "user":
            icon_text = "👤"
            name = "You"
            bubble_color = COLORS["user_bubble"]
            border_color = "#1a3d55"
            name_color = "#7ab8d4"
        elif role == "assistant":
            icon_text = "⚡"
            name = "Aditya AI"
            bubble_color = COLORS["ai_bubble"]
            border_color = "#0d2535"
            name_color = COLORS["accent"]
        else:
            icon_text = "ℹ️"
            name = "System"
            bubble_color = COLORS["bg_panel"]
            border_color = COLORS["border"]
            name_color = COLORS["text_secondary"]

        icon_label = QLabel(icon_text)
        icon_label.setFixedSize(22, 22)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        name_label = QLabel(name)
        name_label.setStyleSheet(f"color: {name_color}; font-weight: 600; font-size: 12px;")

        time_label = QLabel(datetime.datetime.now().strftime("%H:%M"))
        time_label.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 11px;")

        header.addWidget(icon_label)
        header.addWidget(name_label)
        header.addStretch()
        header.addWidget(time_label)

        # Content
        content_label = QLabel(content)
        content_label.setWordWrap(True)
        content_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        content_label.setStyleSheet(
            f"color: {COLORS['text_primary']}; "
            f"font-size: 13px; "
            f"line-height: 1.5; "
            f"padding: 2px 0;"
        )

        layout.addLayout(header)
        layout.addWidget(content_label)

        self.setStyleSheet(
            f"QFrame {{ "
            f"background-color: {bubble_color}; "
            f"border: 1px solid {border_color}; "
            f"border-radius: 10px; "
            f"margin: 2px 4px; "
            f"}}"
        )


class StatusBar(QWidget):
    """Top status bar showing system info and AI status."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._start_clock()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(16)

        # Logo / Title
        self._title = QLabel("⚡ ADITYA AI")
        self._title.setStyleSheet(
            f"color: {COLORS['accent']}; "
            f"font-size: 16px; "
            f"font-weight: 700; "
            f"letter-spacing: 3px; "
            f"font-family: 'Consolas', monospace;"
        )

        # Separator
        sep = QLabel("|")
        sep.setStyleSheet(f"color: {COLORS['border']}; font-size: 18px;")

        # Status indicator
        self._status_dot = QLabel("●")
        self._status_dot.setStyleSheet(f"color: {COLORS['success']}; font-size: 14px;")

        self._status_text = QLabel("Ready")
        self._status_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")

        # AI Provider
        self._provider_label = QLabel("🤖 Ollama")
        self._provider_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; "
            f"font-size: 12px; "
            f"background: {COLORS['bg_card']}; "
            f"border: 1px solid {COLORS['border']}; "
            f"border-radius: 4px; "
            f"padding: 2px 8px;"
        )

        # Clock
        self._clock = QLabel()
        self._clock.setStyleSheet(
            f"color: {COLORS['text_primary']}; "
            f"font-family: 'Consolas', monospace; "
            f"font-size: 13px; "
            f"letter-spacing: 1px;"
        )

        layout.addWidget(self._title)
        layout.addWidget(sep)
        layout.addWidget(self._status_dot)
        layout.addWidget(self._status_text)
        layout.addStretch()
        layout.addWidget(self._provider_label)
        layout.addWidget(self._clock)

        self.setStyleSheet(
            f"background-color: {COLORS['bg_deep']}; "
            f"border-bottom: 1px solid {COLORS['border']};"
        )
        self.setFixedHeight(50)

    def _start_clock(self):
        self._update_clock()
        timer = QTimer(self)
        timer.timeout.connect(self._update_clock)
        timer.start(1000)

    def _update_clock(self):
        now = datetime.datetime.now()
        self._clock.setText(now.strftime("%a, %b %d  %H:%M:%S"))

    def set_status(self, status: str):
        color_map = {
            "Ready": COLORS["success"],
            "Listening": COLORS["accent"],
            "Thinking...": COLORS["warning"],
            "Speaking": "#aa77ff",
            "Paused": COLORS["text_dim"],
            "Error": COLORS["danger"],
        }
        color = color_map.get(status, COLORS["text_secondary"])
        self._status_dot.setStyleSheet(f"color: {color}; font-size: 14px;")
        self._status_text.setText(status)

    def set_provider(self, provider: str):
        icons = {"ollama": "🦙", "openai": "🤖"}
        icon = icons.get(provider.lower(), "🤖")
        self._provider_label.setText(f"{icon} {provider.capitalize()}")


class ChatPanel(QWidget):
    """Main chat interface."""

    message_submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Chat area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet(f"background: {COLORS['bg_main']};")

        self._chat_container = QWidget()
        self._chat_layout = QVBoxLayout(self._chat_container)
        self._chat_layout.setContentsMargins(8, 12, 8, 8)
        self._chat_layout.setSpacing(4)
        self._chat_layout.addStretch()

        self._scroll.setWidget(self._chat_container)

        # Input area
        input_bar = QWidget()
        input_bar.setStyleSheet(
            f"background: {COLORS['bg_deep']}; "
            f"border-top: 1px solid {COLORS['border']};"
        )
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(12, 10, 12, 10)
        input_layout.setSpacing(8)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Type a command or question... (Enter to send)")
        self._input.setMinimumHeight(42)
        self._input.setStyleSheet(
            f"QLineEdit {{ "
            f"background: {COLORS['bg_card']}; "
            f"border: 1px solid {COLORS['border']}; "
            f"border-radius: 21px; "
            f"padding: 0 16px; "
            f"color: {COLORS['text_primary']}; "
            f"font-size: 13px; "
            f"}} "
            f"QLineEdit:focus {{ border: 1px solid {COLORS['accent']}; }}"
        )
        self._input.returnPressed.connect(self._send_message)

        self._send_btn = QPushButton("Send ➤")
        self._send_btn.setObjectName("accent_btn")
        self._send_btn.setMinimumHeight(42)
        self._send_btn.setMinimumWidth(90)
        self._send_btn.clicked.connect(self._send_message)

        self._mic_btn = QPushButton("🎙️")
        self._mic_btn.setMinimumHeight(42)
        self._mic_btn.setMinimumWidth(42)
        self._mic_btn.setToolTip("Voice input")

        input_layout.addWidget(self._mic_btn)
        input_layout.addWidget(self._input)
        input_layout.addWidget(self._send_btn)

        layout.addWidget(self._scroll, 1)
        layout.addWidget(input_bar)

    def add_message(self, role: str, content: str):
        """Add a message bubble to the chat."""
        bubble = ChatBubble(role, content)
        # Insert before the stretch spacer
        self._chat_layout.insertWidget(
            self._chat_layout.count() - 1,
            bubble
        )
        # Auto-scroll to bottom
        QTimer.singleShot(50, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        vbar = self._scroll.verticalScrollBar()
        vbar.setValue(vbar.maximum())

    def _send_message(self):
        text = self._input.text().strip()
        if text:
            self._input.clear()
            self.message_submitted.emit(text)

    def clear(self):
        """Clear chat history."""
        while self._chat_layout.count() > 1:
            item = self._chat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()


class ActivityPanel(QWidget):
    """Right panel: activity log, memory viewer, system stats."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        tabs = QTabWidget()

        # ── Activity Tab ──────────────────────────────────────
        activity_widget = QWidget()
        activity_layout = QVBoxLayout(activity_widget)
        activity_layout.setContentsMargins(4, 4, 4, 4)

        self._activity_list = QListWidget()
        self._activity_list.setStyleSheet(
            f"QListWidget {{ background: {COLORS['bg_panel']}; border: none; }}"
            f"QListWidget::item {{ padding: 6px 8px; font-size: 12px; color: {COLORS['text_secondary']}; }}"
        )
        activity_layout.addWidget(QLabel("  Recent Actions"))
        activity_layout.addWidget(self._activity_list)

        # ── Memory Tab ────────────────────────────────────────
        memory_widget = QWidget()
        memory_layout = QVBoxLayout(memory_widget)
        memory_layout.setContentsMargins(4, 4, 4, 4)

        self._memory_list = QListWidget()
        memory_layout.addWidget(QLabel("  Stored Memories"))
        memory_layout.addWidget(self._memory_list)

        # ── Stats Tab ─────────────────────────────────────────
        stats_widget = QWidget()
        stats_layout = QVBoxLayout(stats_widget)
        stats_layout.setContentsMargins(8, 8, 8, 8)

        self._stats_text = QTextEdit()
        self._stats_text.setReadOnly(True)
        self._stats_text.setStyleSheet(
            f"background: {COLORS['bg_panel']}; "
            f"border: none; "
            f"color: {COLORS['accent']}; "
            f"font-family: Consolas, monospace; "
            f"font-size: 12px;"
        )
        stats_layout.addWidget(self._stats_text)

        tabs.addTab(activity_widget, "⚡ Activity")
        tabs.addTab(memory_widget, "🧠 Memory")
        tabs.addTab(stats_widget, "📊 Stats")

        layout.addWidget(tabs)

        # Auto-refresh stats
        self._stats_timer = QTimer()
        self._stats_timer.timeout.connect(self._refresh_stats)
        self._stats_timer.start(5000)
        self._refresh_stats()

    def add_activity(self, text: str):
        """Add an action to the activity log."""
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        item = QListWidgetItem(f"[{ts}] {text}")
        self._activity_list.insertItem(0, item)
        # Keep max 100 items
        while self._activity_list.count() > 100:
            self._activity_list.takeItem(self._activity_list.count() - 1)

    def update_memories(self, memories: list[dict]):
        """Update the memory viewer."""
        self._memory_list.clear()
        for mem in memories:
            text = f"{mem['key']}: {mem['value'][:60]}"
            self._memory_list.addItem(text)

    def _refresh_stats(self):
        """Refresh system stats display."""
        try:
            import psutil
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage("C:\\")

            text = (
                f"🖥️  CPU:    {cpu:.1f}%\n"
                f"💾  RAM:    {mem.percent:.1f}% ({mem.used/1e9:.1f}/{mem.total/1e9:.1f} GB)\n"
                f"💿  Disk:   {disk.percent:.1f}% ({disk.free/1e9:.1f} GB free)\n"
                f"\n"
                f"🕐  {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            self._stats_text.setPlainText(text)
        except Exception:
            pass


class SettingsPanel(QWidget):
    """Settings configuration panel."""

    settings_changed = pyqtSignal(str, object)  # (key, value)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("⚙️  Settings")
        title.setStyleSheet(f"color: {COLORS['accent']}; font-size: 16px; font-weight: 600;")
        layout.addWidget(title)

        # ── AI Provider ───────────────────────────────────────
        ai_group = QGroupBox("AI Provider")
        ai_layout = QVBoxLayout(ai_group)

        provider_row = QHBoxLayout()
        provider_row.addWidget(QLabel("Active Provider:"))
        self._provider_combo = QComboBox()
        self._provider_combo.addItems(["ollama", "openai"])
        self._provider_combo.currentTextChanged.connect(
            lambda v: self.settings_changed.emit("ai_provider", v)
        )
        provider_row.addWidget(self._provider_combo)
        ai_layout.addLayout(provider_row)

        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Ollama Model:"))
        self._model_input = QLineEdit("llama3.2")
        model_row.addWidget(self._model_input)
        ai_layout.addLayout(model_row)

        layout.addWidget(ai_group)

        # ── Voice ─────────────────────────────────────────────
        voice_group = QGroupBox("Voice Settings")
        voice_layout = QVBoxLayout(voice_group)

        self._always_listen = QCheckBox("Always Listening Mode")
        self._always_listen.setChecked(True)
        self._always_listen.toggled.connect(
            lambda v: self.settings_changed.emit("always_listening", v)
        )
        voice_layout.addWidget(self._always_listen)

        rate_row = QHBoxLayout()
        rate_row.addWidget(QLabel("Speech Rate:"))
        self._rate_slider = QSlider(Qt.Orientation.Horizontal)
        self._rate_slider.setRange(100, 300)
        self._rate_slider.setValue(180)
        self._rate_label = QLabel("180")
        self._rate_slider.valueChanged.connect(
            lambda v: (self._rate_label.setText(str(v)),
                       self.settings_changed.emit("voice_rate", v))
        )
        rate_row.addWidget(self._rate_slider)
        rate_row.addWidget(self._rate_label)
        voice_layout.addLayout(rate_row)

        layout.addWidget(voice_group)

        # ── Appearance ────────────────────────────────────────
        appearance_group = QGroupBox("Appearance")
        appearance_layout = QVBoxLayout(appearance_group)

        self._notifications = QCheckBox("Enable Notifications")
        self._notifications.setChecked(True)
        appearance_layout.addWidget(self._notifications)

        layout.addWidget(appearance_group)
        layout.addStretch()

        # Save button
        save_btn = QPushButton("💾  Save Settings")
        save_btn.setObjectName("accent_btn")
        save_btn.clicked.connect(self._save_settings)
        layout.addWidget(save_btn)

    def _save_settings(self):
        self.settings_changed.emit("saved", True)


class ConfirmationDialog(QDialog):
    """Security confirmation dialog for dangerous actions."""

    def __init__(self, action: str, details: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚠️  Confirmation Required")
        self.setFixedSize(420, 220)
        self.setStyleSheet(STYLESHEET)
        self._setup_ui(action, details)

    def _setup_ui(self, action: str, details: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # Warning icon + title
        title_row = QHBoxLayout()
        icon = QLabel("⚠️")
        icon.setStyleSheet("font-size: 28px;")
        title_lbl = QLabel(f"<b>{action}</b>")
        title_lbl.setStyleSheet(f"color: {COLORS['warning']}; font-size: 16px;")
        title_row.addWidget(icon)
        title_row.addWidget(title_lbl)
        title_row.addStretch()

        details_lbl = QLabel(details)
        details_lbl.setWordWrap(True)
        details_lbl.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        # Style buttons
        yes_btn = buttons.button(QDialogButtonBox.StandardButton.Yes)
        yes_btn.setText("✅  Confirm")
        yes_btn.setObjectName("danger_btn")

        no_btn = buttons.button(QDialogButtonBox.StandardButton.No)
        no_btn.setText("❌  Cancel")

        layout.addLayout(title_row)
        layout.addWidget(details_lbl)
        layout.addStretch()
        layout.addWidget(buttons)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self, assistant):
        super().__init__()
        self.assistant = assistant
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._setup_tray()
        self._setup_shortcuts()
        logger.info("Main window initialized.")

    def _setup_window(self):
        self.setWindowTitle("Aditya AI — Jarvis")
        self.setMinimumSize(900, 600)
        self.resize(1100, 750)
        self.setStyleSheet(STYLESHEET)

        # Center window
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - 1100) // 2
        y = (screen.height() - 750) // 2
        self.move(x, y)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Top Status Bar ────────────────────────────────────
        self._status_bar = StatusBar()
        main_layout.addWidget(self._status_bar)

        # ── Main Content Area ─────────────────────────────────
        content = QWidget()
        content.setStyleSheet(f"background: {COLORS['bg_main']};")
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Left sidebar nav
        self._nav = self._build_nav()
        content_layout.addWidget(self._nav)

        # Left separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet(f"color: {COLORS['border']};")
        content_layout.addWidget(sep)

        # Main content stack
        self._stack = QStackedWidget()
        self._chat_panel = ChatPanel()
        self._settings_panel = SettingsPanel()
        self._stack.addWidget(self._chat_panel)   # index 0
        self._stack.addWidget(self._settings_panel)  # index 1
        content_layout.addWidget(self._stack, 1)

        # Right separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet(f"color: {COLORS['border']};")
        content_layout.addWidget(sep2)

        # Right panel
        self._activity_panel = ActivityPanel()
        self._activity_panel.setFixedWidth(260)
        content_layout.addWidget(self._activity_panel)

        main_layout.addWidget(content, 1)

        # Show welcome message
        self._chat_panel.add_message(
            "assistant",
            "🚀 **Aditya AI is online.**\n\n"
            "I'm your personal Jarvis-style assistant. I can:\n"
            "• Control your PC, open apps, manage files\n"
            "• Search the web and browse for you\n"
            "• Generate code, documents, and presentations\n"
            "• Answer any question using local AI\n\n"
            "Try: _\"Open Chrome\"_ or _\"What is the weather today?\"_"
        )

    def _build_nav(self) -> QWidget:
        nav = QWidget()
        nav.setFixedWidth(56)
        nav.setStyleSheet(
            f"background: {COLORS['bg_deep']}; "
            f"border-right: 1px solid {COLORS['border']};"
        )
        layout = QVBoxLayout(nav)
        layout.setContentsMargins(4, 12, 4, 12)
        layout.setSpacing(4)

        buttons = [
            ("💬", "Chat", 0),
            ("⚙️", "Settings", 1),
        ]

        self._nav_buttons = []
        for icon, tooltip, idx in buttons:
            btn = QPushButton(icon)
            btn.setToolTip(tooltip)
            btn.setFixedSize(44, 44)
            btn.setStyleSheet(
                f"QPushButton {{ "
                f"background: transparent; "
                f"border: none; "
                f"border-radius: 8px; "
                f"font-size: 20px; "
                f"}} "
                f"QPushButton:hover {{ background: {COLORS['bg_hover']}; }}"
            )
            btn.clicked.connect(lambda checked, i=idx: self._stack.setCurrentIndex(i))
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)
            self._nav_buttons.append(btn)

        layout.addStretch()

        # Mic toggle
        self._mic_btn = QPushButton("🎙️")
        self._mic_btn.setFixedSize(44, 44)
        self._mic_btn.setToolTip("Toggle microphone")
        self._mic_btn.setCheckable(True)
        self._mic_btn.setChecked(True)
        self._mic_btn.setStyleSheet(
            f"QPushButton {{ "
            f"background: rgba(0, 212, 255, 0.1); "
            f"border: 1px solid {COLORS['accent_dim']}; "
            f"border-radius: 8px; "
            f"font-size: 18px; "
            f"}} "
            f"QPushButton:checked {{ background: rgba(0, 212, 255, 0.2); border: 1px solid {COLORS['accent']}; }}"
        )
        self._mic_btn.toggled.connect(self._toggle_mic)
        layout.addWidget(self._mic_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        return nav

    def _connect_signals(self):
        """Connect assistant signals to GUI updates."""
        a = self.assistant

        # Chat
        self._chat_panel.message_submitted.connect(a.process_text_input)
        a.message_received.connect(self._on_message)
        a.status_changed.connect(self._status_bar.set_status)
        a.action_logged.connect(self._activity_panel.add_activity)
        a.error_occurred.connect(lambda e: self._activity_panel.add_activity(f"ERROR: {e}"))

        # Listening
        a.listening_started.connect(lambda: self._status_bar.set_status("Listening"))
        a.listening_stopped.connect(lambda: self._status_bar.set_status("Processing..."))
        a.thinking_started.connect(lambda: self._status_bar.set_status("Thinking..."))
        a.thinking_stopped.connect(lambda: self._status_bar.set_status("Ready"))

        # Confirmation
        a.confirmation_required.connect(self._show_confirmation)

        # Settings
        self._settings_panel.settings_changed.connect(self._on_setting_changed)

    def _setup_tray(self):
        """Setup system tray icon."""
        try:
            self._tray = QSystemTrayIcon(self)
            self._tray.setToolTip("Aditya AI — Jarvis")

            tray_menu = QMenu()

            show_action = QAction("Show Window", self)
            show_action.triggered.connect(self.show)

            hide_action = QAction("Hide to Tray", self)
            hide_action.triggered.connect(self.hide)

            quit_action = QAction("Quit", self)
            quit_action.triggered.connect(self._quit)

            tray_menu.addAction(show_action)
            tray_menu.addAction(hide_action)
            tray_menu.addSeparator()
            tray_menu.addAction(quit_action)

            self._tray.setContextMenu(tray_menu)
            self._tray.activated.connect(self._tray_clicked)
            self._tray.show()
        except Exception as e:
            logger.warning(f"Tray icon error: {e}")

    def _setup_shortcuts(self):
        """Keyboard shortcuts."""
        # Ctrl+L: focus input
        QShortcut(
            QKeySequence("Ctrl+L"), self,
            activated=lambda: self._chat_panel._input.setFocus()
        )
        # Ctrl+K: clear chat
        QShortcut(
            QKeySequence("Ctrl+K"), self,
            activated=self._chat_panel.clear
        )

    # ── Event Handlers ────────────────────────────────────────

    def _on_message(self, role: str, content: str):
        """Handle new message from assistant."""
        self._chat_panel.add_message(role, content)
        if role == "assistant":
            self._activity_panel.add_activity(f"AI responded ({len(content)} chars)")

    def _show_confirmation(self, action: str, details: str):
        """Show confirmation dialog for dangerous actions."""
        dialog = ConfirmationDialog(action, details, self)
        result = dialog.exec()
        self.assistant.confirm_action(result == QDialog.DialogCode.Accepted)

    def _toggle_mic(self, checked: bool):
        """Toggle microphone on/off."""
        if checked:
            self.assistant.resume()
            self._status_bar.set_status("Ready")
        else:
            self.assistant.pause()
            self._status_bar.set_status("Paused")

    def _on_setting_changed(self, key: str, value):
        """Apply setting changes."""
        if key == "ai_provider":
            self.assistant.switch_ai_provider(value)
            self._status_bar.set_provider(value)
        elif key == "voice_rate":
            self.assistant.speaker.set_rate(value)
        elif key == "always_listening":
            if value:
                self.assistant.resume()
            else:
                self.assistant.pause()

    def _tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()
            self.activateWindow()

    def _quit(self):
        self.assistant.shutdown()
        QApplication.quit()

    def closeEvent(self, event):
        """Minimize to tray instead of closing."""
        try:
            if hasattr(self, "_tray") and self._tray.isVisible():
                self.hide()
                self._tray.showMessage(
                    "Aditya AI",
                    "Running in background. Double-click tray icon to restore.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000,
                )
                event.ignore()
                return
        except Exception:
            pass
        self._quit()
        event.accept()
