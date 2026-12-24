"""
settings.py — Settings Page for Digital Wellbeing.
Redesigned with clean category navigation, responsive density,
polished 3-option Appearance Segmented Selector, dynamic theme contrast,
and the SafeBrowse content filter.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal, QSize, QTimer, QRect, QPoint, QThread
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QMessageBox,
    QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
    QListWidget, QListWidgetItem, QStackedWidget, QSizePolicy, QLineEdit,
    QProgressBar, QCheckBox, QInputDialog, QLayout, QTextEdit
)

from core.logger import logger
from ui.widgets.fluent import FluentButton
from database.repository import Repository
from settings.manager import SettingsManager
from utils.autostart import disable_autostart, enable_autostart, is_autostart_enabled
from utils.csv_exporter import CSVExporter
from ui.theme import ThemeManager


class _WeatherLookupWorker(QThread):
    result_ready = Signal(object)

    def __init__(self, callback, parent=None) -> None:
        super().__init__(parent)
        self._callback = callback

    def run(self) -> None:
        try:
            result = self._callback()
        except Exception as exc:
            result = exc
        self.result_ready.emit(result)


class _FlowLayout(QLayout):
    """Wrapping layout that arranges pill/tablet widgets across rows."""

    def __init__(self, parent=None, margin: int = 0, h_spacing: int = 8, v_spacing: int = 8) -> None:
        super().__init__(parent)
        self._items = []
        self._h_spacing = h_spacing
        self._v_spacing = v_spacing
        self.setContentsMargins(margin, margin, margin, margin)

    def __del__(self) -> None:
        item = self.takeAt(0)
        while item is not None:
            item = self.takeAt(0)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index: int):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    def minimumSize(self) -> QSize:
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect: QRect, test_only: bool) -> int:
        m = self.contentsMargins()
        effective = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x = effective.x()
        y = effective.y()
        line_height = 0

        for item in self._items:
            sz = item.sizeHint()
            next_x = x + sz.width() + self._h_spacing
            if next_x - self._h_spacing > effective.right() and line_height > 0:
                x = effective.x()
                y = y + line_height + self._v_spacing
                next_x = x + sz.width() + self._h_spacing
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), sz))

            x = next_x
            line_height = max(line_height, sz.height())

        return y + line_height - rect.y() + m.bottom()


class _BlockedChipWidget(QFrame):
    """Pill/tablet displaying one blocked site or topic with a right-side × remove button."""

    removed = Signal(str)

    def __init__(self, text: str, is_topic: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.text = text
        self._is_topic = is_topic
        self.setObjectName("blocked_chip")
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

        row = QHBoxLayout(self)
        row.setContentsMargins(11, 5, 6, 5)
        row.setSpacing(6)

        self._label = QLabel(text)
        self._label.setObjectName("blocked_chip_label")
        self._label.setToolTip(text)
        row.addWidget(self._label)

        self._remove_btn = QPushButton("×")
        self._remove_btn.setObjectName("blocked_chip_remove")
        self._remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._remove_btn.setFixedSize(20, 20)
        self._remove_btn.setToolTip(f"Remove {text}")
        self._remove_btn.clicked.connect(lambda: self.removed.emit(self.text))
        row.addWidget(self._remove_btn)

        self.apply_theme(ThemeManager.instance())

    def apply_theme(self, tm: ThemeManager) -> None:
        if self._is_topic:
            bg = tm.color("indigo_bg")
            border = tm.color("indigo_border")
            text_color = tm.color("text_main")
            rm_color = tm.color("text_sub")
        else:
            bg = tm.color("accent_tint_bg")
            border = tm.color("accent_tint_border")
            text_color = tm.color("text_main")
            rm_color = tm.color("text_sub")

        self.setStyleSheet(f"""
            QFrame#blocked_chip {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 14px;
            }}
            QLabel#blocked_chip_label {{
                background: transparent;
                border: none;
                color: {text_color};
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton#blocked_chip_remove {{
                background: transparent;
                border: none;
                border-radius: 10px;
                color: {rm_color};
                font-size: 15px;
                font-weight: 700;
                padding: 0px 0px 2px 0px;
            }}
            QPushButton#blocked_chip_remove:hover {{
                background-color: {tm.color('danger_bg')};
                color: {tm.color('danger_text')};
            }}
        """)


class _ChipListCard(QFrame):
    """Settings card with inline add bar, count badge, clear-all, and wrapping pill cloud."""

    add_requested = Signal(str)
    remove_requested = Signal(str)
    clear_requested = Signal()

    def __init__(
        self,
        title: str,
        description: str,
        placeholder: str,
        add_label: str,
        empty_text: str,
        is_topic: bool = False,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("settings_card")
        self._empty_text = empty_text
        self._is_topic = is_topic
        self._chips: list[_BlockedChipWidget] = []
        self._status_timer = QTimer(self)
        self._status_timer.setSingleShot(True)
        self._status_timer.timeout.connect(self._clear_status)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        # Header: title + count badge + Clear all
        header = QHBoxLayout()
        header.setSpacing(8)
        self._title_lbl = QLabel(title)
        self._title_lbl.setObjectName("setting_label")
        header.addWidget(self._title_lbl)

        self._count_badge = QLabel("0")
        self._count_badge.setObjectName("chip_count_badge")
        self._count_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._count_badge.setMinimumWidth(24)
        header.addWidget(self._count_badge)

        header.addStretch()

        self._clear_btn = QPushButton("Clear all")
        self._clear_btn.setObjectName("secondary_action_btn")
        self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._clear_btn.clicked.connect(self.clear_requested.emit)
        self._clear_btn.setVisible(False)
        header.addWidget(self._clear_btn)
        root.addLayout(header)

        # Description
        self._desc_lbl = QLabel(description)
        self._desc_lbl.setObjectName("setting_desc")
        self._desc_lbl.setWordWrap(True)
        root.addWidget(self._desc_lbl)

        # Inline add row
        input_row = QHBoxLayout()
        input_row.setSpacing(8)
        self._input = QLineEdit()
        self._input.setObjectName("settings_line_edit")
        self._input.setPlaceholderText(placeholder)
        self._input.returnPressed.connect(self._emit_add)
        input_row.addWidget(self._input, 1)

        self._add_btn = QPushButton(add_label)
        self._add_btn.setObjectName("secondary_action_btn")
        self._add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._add_btn.clicked.connect(self._emit_add)
        input_row.addWidget(self._add_btn)
        root.addLayout(input_row)

        # Inline feedback label (hidden when idle)
        self._status_lbl = QLabel("")
        self._status_lbl.setObjectName("chip_status_label")
        self._status_lbl.setWordWrap(True)
        self._status_lbl.setVisible(False)
        root.addWidget(self._status_lbl)

        # Wrapping pill container (expands to show ALL items)
        self._container = QFrame()
        self._container.setObjectName("chip_cloud_container")
        self._container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        container_layout = QVBoxLayout(self._container)
        container_layout.setContentsMargins(10, 10, 10, 10)
        container_layout.setSpacing(0)

        self._empty_lbl = QLabel(empty_text)
        self._empty_lbl.setObjectName("chip_empty_label")
        self._empty_lbl.setWordWrap(True)
        self._empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self._empty_lbl)

        self._flow_host = QWidget()
        self._flow_host.setObjectName("chip_flow_host")
        self._flow_host.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._flow = _FlowLayout(self._flow_host, margin=0, h_spacing=8, v_spacing=8)
        container_layout.addWidget(self._flow_host)

        root.addWidget(self._container)

        self.apply_theme(ThemeManager.instance())

    def _emit_add(self) -> None:
        raw = self._input.text().strip()
        if not raw:
            self.show_status("Enter a value first.", kind="warning")
            return
        self.add_requested.emit(raw)

    def clear_input(self) -> None:
        self._input.clear()

    def set_items(self, items: list[str]) -> None:
        # Remove existing chip widgets
        while self._flow.count() > 0:
            layout_item = self._flow.takeAt(0)
            widget = layout_item.widget() if layout_item else None
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        self._chips.clear()

        tm = ThemeManager.instance()
        for value in items:
            chip = _BlockedChipWidget(value, is_topic=self._is_topic, parent=self._flow_host)
            chip.removed.connect(self.remove_requested.emit)
            chip.apply_theme(tm)
            self._flow.addWidget(chip)
            self._chips.append(chip)

        count = len(items)
        self._count_badge.setText(str(count))
        self._clear_btn.setVisible(count > 0)
        self._empty_lbl.setVisible(count == 0)
        self._flow_host.setVisible(count > 0)
        self._flow.invalidate()
        self._flow_host.updateGeometry()
        self._container.updateGeometry()
        self.updateGeometry()

    def item_texts(self) -> list[str]:
        return [chip.text for chip in self._chips]

    def show_status(self, message: str, kind: str = "info") -> None:
        tm = ThemeManager.instance()
        if kind == "error":
            color = tm.color("danger_text")
        elif kind == "warning":
            color = tm.color("warning_text")
        elif kind == "success":
            color = tm.color("success_text")
        else:
            color = tm.color("accent")
        self._status_lbl.setStyleSheet(
            f"color: {color}; font-size: 12px; font-weight: 500; background: transparent; border: none;"
        )
        self._status_lbl.setText(message)
        self._status_lbl.setVisible(True)
        self._status_timer.start(3500)

    def _clear_status(self) -> None:
        self._status_lbl.setVisible(False)
        self._status_lbl.setText("")

    def apply_theme(self, tm: ThemeManager) -> None:
        badge_bg = tm.color("indigo_bg") if self._is_topic else tm.color("accent_tint_bg")
        badge_text = tm.color("indigo_text") if self._is_topic else tm.color("accent")
        self._count_badge.setStyleSheet(f"""
            QLabel#chip_count_badge {{
                background-color: {badge_bg};
                color: {badge_text};
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: 700;
                border: none;
            }}
        """)
        self._container.setStyleSheet(f"""
            QFrame#chip_cloud_container {{
                background-color: {tm.color('surface_secondary')};
                border: 1px solid {tm.color('border')};
                border-radius: 10px;
            }}
            QWidget#chip_flow_host {{
                background: transparent;
                border: none;
            }}
            QLabel#chip_empty_label {{
                color: {tm.color('text_muted')};
                font-size: 12px;
                padding: 12px 8px;
                background: transparent;
                border: none;
            }}
        """)
        for chip in self._chips:
            chip.apply_theme(tm)


class SettingsPage(QWidget):
    settings_changed = Signal()
    theme_changed_req = Signal(str)
    manual_update_requested = Signal()
    update_now_requested = Signal()
    update_later_requested = Signal()

    def __init__(self, tracker=None, protection_manager=None, parent=None) -> None:
        super().__init__(parent)
        self._sm = SettingsManager()
        self._tracker = tracker
        self._protection_manager = protection_manager
        
        self._pending_changes = False
        self._weather_lookup_workers: list[_WeatherLookupWorker] = []
        self._theme_btns: dict[str, QPushButton] = {}
        self._selected_theme = self._sm.theme

        self._ext_pairing_timer = QTimer(self)
        self._ext_pairing_timer.setInterval(1000)
        self._ext_pairing_timer.timeout.connect(self._update_ext_pairing_countdown)
        self._ext_code_expires_at = 0.0
        self._ext_active_code = ""
        
        self._setup_ui()
        self._load_values()
        
        ThemeManager.instance().theme_changed.connect(self._apply_theme)
        self._apply_theme(ThemeManager.instance().is_dark)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        # Quiet, clear page header following the product type scale.
        title_box = QVBoxLayout()
        title_box.setSpacing(6)

        eyebrow = QLabel("PREFERENCES")
        eyebrow.setObjectName("settings_eyebrow")

        title = QLabel("Settings")
        title.setObjectName("page_title")
        subtitle = QLabel("Shape how Digital Wellbeing works for you.")
        subtitle.setObjectName("page_subtitle")
        title_box.addWidget(eyebrow)
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)

        # Navigation and content sit on a shared, restrained surface system.
        split_layout = QHBoxLayout()
        split_layout.setSpacing(20)
        
        nav_panel = QFrame()
        nav_panel.setObjectName("settings_nav_panel")
        nav_layout = QVBoxLayout(nav_panel)
        nav_layout.setContentsMargins(10, 14, 10, 12)
        nav_layout.setSpacing(10)

        nav_heading = QLabel("YOUR SETTINGS")
        nav_heading.setObjectName("settings_nav_heading")
        nav_layout.addWidget(nav_heading)

        self._sidebar = QListWidget()
        self._sidebar.setObjectName("settings_sidebar")
        self._sidebar.setMinimumWidth(190)
        self._sidebar.setMaximumWidth(220)
        self._sidebar.currentRowChanged.connect(self._on_sidebar_changed)
        nav_layout.addWidget(self._sidebar, 1)
        split_layout.addWidget(nav_panel)

        # Right content stack keeps existing settings and controls intact.
        self._stack = QStackedWidget()
        self._stack.setObjectName("settings_content_stack")
        split_layout.addWidget(self._stack, 1)
        
        layout.addLayout(split_layout, 1)
        
        # Build Pages
        self._build_pages()
        
        # Keep the save action visually separate from the settings content.
        save_row = QHBoxLayout()
        save_row.addStretch()
        
        self._save_btn = QPushButton("Save Preferences")
        self._save_btn.setObjectName("save_btn")
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.clicked.connect(self._save)
        save_row.addWidget(self._save_btn)
        
        layout.addLayout(save_row)

    def _build_pages(self):
        categories = []

        # 1. General (System & Startup)
        gen_page = QWidget()
        gen_layout = QVBoxLayout(gen_page)
        gen_layout.setContentsMargins(0, 0, 0, 0)
        gen_layout.setSpacing(14)
        
        gen_layout.addWidget(self._create_section_title("System & startup"))
        
        self._autostart_check, row1 = self._create_toggle_row(
            "Launch on Windows Login",
            "Automatically start tracking when Windows boots up"
        )
        gen_layout.addWidget(row1)
        
        self._minimize_tray_check, row2 = self._create_toggle_row(
            "Minimize to System Tray",
            "Keep background tracking active in notification area when closed"
        )
        gen_layout.addWidget(row2)

        # Personalization
        gen_layout.addSpacing(6)
        gen_layout.addWidget(self._create_section_title("Personalization"))
        self._display_name_edit, row_name = self._create_text_input_row(
            "Display Name",
            "Your preferred name for personalized greetings on the Home screen (stored locally only)",
            placeholder="Enter your name"
        )
        gen_layout.addWidget(row_name)

        gen_layout.addStretch()
        categories.append(("General", "Startup and window behavior"))
        self._stack.addWidget(self._wrap_scroll(gen_page))

        # 2. Appearance & Theme (Dedicated prominent section)
        app_page = QWidget()
        app_layout = QVBoxLayout(app_page)
        app_layout.setContentsMargins(0, 0, 0, 0)
        app_layout.setSpacing(14)
        
        app_layout.addWidget(self._create_section_title("Appearance"))
        
        theme_card = QFrame()
        theme_card.setObjectName("settings_card")
        tc_layout = QVBoxLayout(theme_card)
        tc_layout.setContentsMargins(20, 18, 20, 18)
        tc_layout.setSpacing(12)
        
        tc_header = QVBoxLayout()
        tc_header.setSpacing(3)
        lbl_t_title = QLabel("Choose Visual Mode")
        lbl_t_title.setObjectName("setting_label")
        lbl_t_desc = QLabel("Choose how Digital Wellbeing looks across every page, dialog, and control.")
        lbl_t_desc.setObjectName("setting_desc")
        lbl_t_desc.setWordWrap(True)
        tc_header.addWidget(lbl_t_title)
        tc_header.addWidget(lbl_t_desc)
        tc_layout.addLayout(tc_header)
        
        # Segmented Theme Buttons
        theme_btn_layout = QHBoxLayout()
        theme_btn_layout.setSpacing(10)
        
        options = [
            ("System", "system", "Follow Windows theme"),
            ("Dark", "dark", "Aurora dark mode"),
            ("Light", "light", "Aurora light mode"),
        ]
        
        for text, val, sub in options:
            btn = QPushButton(text)
            btn.setObjectName("theme_choice_btn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(44)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.clicked.connect(lambda _, v=val: self._on_theme_selected(v))
            self._theme_btns[val] = btn
            theme_btn_layout.addWidget(btn)
            
        tc_layout.addLayout(theme_btn_layout)
        app_layout.addWidget(theme_card)

        # UI density (page rhythm; applies to every page)
        density_card = QFrame()
        density_card.setObjectName("settings_card")
        density_layout = QHBoxLayout(density_card)
        density_layout.setContentsMargins(20, 16, 20, 16)
        density_layout.setSpacing(16)
        density_text = QVBoxLayout()
        density_text.setSpacing(2)
        density_title = QLabel("Interface Density")
        density_title.setObjectName("setting_label")
        density_desc = QLabel("Comfortable spacing or a tighter, information-dense layout.")
        density_desc.setObjectName("setting_desc")
        density_desc.setWordWrap(True)
        density_text.addWidget(density_title)
        density_text.addWidget(density_desc)
        density_layout.addLayout(density_text, 1)
        self._density_combo = QComboBox()
        self._density_combo.addItem("Comfortable", "comfortable")
        self._density_combo.addItem("Compact", "compact")
        idx = self._density_combo.findData(self._sm.ui_density)
        self._density_combo.setCurrentIndex(max(0, idx))
        self._density_combo.setFixedWidth(150)
        self._density_combo.currentIndexChanged.connect(self._on_density_changed)
        density_layout.addWidget(self._density_combo)
        app_layout.addWidget(density_card)

        # Sound Feedback (haptics-lite)
        self._sound_check, sound_row = self._create_toggle_row(
            "Interaction Sounds",
            "Play subtle system sounds on toggles, alerts, and completed sessions (haptic-style feedback)"
        )
        self._sound_check.setChecked(self._sm.get_bool("sound_feedback", True))
        self._sound_check.toggled.connect(self._on_sound_feedback_changed)
        app_layout.addWidget(sound_row)

        # Apple Liquid Glass Aesthetic
        self._liquid_glass_check, liquid_glass_row = self._create_toggle_row(
            "Liquid Glass Aesthetic",
            "Apple-inspired frosted glassmorphism, dynamic translucency, and optical specular highlights (active on Focus page)"
        )
        self._liquid_glass_check.setChecked(self._sm.liquid_glass_enabled)
        self._liquid_glass_check.toggled.connect(self._on_liquid_glass_changed)
        app_layout.addWidget(liquid_glass_row)

        app_layout.addStretch()
        categories.append(("Appearance", "Theme and visual mode"))
        self._stack.addWidget(self._wrap_scroll(app_page))

        # 3. Tracking & Limits
        track_page = QWidget()
        track_layout = QVBoxLayout(track_page)
        track_layout.setContentsMargins(0, 0, 0, 0)
        track_layout.setSpacing(14)
        
        track_layout.addWidget(self._create_section_title("Tracking"))
        
        idle_row, self._idle_spin = self._create_spin_row(
            "Inactivity Idle Threshold",
            "Minutes of zero input before marking computer status as idle",
            1, 60, " min"
        )
        track_layout.addWidget(idle_row)
        
        self._debug_tracking_check, row3 = self._create_toggle_row(
            "Debug Tracking Log",
            "Log structured process transitions to disk for diagnostics"
        )
        track_layout.addWidget(row3)
        
        track_layout.addSpacing(6)
        track_layout.addWidget(self._create_section_title("Notifications & limits"))
        
        self._notif_check, row4 = self._create_toggle_row(
            "System Notifications",
            "Deliver Windows toast notifications for focus & limit milestones"
        )
        track_layout.addWidget(row4)
        
        limit_row, self._limit_spin = self._create_spin_row(
            "Daily Screen Time Alert",
            "Notify when total daily active screen time crosses this limit",
            30, 1440, " min", step=30
        )
        track_layout.addWidget(limit_row)
        
        track_layout.addStretch()
        categories.append(("Tracking", "Idle detection and daily limits"))
        self._stack.addWidget(self._wrap_scroll(track_page))

        # 4. SleepGuard
        sg_page = QWidget()
        sg_layout = QVBoxLayout(sg_page)
        sg_layout.setContentsMargins(0, 0, 0, 0)
        sg_layout.setSpacing(14)
        
        sg_layout.addWidget(self._create_section_title("SleepGuard"))
        
        self._sg_enable_check, r1 = self._create_toggle_row(
            "Enable SleepGuard",
            "Monitor extended inactivity and safely trigger bedtime power actions"
        )
        sg_layout.addWidget(r1)
        
        sg_a_row, self._sg_action_combo = self._create_combo_row(
            "Inactivity Action",
            "Power action to execute when timeout is reached",
            [("Lock Computer", "lock"), ("Sleep", "sleep"), ("Hibernate", "hibernate"), ("Shut Down", "shutdown")]
        )
        sg_layout.addWidget(sg_a_row)
        
        sg_t_row, self._sg_timeout_spin = self._create_spin_row(
            "Idle Timeout",
            "Minutes of continuous inactivity required",
            5, 120, " min", step=5
        )
        sg_layout.addWidget(sg_t_row)
        
        sg_c_row, self._sg_countdown_spin = self._create_spin_row(
            "Warning Countdown Duration",
            "Grace seconds to display the cancelable warning dialog",
            10, 300, " sec", step=10
        )
        sg_layout.addWidget(sg_c_row)
        
        sg_layout.addSpacing(6)
        sg_layout.addWidget(self._create_section_title("Media awareness"))
        
        sg_m_row, self._sg_mode_combo = self._create_combo_row(
            "Media Playback Rule",
            "Inactivity handling while watching video or audio",
            [
                ("Smart - Trigger after extended media threshold", "smart"),
                ("Always Allow - Never trigger during media playback", "media"),
                ("Strict - Ignore media playback", "strict")
            ]
        )
        self._sg_mode_combo.currentIndexChanged.connect(self._on_sg_mode_changed)
        sg_layout.addWidget(sg_m_row)
        
        sg_mt_row, self._sg_media_timeout_combo = self._create_combo_row(
            "Extended Media Idle Timeout",
            "Threshold when media playback is detected",
            [("Never", -1), ("5 min", 5), ("10 min", 10), ("15 min", 15), ("30 min", 30), ("60 min", 60)]
        )
        sg_layout.addWidget(sg_mt_row)
        
        sg_layout.addSpacing(6)
        sg_layout.addWidget(self._create_section_title("Developer"))
        sg_test_row, self._sg_test_timeout_combo = self._create_combo_row(
            "Rapid Test Mode",
            "Override timeout for testing countdown",
            [("Off (Production Standard)", 0), ("10 seconds", 10), ("20 seconds", 20), ("30 seconds", 30), ("1 minute", 60)]
        )
        sg_layout.addWidget(sg_test_row)
        
        sg_layout.addStretch()
        categories.append(("SleepGuard", "Bedtime inactivity rules"))
        self._stack.addWidget(self._wrap_scroll(sg_page))

        # 5. Security & Protection
        prot_page = QWidget()
        prot_layout = QVBoxLayout(prot_page)
        prot_layout.setContentsMargins(0, 0, 0, 0)
        prot_layout.setSpacing(14)

        if self._protection_manager:
            from ui.widgets.protection_section import ProtectionSection
            prot_card = QFrame()
            prot_card.setObjectName("settings_card")
            card_l = QVBoxLayout(prot_card)
            card_l.setContentsMargins(20, 20, 20, 20)
            card_l.addWidget(ProtectionSection(self._protection_manager))
            prot_layout.addWidget(prot_card)

        try:
            from ui.widgets.safebrowse_section import SafeBrowseSection
            prot_layout.addWidget(SafeBrowseSection())
        except Exception as exc:
            logger.warning(f"SafeBrowse section unavailable: {exc}")

        prot_layout.addStretch()
        categories.append(("Security", "App Locker, SafeBrowse, Windows Hello"))
        self._stack.addWidget(self._wrap_scroll(prot_page))

        # 5b. Parental controls
        categories.append(("Parental Controls", "Short-form and content blocking"))
        self._stack.addWidget(self._wrap_scroll(self._build_parental_page()))

        # 5c. Productivity
        categories.append(("Productivity", "Focus defaults and attention nudges"))
        self._stack.addWidget(self._wrap_scroll(self._build_productivity_page()))

        # 5d. Browser Extension Companion
        categories.append(("Browser Extension", "Pairing, sub-path rules, and feed shield"))
        self._stack.addWidget(self._wrap_scroll(self._build_extension_page()))

        # 6. Data Management
        data_page = QWidget()
        data_layout = QVBoxLayout(data_page)
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setSpacing(14)
        
        data_layout.addWidget(self._create_section_title("Storage & retention"))
        
        ret_row, self._retention_combo = self._create_combo_row(
            "History Retention",
            "Automatically prune older raw activity sessions",
            [("30 Days", 30), ("90 Days", 90), ("1 Year", 365), ("Unlimited (Keep Forever)", -1)]
        )
        data_layout.addWidget(ret_row)
        
        data_layout.addSpacing(6)
        data_layout.addWidget(self._create_section_title("Export & backup"))
        
        export_row, self._export_range_combo = self._create_combo_row(
            "Export Sessions (CSV)",
            "Generate offline CSV report",
            [("Today", 0), ("Past 7 Days", 7), ("Past 30 Days", 30), ("This Month", 99)]
        )
        btn_exp = QPushButton("Export CSV")
        btn_exp.setObjectName("secondary_action_btn")
        btn_exp.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_exp.clicked.connect(self._on_export_csv)
        export_row.layout().addWidget(btn_exp)
        data_layout.addWidget(export_row)
        
        db_row = QFrame()
        db_row.setObjectName("settings_card")
        db_l = QHBoxLayout(db_row)
        db_c = QVBoxLayout()
        db_lbl = QLabel("Backup & Restore Database")
        db_lbl.setObjectName("setting_label")
        db_desc = QLabel("Save an exact snapshot of your SQLite tracking database or restore an existing backup.")
        db_desc.setObjectName("setting_desc")
        db_desc.setWordWrap(True)
        db_c.addWidget(db_lbl)
        db_c.addWidget(db_desc)
        db_l.addLayout(db_c, 1)

        btn_bak = QPushButton("Backup DB")
        btn_bak.setObjectName("secondary_action_btn")
        btn_bak.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_bak.clicked.connect(self._on_backup_db)
        
        btn_res = QPushButton("Restore DB")
        btn_res.setObjectName("secondary_action_btn")
        btn_res.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_res.clicked.connect(self._on_restore_db)
        
        db_l.addWidget(btn_bak)
        db_l.addWidget(btn_res)
        data_layout.addWidget(db_row)
        
        clr_row = QFrame()
        clr_row.setObjectName("settings_card")
        clr_l = QHBoxLayout(clr_row)
        clr_c = QVBoxLayout()
        clr_lbl = QLabel("Clear Tracking History")
        clr_lbl.setObjectName("setting_label")
        clr_desc = QLabel("Permanently purge all recorded sessions from your local database. Cannot be undone.")
        clr_desc.setObjectName("setting_desc")
        clr_desc.setWordWrap(True)
        clr_c.addWidget(clr_lbl)
        clr_c.addWidget(clr_desc)
        clr_l.addLayout(clr_c, 1)

        self._clear_btn = QPushButton("Clear History")
        self._clear_btn.setObjectName("danger_btn")
        self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._clear_btn.clicked.connect(self._on_clear_history)
        clr_l.addWidget(self._clear_btn)
        data_layout.addWidget(clr_row)
        
        self._data_status_lbl = QLabel("")
        self._data_status_lbl.setObjectName("data_status")
        data_layout.addWidget(self._data_status_lbl)
        
        data_layout.addStretch()
        categories.append(("Data & Storage", "Export, backup, and local storage limits"))
        self._stack.addWidget(self._wrap_scroll(data_page))
        
        # 7. About & Privacy (Dedicated Section for Local-First & Zero Telemetry)
        upd_page = QWidget()
        upd_layout = QVBoxLayout(upd_page)
        upd_layout.setContentsMargins(0, 0, 0, 0)
        upd_layout.setSpacing(14)
        
        upd_layout.addWidget(self._create_section_title("About & updates"))
        
        from core.constants import APP_VERSION, APP_NAME
        upd_card = QFrame()
        upd_card.setObjectName("settings_card")
        upd_card_l = QVBoxLayout(upd_card)
        upd_card_l.setContentsMargins(20, 18, 20, 18)
        upd_card_l.setSpacing(14)

        # Version & Status Row
        ver_status_layout = QHBoxLayout()
        ver_status_layout.setSpacing(24)

        # Current Version Column
        cur_ver_col = QVBoxLayout()
        cur_ver_col.setSpacing(3)
        cur_ver_title = QLabel("Current Version")
        cur_ver_title.setObjectName("setting_desc")
        self._upd_current_version_lbl = QLabel(APP_VERSION)
        self._upd_current_version_lbl.setObjectName("setting_label")
        self._upd_current_version_lbl.setStyleSheet("font-size: 16px; font-weight: 700;")
        cur_ver_col.addWidget(cur_ver_title)
        cur_ver_col.addWidget(self._upd_current_version_lbl)
        ver_status_layout.addLayout(cur_ver_col)

        ver_status_layout.addSpacing(16)

        # Update Status Column
        status_col = QVBoxLayout()
        status_col.setSpacing(3)
        status_title = QLabel("Update Status")
        status_title.setObjectName("setting_desc")
        self._upd_status_lbl = QLabel("You're up to date")
        self._upd_status_lbl.setObjectName("update_status_label")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #0A84FF;")
        status_col.addWidget(status_title)
        status_col.addWidget(self._upd_status_lbl)
        ver_status_layout.addLayout(status_col, 1)

        upd_card_l.addLayout(ver_status_layout)

        # Progress / Installing state row (shown during download / install)
        self._upd_progress_col = QVBoxLayout()
        self._upd_progress_col.setSpacing(6)
        self._upd_progress_lbl = QLabel("")
        self._upd_progress_lbl.setObjectName("setting_desc")
        self._upd_progress_lbl.setVisible(False)
        self._upd_progress_bar = QProgressBar()
        self._upd_progress_bar.setRange(0, 100)
        self._upd_progress_bar.setValue(0)
        self._upd_progress_bar.setFixedHeight(8)
        self._upd_progress_bar.setTextVisible(False)
        self._upd_progress_bar.setVisible(False)
        self._upd_progress_col.addWidget(self._upd_progress_lbl)
        self._upd_progress_col.addWidget(self._upd_progress_bar)
        upd_card_l.addLayout(self._upd_progress_col)

        # What's New release notes container (shown only when an update is available)
        self._upd_notes_title = QLabel("What's New")
        self._upd_notes_title.setStyleSheet("font-size: 12px; font-weight: 700; color: #0A84FF; margin-top: 6px;")
        self._upd_notes_title.setVisible(False)
        upd_card_l.addWidget(self._upd_notes_title)

        self._upd_notes_box = QTextEdit()
        self._upd_notes_box.setReadOnly(True)
        self._upd_notes_box.setMaximumHeight(140)
        self._upd_notes_box.setStyleSheet(
            "QTextEdit { background: rgba(10, 132, 255, 0.06); border: 1px solid rgba(10, 132, 255, 0.22); "
            "border-radius: 10px; padding: 10px 12px; font-size: 12px; }"
        )
        self._upd_notes_box.setVisible(False)
        upd_card_l.addWidget(self._upd_notes_box)

        # Buttons Row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self._check_updates_btn = QPushButton("Check for Updates")
        self._check_updates_btn.setObjectName("secondary_action_btn")
        self._check_updates_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._check_updates_btn.clicked.connect(self._on_check_updates_clicked)
        btn_row.addWidget(self._check_updates_btn)

        self._update_now_btn = QPushButton("Update Now")
        self._update_now_btn.setObjectName("save_btn")
        self._update_now_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._update_now_btn.setVisible(False)
        self._update_now_btn.clicked.connect(self._on_update_now_clicked)
        btn_row.addWidget(self._update_now_btn)

        self._update_later_btn = QPushButton("Later")
        self._update_later_btn.setObjectName("secondary_action_btn")
        self._update_later_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._update_later_btn.setVisible(False)
        self._update_later_btn.clicked.connect(self._on_update_later_clicked)
        btn_row.addWidget(self._update_later_btn)

        btn_row.addStretch()
        upd_card_l.addLayout(btn_row)

        upd_layout.addWidget(upd_card)

        upd_layout.addSpacing(6)
        upd_layout.addWidget(self._create_section_title("Privacy"))
        
        privacy_card = QFrame()
        privacy_card.setObjectName("settings_card")
        priv_l = QVBoxLayout(privacy_card)
        priv_l.setContentsMargins(20, 18, 20, 18)
        priv_l.setSpacing(10)
        
        priv_title = QLabel("Local-first storage, zero telemetry")
        priv_title.setObjectName("privacy_guarantee_title")
        priv_desc = QLabel(
            "Your data never leaves this PC.\n\n"
            "Every session, metric, and focus record lives in a local SQLite database on your device. "
            "There is no account, no cloud sync, no behavioral profiling, and no third-party SDKs.\n\n"
            "The only outbound requests Digital Wellbeing can ever make are ones you control: "
            "checking for updates, and — only if you explicitly turn it on in Settings — an anonymous "
            "usage ping with no personal data. SafeBrowse blocklists are downloaded from public "
            "open-source lists and carry no information about you."
        )
        priv_desc.setWordWrap(True)
        priv_desc.setObjectName("setting_desc")
        priv_l.addWidget(priv_title)
        priv_l.addWidget(priv_desc)
        upd_layout.addWidget(privacy_card)

        # Opt-in anonymous stats (off by default; honors the privacy promise)
        self._share_stats_check, r_stats = self._create_toggle_row(
            "Share Anonymous Usage Statistics",
            "If you turn this on, Digital Wellbeing sends a single anonymous ping (a random id and the app version) once per launch. It is never used for profiling and stays off unless you opt in."
        )
        self._share_stats_check.setChecked(self._sm.get_bool("share_anonymous_stats", False))
        self._share_stats_check.toggled.connect(
            lambda v: self._sm.set_bool("share_anonymous_stats", v))
        upd_layout.addWidget(r_stats)

        upd_layout.addSpacing(6)
        upd_layout.addWidget(self._create_section_title("Update checks"))
        
        self._auto_update_check, r_upd1 = self._create_toggle_row("Automatic Update Checks", "Check for new versions once per day")
        upd_layout.addWidget(r_upd1)
        
        self._notify_update_check, r_upd2 = self._create_toggle_row("Update Notifications", "Display notification when a new version is available")
        upd_layout.addWidget(r_upd2)
        
        upd_layout.addStretch()
        categories.append(("About / Updates", "Version info, updates, and privacy architecture"))
        self._stack.addWidget(self._wrap_scroll(upd_page))

        # Populate sidebar
        for title, desc in categories:
            item = QListWidgetItem(title)
            item.setToolTip(desc)
            self._sidebar.addItem(item)
            
        self._sidebar.setCurrentRow(0)

    def _build_parental_page(self) -> QWidget:
        from protection.content_guard import ContentGuard, PRESET_LABELS
        guard = ContentGuard.instance()
        self._content_guard = guard
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 12, 12)
        layout.setSpacing(14)

        layout.addWidget(self._create_section_title("Parental controls"))

        # Master enable toggle
        self._pc_enabled, row = self._create_toggle_row(
            "Enable content rules", "Apply these rules to supported browser activity."
        )
        self._pc_enabled.setChecked(guard.enabled)
        layout.addWidget(row)

        # ── Platform-specific short-form blocks ──────────────────────────────
        layout.addWidget(self._create_section_title("Platform short-form blocks"))

        self._pc_shorts, row = self._create_toggle_row(
            "Block YouTube Shorts",
            "Prevent YouTube Shorts feed from loading in any browser"
        )
        self._pc_shorts.setChecked(self._sm.get_bool("pc_block_yt_shorts", False))
        layout.addWidget(row)

        self._pc_reels, row = self._create_toggle_row(
            "Block Instagram Reels",
            "Restrict Instagram Reels and explore feed"
        )
        self._pc_reels.setChecked(self._sm.get_bool("pc_block_ig_reels", False))
        layout.addWidget(row)

        self._pc_tiktok, row = self._create_toggle_row(
            "Block TikTok",
            "Block TikTok entirely across all browsers"
        )
        self._pc_tiktok.setChecked(self._sm.get_bool("pc_block_tiktok", False))
        layout.addWidget(row)

        # Master "block all at once" short-form toggle
        self._pc_shortform, row = self._create_toggle_row(
            "Block all short-form feeds",
            "Block YouTube Shorts, Instagram Reels, TikTok, Facebook Reels, and Spotlight — all at once."
        )
        self._pc_shortform.setChecked(guard.shortform_enabled)
        layout.addWidget(row)

        # ── Content category presets ─────────────────────────────────────────
        layout.addWidget(self._create_section_title("Content category presets"))

        preset_card = QFrame()
        preset_card.setObjectName("settings_card")
        pl = QVBoxLayout(preset_card)
        pl.setContentsMargins(18, 16, 18, 16)
        pl.setSpacing(10)

        preset_title_lbl = QLabel("Content categories")
        preset_title_lbl.setObjectName("setting_label")
        preset_desc_lbl = QLabel(
            "Enable predefined blocklists to restrict categories of content across all browsers."
        )
        preset_desc_lbl.setObjectName("setting_desc")
        preset_desc_lbl.setWordWrap(True)
        pl.addWidget(preset_title_lbl)
        pl.addWidget(preset_desc_lbl)

        self._pc_preset_checks = {}

        # Built-in presets from PRESET_LABELS (e.g. gaming, adult, social media)
        effective_labels: dict = dict(PRESET_LABELS)

        # Ensure key gaming-related presets exist even if absent in PRESET_LABELS
        gaming_defaults = {
            "gaming_esports": "Gaming & Esports (Free Fire, PUBG, BGMI, CS:GO, Valorant)",
            "adult_content":  "Adult Content",
            "social_addiction": "Social Media Addiction",
        }
        for k, v in gaming_defaults.items():
            effective_labels.setdefault(k, v)

        for key, text in effective_labels.items():
            check = QCheckBox(text)
            check.setObjectName("setting_label")
            check.setChecked(key in guard.presets)
            self._pc_preset_checks[key] = check
            pl.addWidget(check)

        layout.addWidget(preset_card)

        # ── Custom blocked sites ─────────────────────────────────────────────
        layout.addWidget(self._create_section_title("Custom blocked sites"))

        self._pc_custom_card = _ChipListCard(
            title="Custom blocked sites",
            description="Block specific domains or sub-paths across browsers. Tip: separate multiple entries with commas.",
            placeholder="e.g. example.com, youtube.com/shorts",
            add_label="Add site",
            empty_text="No custom sites blocked yet. Add a domain or path above.",
            is_topic=False,
        )
        self._pc_custom_card.add_requested.connect(lambda raw: self._add_guard_entries(raw, source="sites"))
        self._pc_custom_card.remove_requested.connect(lambda val: self._remove_guard_entry(val, source="sites"))
        self._pc_custom_card.clear_requested.connect(lambda: self._clear_guard_entries(kind="sites"))
        layout.addWidget(self._pc_custom_card)

        # ── Blocked topics & keywords ────────────────────────────────────────
        layout.addWidget(self._create_section_title("Blocked topics & keywords"))

        self._pc_topic_card = _ChipListCard(
            title="Blocked topics & keywords",
            description="Hide matching YouTube videos, Shorts, and content. Tip: separate multiple keywords with commas.",
            placeholder="e.g. free fire, s8ul, bgmi",
            add_label="Add keyword",
            empty_text="No topics or keywords blocked yet. Add one above.",
            is_topic=True,
        )
        self._pc_topic_card.add_requested.connect(lambda raw: self._add_guard_entries(raw, source="topics"))
        self._pc_topic_card.remove_requested.connect(lambda val: self._remove_guard_entry(val, source="topics"))
        self._pc_topic_card.clear_requested.connect(lambda: self._clear_guard_entries(kind="topics"))
        layout.addWidget(self._pc_topic_card)

        self._refresh_guard_chip_lists()
        layout.addStretch()
        return page

    @staticmethod
    def _is_topic_rule(value: str) -> bool:
        return "." not in value and "/" not in value

    def _refresh_guard_chip_lists(self) -> None:
        from protection.content_guard import ContentGuard
        if not hasattr(self, "_pc_custom_card") or not hasattr(self, "_pc_topic_card"):
            return
        items = ContentGuard.instance().custom_items
        sites = [v for v in items if not self._is_topic_rule(v)]
        topics = [v for v in items if self._is_topic_rule(v)]
        self._pc_custom_card.set_items(sites)
        self._pc_topic_card.set_items(topics)

    def _add_guard_entries(self, raw: str, source: str) -> None:
        from protection.content_guard import ContentGuard

        guard = ContentGuard.instance()
        card = self._pc_custom_card if source == "sites" else self._pc_topic_card
        parts = [p.strip() for p in raw.split(",") if p.strip()]
        if not parts:
            card.show_status("Enter a valid value first.", kind="warning")
            return

        existing_lower = {item.lower() for item in guard.custom_items}
        added_same: list[str] = []
        added_other: list[str] = []
        duplicates: list[str] = []
        invalid: list[str] = []

        for part in parts:
            normalized = guard.normalize_custom_entry(part)
            if not normalized:
                invalid.append(part)
                continue
            if normalized.lower() in existing_lower:
                duplicates.append(normalized)
                continue
            if guard.add_custom(normalized):
                existing_lower.add(normalized.lower())
                is_topic = self._is_topic_rule(normalized)
                if (source == "topics" and is_topic) or (source == "sites" and not is_topic):
                    added_same.append(normalized)
                else:
                    added_other.append(normalized)

        card.clear_input()
        self._refresh_guard_chip_lists()

        notes: list[str] = []
        if added_same:
            notes.append(f"Added {len(added_same)}: {', '.join(added_same)}")
        if added_other:
            dest = "Blocked topics & keywords" if source == "sites" else "Custom blocked sites"
            notes.append(f"Moved {len(added_other)} to {dest}")
        if duplicates:
            notes.append(f"Already blocked: {', '.join(duplicates)}")
        if invalid:
            notes.append(f"Invalid: {', '.join(invalid)}")

        if notes:
            kind = "success" if (added_same or added_other) else "warning"
            card.show_status(" • ".join(notes), kind=kind)
        else:
            card.show_status("No valid entries found.", kind="warning")

    def _remove_guard_entry(self, value: str, source: str) -> None:
        from protection.content_guard import ContentGuard
        ContentGuard.instance().remove_custom(value)
        self._refresh_guard_chip_lists()
        card = self._pc_custom_card if source == "sites" else self._pc_topic_card
        card.show_status(f"Removed {value}", kind="info")

    def _clear_guard_entries(self, kind: str) -> None:
        from protection.content_guard import ContentGuard
        card = self._pc_custom_card if kind == "sites" else self._pc_topic_card
        targets = card.item_texts()
        if not targets:
            return
        label = "custom blocked sites" if kind == "sites" else "blocked topics & keywords"
        reply = QMessageBox.question(
            self,
            f"Clear {label}",
            f"Remove all {len(targets)} {label}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        guard = ContentGuard.instance()
        for value in targets:
            guard.remove_custom(value)
        self._refresh_guard_chip_lists()
        card.show_status(f"Cleared {len(targets)} {label}.", kind="info")

    def _build_productivity_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 12, 12)
        layout.setSpacing(14)

        layout.addWidget(self._create_section_title("Productivity"))

        # ── Description card ─────────────────────────────────────────────────
        desc_card = QFrame()
        desc_card.setObjectName("settings_card")
        desc_l = QVBoxLayout(desc_card)
        desc_l.setContentsMargins(20, 18, 20, 18)
        desc_l.setSpacing(6)
        desc_card_title = QLabel("Stay focused, work smarter")
        desc_card_title.setObjectName("setting_label")
        desc_card_body = QLabel(
            "The Productivity section lets you set daily screen time goals, automatically enter Focus "
            "Mode on launch, and receive gentle reminders to take breaks and return to your current "
            "focus session. All preferences are stored locally and never shared."
        )
        desc_card_body.setObjectName("setting_desc")
        desc_card_body.setWordWrap(True)
        desc_l.addWidget(desc_card_title)
        desc_l.addWidget(desc_card_body)
        layout.addWidget(desc_card)

        # ── Screen time goal ─────────────────────────────────────────────────
        layout.addWidget(self._create_section_title("Daily goals"))

        goal_row, self._prod_screen_goal_spin = self._create_spin_row(
            "Screen Time Goal",
            "Set a daily screen time goal to work towards (in hours)",
            1, 12, " h"
        )
        self._prod_screen_goal_spin.setValue(self._sm.get_int("prod_screen_goal_hours", 6))
        layout.addWidget(goal_row)

        # ── Session defaults ─────────────────────────────────────────────────
        layout.addWidget(self._create_section_title("Session defaults"))

        self._prod_startup_focus, row = self._create_toggle_row(
            "Focus Mode on Startup",
            "Automatically start a focus session when Digital Wellbeing launches"
        )
        self._prod_startup_focus.setChecked(self._sm.get_bool("prod_startup_focus", False))
        layout.addWidget(row)

        self._prod_nudge, row = self._create_toggle_row(
            "Attention reminders",
            "Offer a quick return to your current focus session after prolonged distractions."
        )
        self._prod_nudge.setChecked(self._sm.get_bool("attention_nudge_enabled", True))
        layout.addWidget(row)

        self._prod_break, row = self._create_toggle_row(
            "Focus break reminders",
            "Show a gentle reminder between longer focus sessions."
        )
        self._prod_break.setChecked(self._sm.get_bool("focus_break_reminders", False))
        layout.addWidget(row)

        self._prod_notch, row = self._create_toggle_row(
            "Dynamic Island (Desktop Notch)",
            "Ambient floating overlay at the top of your screen with music, lyrics, focus timer, tasks, and alerts."
        )
        self._prod_notch.setChecked(self._sm.get_bool("ambient_notch_enabled", True))
        self._prod_notch.toggled.connect(self._on_notch_toggled)
        layout.addWidget(row)

        # ── Dynamic Notch Customization ──────────────────────────────────────
        self._notch_glass_cb, row = self._create_toggle_row(
            "Notch Glass Appearance",
            "Use translucent Glass styling instead of pure OLED Black."
        )
        self._notch_glass_cb.setChecked(self._sm.get_bool("notch_glass_mode", True))
        self._notch_glass_cb.toggled.connect(lambda v: self._apply_notch_pref("notch_glass_mode", v, "bool"))
        layout.addWidget(row)

        self._notch_pill_cb, row = self._create_toggle_row(
            "Floating Pill Mode",
            "Float the notch slightly below the top screen edge as a rounded pill."
        )
        self._notch_pill_cb.setChecked(self._sm.get_bool("notch_pill_style", False))
        self._notch_pill_cb.toggled.connect(lambda v: self._apply_notch_pref("notch_pill_style", v, "bool"))
        layout.addWidget(row)

        self._notch_mascot_cb, row = self._create_toggle_row(
            "Show Companion Mascot",
            "Display the animated procedural companion inside the resting notch bar."
        )
        self._notch_mascot_cb.setChecked(self._sm.get_bool("notch_show_mascot", True))
        self._notch_mascot_cb.toggled.connect(lambda v: self._apply_notch_pref("notch_show_mascot", v, "bool"))
        layout.addWidget(row)

        self._notch_24h_cb, row = self._create_toggle_row(
            "Use 24-Hour Clock",
            "Show time as 21:05 instead of 9:05 PM inside the Dynamic Notch."
        )
        self._notch_24h_cb.setChecked(self._sm.get_bool("notch_clock_24h", True))
        self._notch_24h_cb.toggled.connect(lambda v: self._apply_notch_pref("notch_clock_24h", v, "bool"))
        layout.addWidget(row)

        from ui.widgets.notch.mascot import COLORS as _MASCOT_COLORS, SHAPE_IDS as _MASCOT_SHAPES
        m_row = QFrame()
        m_row.setStyleSheet("QFrame { background: transparent; border: none; }")
        m_lay = QHBoxLayout(m_row)
        m_lay.setContentsMargins(0, 6, 0, 6)
        m_lay.setSpacing(12)

        s_lbl = QLabel("Mascot Shape")
        s_lbl.setStyleSheet("font-size: 13px; font-weight: 500;")
        self._notch_shape_combo = QComboBox()
        for sid in _MASCOT_SHAPES:
            self._notch_shape_combo.addItem(sid.title(), sid)
        cur_shape = self._sm.get_str("notch_mascot_shape", "cloud")
        s_idx = self._notch_shape_combo.findData(cur_shape)
        if s_idx >= 0:
            self._notch_shape_combo.setCurrentIndex(s_idx)
        self._notch_shape_combo.currentIndexChanged.connect(
            lambda _i: self._apply_notch_pref("notch_mascot_shape", self._notch_shape_combo.currentData(), "str")
        )

        c_lbl = QLabel("Mascot Color")
        c_lbl.setStyleSheet("font-size: 13px; font-weight: 500;")
        self._notch_color_combo = QComboBox()
        for cid in _MASCOT_COLORS.keys():
            self._notch_color_combo.addItem(cid.title(), cid)
        cur_color = self._sm.get_str("notch_mascot_color", "cloud")
        c_idx = self._notch_color_combo.findData(cur_color)
        if c_idx >= 0:
            self._notch_color_combo.setCurrentIndex(c_idx)
        self._notch_color_combo.currentIndexChanged.connect(
            lambda _i: self._apply_notch_pref("notch_mascot_color", self._notch_color_combo.currentData(), "str")
        )

        m_lay.addWidget(s_lbl)
        m_lay.addWidget(self._notch_shape_combo)
        m_lay.addSpacing(16)
        m_lay.addWidget(c_lbl)
        m_lay.addWidget(self._notch_color_combo)
        m_lay.addStretch()
        layout.addWidget(m_row)

        # 3-Level World Weather Location Picker: 1. Country -> 2. State -> 3. City
        w_row = QFrame()
        w_row.setStyleSheet("QFrame { background: transparent; border: none; }")
        w_lay = QVBoxLayout(w_row)
        w_lay.setContentsMargins(0, 8, 0, 6)
        w_lay.setSpacing(8)

        w_hdr = QLabel("Notch Weather Location (Country → State → City)")
        w_hdr.setStyleSheet("font-size: 13px; font-weight: 500;")
        w_lay.addWidget(w_hdr)

        w_combos = QHBoxLayout()
        w_combos.setSpacing(10)

        self._w_country_combo = QComboBox()
        self._w_country_combo.setMinimumWidth(150)
        self._w_country_combo.addItem("1. Country…", "")

        self._w_state_combo = QComboBox()
        self._w_state_combo.setMinimumWidth(150)
        self._w_state_combo.addItem("2. State…", "")

        self._w_city_combo = QComboBox()
        self._w_city_combo.setMinimumWidth(160)
        self._w_city_combo.addItem("3. City…", "")

        self._w_country_combo.currentIndexChanged.connect(self._on_w_country_changed)
        self._w_state_combo.currentIndexChanged.connect(self._on_w_state_changed)
        self._w_city_combo.currentIndexChanged.connect(self._on_w_city_changed)

        w_combos.addWidget(self._w_country_combo, 1)
        w_combos.addWidget(self._w_state_combo, 1)
        w_combos.addWidget(self._w_city_combo, 1)
        w_lay.addLayout(w_combos)
        w_source = QLabel(
            'Place lists: <a href="https://github.com/MartinsOnuoha/countriesNowAPI">CountriesNow</a> '
            '· Coordinates: <a href="https://open-meteo.com/en/docs/geocoding-api">GeoNames via Open-Meteo</a> '
            '· Forecast: <a href="https://open-meteo.com/">Open-Meteo</a>'
        )
        w_source.setOpenExternalLinks(True)
        w_source.setStyleSheet("font-size: 11px; color: #8A8A8A;")
        w_lay.addWidget(w_source)
        layout.addWidget(w_row)

        QTimer.singleShot(250, self._load_weather_countries)

        # ── Coming soon ──────────────────────────────────────────────────────
        layout.addWidget(self._create_section_title("Scheduling"))

        coming_card = QFrame()
        coming_card.setObjectName("settings_card")
        coming_l = QVBoxLayout(coming_card)
        coming_l.setContentsMargins(20, 16, 20, 16)
        coming_l.setSpacing(4)
        coming_lbl = QLabel("Work Hours")
        coming_lbl.setObjectName("setting_label")
        coming_desc = QLabel(
            "Coming soon — Define your working hours so Digital Wellbeing can tailor focus "
            "sessions and break reminders to your schedule."
        )
        coming_desc.setObjectName("setting_desc")
        coming_desc.setWordWrap(True)
        coming_l.addWidget(coming_lbl)
        coming_l.addWidget(coming_desc)
        layout.addWidget(coming_card)

        layout.addStretch()
        return page

    def _build_extension_page(self) -> QWidget:
        from protection.extension_bridge import ExtensionBridge

        bridge = ExtensionBridge.instance()
        if not bridge.is_running:
            bridge.start()

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 12, 12)
        layout.setSpacing(14)

        layout.addWidget(self._create_section_title("Browser Extension Companion"))

        # ── 1. Overview card ─────────────────────────────────────────────────
        desc_card = QFrame()
        desc_card.setObjectName("settings_card")
        desc_l = QVBoxLayout(desc_card)
        desc_l.setContentsMargins(20, 18, 20, 18)
        desc_l.setSpacing(6)
        desc_title = QLabel("Private, in-browser Focus enforcement")
        desc_title.setObjectName("setting_label")
        desc_body = QLabel(
            "The Digital Wellbeing Companion extension for Chrome, Edge, Brave, and Firefox "
            "enforces granular sub-path rules (e.g., blocking youtube.com/shorts while allowing lecture videos), "
            "shields addictive algorithmic recommendation feeds, and tracks active tabs with zero CPU lag. "
            "All communication is strictly confined to loopback (127.0.0.1) with zero telemetry."
        )
        desc_body.setObjectName("setting_desc")
        desc_body.setWordWrap(True)
        desc_l.addWidget(desc_title)
        desc_l.addWidget(desc_body)
        layout.addWidget(desc_card)

        # ── 2. Pairing & Connection Card ─────────────────────────────────────
        layout.addWidget(self._create_section_title("Connection & Pairing"))

        pair_card = QFrame()
        pair_card.setObjectName("settings_card")
        pair_l = QVBoxLayout(pair_card)
        pair_l.setContentsMargins(20, 18, 20, 18)
        pair_l.setSpacing(14)

        # Status row
        status_row = QHBoxLayout()
        status_row.setSpacing(8)

        self._ext_status_dot = QLabel("●")
        self._ext_status_dot.setObjectName("ext_status_dot")
        self._ext_status_text = QLabel(f"Listening on 127.0.0.1 (Port {bridge.port})")
        self._ext_status_text.setObjectName("setting_label")
        status_row.addWidget(self._ext_status_dot)
        status_row.addWidget(self._ext_status_text, 1)

        self._ext_badge = QLabel("Ready to pair")
        self._ext_badge.setObjectName("ext_badge")
        status_row.addWidget(self._ext_badge)
        pair_l.addLayout(status_row)

        desc_pair = QLabel(
            "Click below to generate a unique 6-digit code. In your browser extension options or popup, "
            "enter this code or simply click '1-Click Auto Connect'."
        )
        desc_pair.setObjectName("setting_desc")
        desc_pair.setWordWrap(True)
        pair_l.addWidget(desc_pair)

        # Huge Code Display Box
        code_box = QFrame()
        code_box.setObjectName("ext_code_box")
        code_box_l = QVBoxLayout(code_box)
        code_box_l.setContentsMargins(18, 18, 18, 18)
        code_box_l.setSpacing(6)
        code_box_l.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._ext_code_label = QLabel("— — —   — — —")
        self._ext_code_label.setObjectName("ext_code_display")
        self._ext_code_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        code_box_l.addWidget(self._ext_code_label)

        self._ext_expiry_label = QLabel("Click 'Generate Code' to start pairing")
        self._ext_expiry_label.setObjectName("ext_timer_label")
        self._ext_expiry_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        code_box_l.addWidget(self._ext_expiry_label)

        pair_l.addWidget(code_box)

        # Actions Row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self._btn_gen_code = QPushButton("Generate 6-Digit Pairing Code")
        self._btn_gen_code.setObjectName("accent_btn")
        self._btn_gen_code.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_gen_code.clicked.connect(self._on_generate_ext_code)
        btn_row.addWidget(self._btn_gen_code)

        self._btn_copy_code = QPushButton("Copy Code")
        self._btn_copy_code.setObjectName("secondary_action_btn")
        self._btn_copy_code.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_copy_code.clicked.connect(self._on_copy_ext_code)
        btn_row.addWidget(self._btn_copy_code)

        self._btn_copy_details = QPushButton("Copy Port & Token")
        self._btn_copy_details.setObjectName("secondary_action_btn")
        self._btn_copy_details.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_copy_details.clicked.connect(self._on_copy_ext_details)
        btn_row.addWidget(self._btn_copy_details)

        btn_row.addStretch()
        pair_l.addLayout(btn_row)

        layout.addWidget(pair_card)

        # ── 3. Quick Setup Guide & Tools ─────────────────────────────────────
        layout.addWidget(self._create_section_title("Installation & Web Rules"))

        setup_card = QFrame()
        setup_card.setObjectName("settings_card")
        setup_l = QVBoxLayout(setup_card)
        setup_l.setContentsMargins(20, 18, 20, 18)
        setup_l.setSpacing(12)

        guide_text = QLabel(
            "1. Open <b>chrome://extensions</b> (or <b>edge://extensions</b> / <b>brave://extensions</b>) and toggle on <b>Developer mode</b>.<br>"
            "2. Click <b>Load unpacked</b> and select the extension folder.<br>"
            "3. Open the extension Options page or click its toolbar icon, and enter your 6-digit code or click <b>1-Click Auto Connect</b>."
        )
        guide_text.setObjectName("setting_desc")
        guide_text.setTextFormat(Qt.TextFormat.RichText)
        guide_text.setWordWrap(True)
        setup_l.addWidget(guide_text)

        tools_row = QHBoxLayout()
        tools_row.setSpacing(10)

        btn_open_folder = QPushButton("Open Extension Folder in Explorer")
        btn_open_folder.setObjectName("secondary_action_btn")
        btn_open_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_open_folder.clicked.connect(self._on_open_ext_folder)
        tools_row.addWidget(btn_open_folder)

        btn_web_rules = QPushButton("Manage Sub-Path Web Rules")
        btn_web_rules.setObjectName("secondary_action_btn")
        btn_web_rules.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_web_rules.clicked.connect(self._on_open_web_rules_dialog)
        tools_row.addWidget(btn_web_rules)

        tools_row.addStretch()
        setup_l.addLayout(tools_row)

        layout.addWidget(setup_card)

        layout.addStretch()
        return page

    def _on_generate_ext_code(self) -> None:
        import time
        from PySide6.QtWidgets import QApplication
        from protection.extension_bridge import ExtensionBridge

        bridge = ExtensionBridge.instance()
        if not bridge.is_running:
            bridge.start()

        code = bridge.enable_pairing(duration_s=300.0)
        self._ext_active_code = code
        self._ext_code_expires_at = time.time() + 300.0

        formatted = f"{code[:3]}  {code[3:]}" if len(code) == 6 else code
        self._ext_code_label.setText(formatted)
        self._ext_expiry_label.setText("Code active for 5:00 • 1-Click auto-connect enabled • Copied to clipboard!")
        QApplication.clipboard().setText(code)

        if not self._ext_pairing_timer.isActive():
            self._ext_pairing_timer.start()

    def _update_ext_pairing_countdown(self) -> None:
        import time
        remaining = int(self._ext_code_expires_at - time.time())
        if remaining > 0:
            mins = remaining // 60
            secs = remaining % 60
            self._ext_expiry_label.setText(
                f"Code active for {mins}:{secs:02d} • 1-Click auto-connect enabled"
            )
        else:
            self._ext_pairing_timer.stop()
            self._ext_code_label.setText("— — —   — — —")
            self._ext_expiry_label.setText("Pairing code expired. Click 'Generate Code' to create a new one.")
            self._ext_active_code = ""

    def _on_copy_ext_code(self) -> None:
        from PySide6.QtWidgets import QApplication
        if self._ext_active_code:
            QApplication.clipboard().setText(self._ext_active_code)
            self._ext_expiry_label.setText("Code copied to clipboard!")
        else:
            self._on_generate_ext_code()

    def _on_copy_ext_details(self) -> None:
        from PySide6.QtWidgets import QApplication
        from protection.extension_bridge import ExtensionBridge

        bridge = ExtensionBridge.instance()
        info = bridge.connection_info()
        text = f"port={info.get('port', 47823)}\ntoken={info.get('token', '')}"
        if self._ext_active_code:
            text += f"\ncode={self._ext_active_code}"
        QApplication.clipboard().setText(text)
        self._ext_expiry_label.setText("Port and token copied to clipboard!")

    def _on_open_ext_folder(self) -> None:
        import os
        from pathlib import Path
        ext_path = Path(__file__).resolve().parent.parent.parent / "assets" / "browser_extension"
        if ext_path.exists():
            os.startfile(str(ext_path))

    def _on_open_web_rules_dialog(self) -> None:
        from ui.widgets.url_rules_dialog import UrlRulesDialog
        from protection.focus_manager import FocusManager
        dialog = UrlRulesDialog(FocusManager.instance(), parent=self.window())
        dialog.exec()

    def _wrap_scroll(self, widget: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(widget)
        scroll.setStyleSheet("QScrollArea { background: transparent; } QWidget { background: transparent; }")
        return scroll

    def _create_section_title(self, title: str) -> QLabel:
        lbl = QLabel(title)
        lbl.setObjectName("section_header")
        return lbl

    def _create_toggle_row(self, title: str, description: str):
        row = QFrame()
        row.setObjectName("settings_card")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(20, 18, 20, 18)
        col = QVBoxLayout()
        col.setSpacing(3)
        lbl = QLabel(title)
        lbl.setObjectName("setting_label")
        desc = QLabel(description)
        desc.setObjectName("setting_desc")
        desc.setWordWrap(True)
        col.addWidget(lbl)
        col.addWidget(desc)
        layout.addLayout(col, 1)
        from ui.widgets.fluent import ToggleSwitch
        check = ToggleSwitch()
        layout.addWidget(check)
        return check, row

    def _create_combo_row(self, title: str, description: str, items: list):
        row = QFrame()
        row.setObjectName("settings_card")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(20, 18, 20, 18)
        col = QVBoxLayout()
        col.setSpacing(3)
        lbl = QLabel(title)
        lbl.setObjectName("setting_label")
        desc = QLabel(description)
        desc.setObjectName("setting_desc")
        desc.setWordWrap(True)
        col.addWidget(lbl)
        col.addWidget(desc)
        layout.addLayout(col, 1)
        combo = QComboBox()
        for text, data in items:
            combo.addItem(text, data)
        combo.setMinimumWidth(180)
        combo.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        layout.addWidget(combo)
        return row, combo

    def _create_spin_row(self, title: str, description: str, min_val: int, max_val: int, suffix: str, step: int = 1):
        row = QFrame()
        row.setObjectName("settings_card")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(20, 18, 20, 18)
        col = QVBoxLayout()
        col.setSpacing(3)
        lbl = QLabel(title)
        lbl.setObjectName("setting_label")
        desc = QLabel(description)
        desc.setObjectName("setting_desc")
        desc.setWordWrap(True)
        col.addWidget(lbl)
        col.addWidget(desc)
        layout.addLayout(col, 1)
        spin = QSpinBox()
        spin.setRange(min_val, max_val)
        spin.setSingleStep(step)
        spin.setSuffix(suffix)
        spin.setMinimumWidth(120)
        spin.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        layout.addWidget(spin)
        return row, spin

    def _create_text_input_row(self, title: str, description: str, placeholder: str = ""):
        row = QFrame()
        row.setObjectName("settings_card")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(20, 18, 20, 18)
        col = QVBoxLayout()
        col.setSpacing(3)
        lbl = QLabel(title)
        lbl.setObjectName("setting_label")
        desc = QLabel(description)
        desc.setObjectName("setting_desc")
        desc.setWordWrap(True)
        col.addWidget(lbl)
        col.addWidget(desc)
        layout.addLayout(col, 1)
        edit = QLineEdit()
        edit.setObjectName("settings_line_edit")
        edit.setPlaceholderText(placeholder)
        edit.setMinimumWidth(200)
        edit.setMaxLength(50)
        edit.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        layout.addWidget(edit)
        return edit, row

    def _on_sidebar_changed(self, index: int):
        if index < 0:
            return
        self._stack.setCurrentIndex(index)

    def _on_theme_selected(self, theme_val: str) -> None:
        self._selected_theme = theme_val
        self._update_theme_btn_styles()
        self._sm.theme = theme_val
        self.theme_changed_req.emit(theme_val)

    def _on_density_changed(self, index: int) -> None:
        value = self._density_combo.itemData(index) or "comfortable"
        self._sm.ui_density = value
        self.settings_changed.emit()

    def _on_sound_feedback_changed(self, checked: bool) -> None:
        self._sm.set("sound_feedback", "true" if checked else "false")
        if checked:
            try:
                from ui import feedback
                feedback.play(feedback.Sound.SUCCESS)
            except Exception:
                pass
        self.settings_changed.emit()

    def _on_liquid_glass_changed(self, checked: bool) -> None:
        self._sm.liquid_glass_enabled = checked
        self.settings_changed.emit()

    def _update_theme_btn_styles(self) -> None:
        tm = ThemeManager.instance()
        is_dark = tm.is_dark
        active_theme = self._selected_theme or self._sm.theme
        
        for val, btn in self._theme_btns.items():
            if val == active_theme:
                btn.setStyleSheet(f"""
                    QPushButton#theme_choice_btn {{
                        background: {tm.color('accent_emerald_bg')};
                        border: 2px solid {tm.color('accent')};
                        border-radius: 10px;
                        color: {tm.color('accent')};
                        font-size: 13px;
                        font-weight: 700;
                        padding: 10px 14px;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton#theme_choice_btn {{
                        background: {tm.color('surface_secondary')};
                        border: 1px solid {tm.color('border')};
                        border-radius: 10px;
                        color: {tm.color('text_sub')};
                        font-size: 13px;
                        font-weight: 600;
                        padding: 10px 14px;
                    }}
                    QPushButton#theme_choice_btn:hover {{
                        background: {tm.color('surface_hover')};
                        border-color: {tm.color('border_hover')};
                        color: {tm.color('text_main')};
                    }}
                """)

    def _apply_theme(self, is_dark: bool) -> None:
        tm = ThemeManager.instance()
        
        self.setStyleSheet(f"""
            QLabel#settings_eyebrow {{
                color: {tm.color('text_muted')};
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1.4px;
            }}
            QLabel#page_title {{
                font-size: 26px;
                font-weight: 700;
                color: {tm.color('text_main')};
                letter-spacing: -0.5px;
            }}
            QLabel#page_subtitle {{
                font-size: 13px;
                font-weight: 500;
                color: {tm.color('text_sub')};
                line-height: 1.4;
            }}
            QLabel#section_header {{
                font-size: 10px;
                font-weight: 700;
                color: {tm.color('text_muted')};
                letter-spacing: 0.8px;
                margin-top: 8px;
                margin-bottom: 4px;
            }}
            QLabel#setting_label {{
                color: {tm.color('text_main')};
                font-size: 13px;
                font-weight: 600;
            }}
            QLabel#setting_desc {{
                color: {tm.color('text_sub')};
                font-size: 12px;
                line-height: 1.4;
            }}
            QLabel#privacy_guarantee_title {{
                color: {tm.color('accent')};
                font-size: 14px;
                font-weight: 700;
            }}
            
            QFrame#settings_nav_panel {{
                background-color: {tm.color('surface_secondary')};
                border-radius: 14px;
                border: 1px solid {tm.color('border')};
            }}
            QLabel#settings_nav_heading {{
                color: {tm.color('text_muted')};
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1.1px;
                padding: 2px 10px 4px 10px;
            }}
            QFrame#settings_card {{
                background-color: {tm.color('card_bg')};
                border-radius: 14px;
                border: 1px solid {tm.color('border')};
            }}
            
            QListWidget#settings_sidebar {{
                background: transparent;
                border: none;
                padding: 0px;
                outline: none;
            }}
            QListWidget#settings_sidebar::item {{
                background: transparent;
                color: {tm.color('text_sub')};
                padding: 10px 12px;
                border-radius: 10px;
                margin: 1px 0px;
                font-weight: 500;
                font-size: 13px;
                border: 1px solid transparent;
            }}
            QListWidget#settings_sidebar::item:hover {{
                background: {tm.color('surface_hover')};
                color: {tm.color('text_main')};
            }}
            QListWidget#settings_sidebar::item:selected {{
                background: {tm.color('accent_emerald_bg')};
                color: {tm.color('accent')};
                font-weight: 600;
                border: 1px solid {tm.color('accent_tint_border')};
            }}
            
            QComboBox, QSpinBox, QLineEdit#settings_line_edit {{
                background-color: {tm.color('input_bg')};
                border: 1px solid {tm.color('input_border')};
                border-radius: 8px;
                padding: 7px 12px;
                color: {tm.color('text_main')};
                font-size: 13px;
                font-weight: 500;
            }}
            QComboBox:hover, QSpinBox:hover, QLineEdit#settings_line_edit:hover {{
                border: 1px solid {tm.color('accent')};
                background-color: {tm.color('surface_elevated')};
            }}
            QLineEdit#settings_line_edit:focus {{
                border: 1.5px solid {tm.color('accent')};
                background-color: {tm.color('surface_elevated')};
            }}
            QComboBox::drop-down, QSpinBox::up-button, QSpinBox::down-button {{
                border: none;
                background: transparent;
            }}
            QComboBox QAbstractItemView {{
                background-color: {tm.color('surface_elevated')};
                border: 1px solid {tm.color('border_strong')};
                selection-background-color: {tm.color('accent_emerald_bg')};
                selection-color: {tm.color('accent')};
                border-radius: 8px;
                padding: 4px;
                outline: none;
                color: {tm.color('text_main')};
            }}
            QComboBox QAbstractItemView::item {{
                padding: 8px 12px;
                border-radius: 6px;
                color: {tm.color('text_main')};
            }}
            QComboBox QAbstractItemView::item:hover {{
                background-color: {tm.color('surface_hover')};
                color: {tm.color('text_main')};
            }}
            
            QPushButton#save_btn {{
                background: {tm.color('primary_btn_gradient')};
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 600;
                padding: 10px 22px;
                border: 1px solid {tm.color('accent')};
                border-radius: 10px;
            }}
            QPushButton#save_btn:hover {{
                background: {tm.color('primary_btn_hover')};
                border-color: {tm.color('accent_hover')};
            }}
            QFrame#ext_code_box {{
                background-color: rgba(0, 0, 0, 0.25);
                border: 1px solid rgba(16, 185, 129, 0.35);
                border-radius: 12px;
            }}
            QLabel#ext_code_display {{
                font-size: 32px;
                font-weight: 800;
                font-family: Consolas, "Courier New", monospace;
                color: {tm.color('accent')};
                letter-spacing: 5px;
            }}
            QLabel#ext_status_dot {{
                color: #10B981;
                font-size: 14px;
            }}
            QLabel#ext_badge {{
                background-color: rgba(16, 185, 129, 0.15);
                color: #10B981;
                font-size: 11px;
                font-weight: 700;
                padding: 3px 10px;
                border-radius: 6px;
                border: 1px solid rgba(16, 185, 129, 0.3);
            }}
            QLabel#ext_timer_label {{
                font-size: 12px;
                color: {tm.color('text_sub')};
                font-weight: 500;
            }}
            QPushButton#secondary_action_btn {{
                background-color: {tm.color('surface_secondary')};
                color: {tm.color('text_main')};
                border: 1px solid {tm.color('border')};
                border-radius: 8px;
                padding: 7px 16px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton#secondary_action_btn:hover {{
                background-color: {tm.color('surface_hover')};
                border-color: {tm.color('border_hover')};
            }}
            QPushButton#danger_btn {{
                background-color: {tm.color('danger_bg')};
                color: {tm.color('danger_text')};
                border: 1px solid {tm.color('danger_border')};
                border-radius: 8px;
                padding: 7px 16px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton#danger_btn:hover {{
                background-color: rgba(255, 69, 58, 0.25);
            }}
        """)
        self._update_theme_btn_styles()
        if hasattr(self, "_pc_custom_card"):
            self._pc_custom_card.apply_theme(tm)
        if hasattr(self, "_pc_topic_card"):
            self._pc_topic_card.apply_theme(tm)

    def _on_sg_mode_changed(self) -> None:
        is_smart = self._sg_mode_combo.currentData() == "smart"
        self._sg_media_timeout_combo.setEnabled(is_smart)

    def _load_values(self) -> None:
        self._selected_theme = self._sm.theme
        self._update_theme_btn_styles()
            
        self._idle_spin.setValue(self._sm.get_int("idle_threshold_s", 300) // 60)
        self._autostart_check.setChecked(is_autostart_enabled())
        self._minimize_tray_check.setChecked(self._sm.get_bool("minimize_to_tray", False))
        self._display_name_edit.setText(self._sm.display_name)
        self._debug_tracking_check.setChecked(self._sm.debug_tracking)
        self._notif_check.setChecked(self._sm.get_bool("notifications_enabled", True))
        self._limit_spin.setValue(self._sm.get_int("daily_limit_minutes", 480))

        self._sg_enable_check.setChecked(self._sm.sleepguard_enabled)
        curr_action = self._sm.sleepguard_action
        idx_act = self._sg_action_combo.findData(curr_action)
        if idx_act >= 0:
            self._sg_action_combo.setCurrentIndex(idx_act)
        
        curr_mode = self._sm.shutdown_mode
        idx = self._sg_mode_combo.findData(curr_mode)
        if idx >= 0:
            self._sg_mode_combo.setCurrentIndex(idx)
            
        self._sg_timeout_spin.setValue(self._sm.idle_timeout_minutes)
        self._sg_countdown_spin.setValue(self._sm.countdown_seconds)
        
        test_timeout = self._sm.testing_idle_timeout_s
        idx_test = self._sg_test_timeout_combo.findData(test_timeout)
        if idx_test >= 0:
            self._sg_test_timeout_combo.setCurrentIndex(idx_test)
        
        media_timeout = self._sm.media_idle_timeout_minutes
        idx2 = self._sg_media_timeout_combo.findData(media_timeout)
        if idx2 >= 0:
            self._sg_media_timeout_combo.setCurrentIndex(idx2)
            
        retention = self._sm.get_int("history_retention_days", 30)
        idx3 = self._retention_combo.findData(retention)
        if idx3 >= 0:
            self._retention_combo.setCurrentIndex(idx3)

        self._auto_update_check.setChecked(self._sm.auto_update_enabled)
        self._notify_update_check.setChecked(self._sm.notify_updates)

        # Parental Controls & Productivity loading
        if hasattr(self, "_pc_enabled"):
            self._pc_enabled.setChecked(self._sm.get_bool("parental_controls_enabled", False))
        if hasattr(self, "_pc_shorts"):
            self._pc_shorts.setChecked(self._sm.get_bool("pc_block_yt_shorts", False))
        if hasattr(self, "_pc_reels"):
            self._pc_reels.setChecked(self._sm.get_bool("pc_block_ig_reels", False))
        if hasattr(self, "_pc_tiktok"):
            self._pc_tiktok.setChecked(self._sm.get_bool("pc_block_tiktok", False))
        if hasattr(self, "_pc_shortform"):
            self._pc_shortform.setChecked(self._sm.get_bool("shortform_blocking_enabled", True))
        self._refresh_guard_chip_lists()
        if hasattr(self, "_prod_nudge"):
            self._prod_nudge.setChecked(self._sm.get_bool("attention_nudge_enabled", True))
        if hasattr(self, "_prod_break"):
            self._prod_break.setChecked(self._sm.get_bool("focus_break_reminders", False))
        if hasattr(self, "_prod_notch"):
            self._prod_notch.setChecked(self._sm.get_bool("ambient_notch_enabled", True))
        if hasattr(self, "_prod_startup_focus"):
            self._prod_startup_focus.setChecked(self._sm.get_bool("prod_startup_focus", False))
        if hasattr(self, "_prod_screen_goal_spin"):
            self._prod_screen_goal_spin.setValue(self._sm.get_int("prod_screen_goal_hours", 6))

        self._on_sg_mode_changed()

    def _on_notch_toggled(self, enabled: bool) -> None:
        self._sm.set_bool("ambient_notch_enabled", enabled)
        main_win = self.window()
        if main_win and hasattr(main_win, "set_ambient_notch_enabled"):
            main_win.set_ambient_notch_enabled(enabled)

    def _apply_notch_pref(self, key: str, value, kind: str = "bool") -> None:
        if kind == "bool":
            self._sm.set_bool(key, bool(value))
        else:
            self._sm.set_str(key, str(value or "cloud"))
        main_win = self.window()
        notch = getattr(main_win, "_ambient_notch", None) if main_win else None
        if notch is not None and hasattr(notch, "apply_notch_settings"):
            notch.apply_notch_settings()

    def _load_weather_countries(self) -> None:
        from ui.dynamic_island.weather_monitor import fetch_world_countries
        self._run_weather_lookup(fetch_world_countries, self._populate_w_countries)

    def _run_weather_lookup(self, callback, on_result) -> None:
        worker = _WeatherLookupWorker(callback, self)
        self._weather_lookup_workers.append(worker)
        worker.result_ready.connect(on_result)
        worker.finished.connect(lambda w=worker: self._weather_lookup_workers.remove(w) if w in self._weather_lookup_workers else None)
        worker.start()

    def _populate_w_countries(self, countries: list[str]) -> None:
        if not hasattr(self, "_w_country_combo"):
            return
        self._w_country_combo.blockSignals(True)
        self._w_country_combo.clear()
        self._w_country_combo.addItem("1. Country…", "")
        for c in countries:
            self._w_country_combo.addItem(c, c)
        saved_c = self._sm.get_str("weather_country", "")
        if saved_c:
            idx = self._w_country_combo.findData(saved_c)
            if idx >= 0:
                self._w_country_combo.setCurrentIndex(idx)
                self._w_country_combo.blockSignals(False)
                self._on_w_country_changed(idx)
                return
        self._w_country_combo.blockSignals(False)

    def _on_w_country_changed(self, _idx: int) -> None:
        from ui.dynamic_island.weather_monitor import fetch_country_states
        country = str(self._w_country_combo.currentData() or "")
        self._w_state_combo.blockSignals(True)
        self._w_state_combo.clear()
        self._w_state_combo.addItem("Loading states…" if country else "2. State…", "")
        self._w_state_combo.blockSignals(False)
        self._w_city_combo.blockSignals(True)
        self._w_city_combo.clear()
        self._w_city_combo.addItem("3. City…", "")
        self._w_city_combo.blockSignals(False)
        if not country:
            return
        self._sm.set_str("weather_country", country)

        self._run_weather_lookup(lambda: fetch_country_states(country), self._populate_w_states)

    def _populate_w_states(self, states: list[str]) -> None:
        if not hasattr(self, "_w_state_combo"):
            return
        self._w_state_combo.blockSignals(True)
        self._w_state_combo.clear()
        self._w_state_combo.addItem("2. State…", "")
        for s in states:
            self._w_state_combo.addItem(s, s)
        saved_s = self._sm.get_str("weather_state", "")
        if saved_s:
            idx = self._w_state_combo.findData(saved_s)
            if idx >= 0:
                self._w_state_combo.setCurrentIndex(idx)
                self._w_state_combo.blockSignals(False)
                self._on_w_state_changed(idx)
                return
        self._w_state_combo.blockSignals(False)

    def _on_w_state_changed(self, _idx: int) -> None:
        from ui.dynamic_island.weather_monitor import fetch_state_cities
        country = str(self._w_country_combo.currentData() or "")
        state = str(self._w_state_combo.currentData() or "")
        self._w_city_combo.blockSignals(True)
        self._w_city_combo.clear()
        self._w_city_combo.addItem("Loading cities…" if state else "3. City…", "")
        self._w_city_combo.blockSignals(False)
        if not country or not state:
            return
        self._sm.set_str("weather_state", state)

        self._run_weather_lookup(lambda: fetch_state_cities(country, state), self._populate_w_cities)

    def _populate_w_cities(self, cities: list[str]) -> None:
        if not hasattr(self, "_w_city_combo"):
            return
        self._w_city_combo.blockSignals(True)
        self._w_city_combo.clear()
        self._w_city_combo.addItem("3. City…", "")
        for c in cities:
            self._w_city_combo.addItem(c, c)
        saved_city = self._sm.get_str("weather_city_only", "")
        if saved_city:
            idx = self._w_city_combo.findData(saved_city)
            if idx >= 0:
                self._w_city_combo.setCurrentIndex(idx)
        self._w_city_combo.blockSignals(False)

    def _on_w_city_changed(self, _idx: int) -> None:
        from ui.dynamic_island.weather_monitor import WeatherMonitor
        city = str(self._w_city_combo.currentData() or "")
        state = str(self._w_state_combo.currentData() or "")
        country = str(self._w_country_combo.currentData() or "")
        if not city:
            return
        self._sm.set_str("weather_city_only", city)
        main_win = self.window()
        notch = getattr(main_win, "_ambient_notch", None) if main_win else None
        if notch is None or getattr(notch, "_weather_mon", None) is None:
            return

        def lookup():
            ok, display, lat, lon = WeatherMonitor.resolve_location(city, state, country)
            if not ok:
                return (False, display, 0.0, 0.0, None)
            probe = WeatherMonitor(city=display, lat=lat, lon=lon)
            return (True, display, lat, lon, probe.fetch_now())

        self._run_weather_lookup(lookup, lambda result: self._apply_weather_city(notch, result))

    def _apply_weather_city(self, notch, result) -> None:
        if isinstance(result, Exception):
            logger.warning("Weather location lookup failed: %s", result)
            return
        ok, display, lat, lon, data = result
        if not ok:
            logger.info("Weather city was not resolved: %s", display)
            return
        self._sm.set_str("weather_city", display)
        self._sm.set_str("weather_lat", str(lat))
        self._sm.set_str("weather_lon", str(lon))
        monitor = getattr(notch, "_weather_mon", None)
        if monitor is not None:
            monitor.set_coords(display, lat, lon)
            if data:
                monitor.weather_updated.emit(data)

    def _on_export_csv(self) -> None:
        days = self._export_range_combo.currentData()
        end = date.today()
        if days == 0:
            start = end
        elif days == 99:
            start = end.replace(day=1)
        else:
            start = end - timedelta(days=days - 1)

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Report CSV", str(Path.home() / "Documents" / f"digital_wellbeing_report_{start}_{end}.csv"), "CSV Files (*.csv)",
        )

        if file_path:
            try:
                exporter = CSVExporter()
                dest = exporter.export_sessions(start, end, Path(file_path))
                self._data_status_lbl.setText(f"✓ Report exported to: {dest.name}")
                self._data_status_lbl.setStyleSheet("color: #0A84FF; font-weight: 600; font-size: 12px;")
            except Exception as exc:
                self._data_status_lbl.setText(f"✗ Export failed: {exc}")
                self._data_status_lbl.setStyleSheet("color: #FF453A; font-weight: 600; font-size: 12px;")

    def _on_backup_db(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Backup Database", str(Path.home() / "Documents" / f"digital_wellbeing_backup_{date.today()}.db"), "Database Files (*.db)",
        )
        if file_path:
            try:
                repo = Repository()
                dest = repo.backup_database(Path(file_path))
                self._data_status_lbl.setText(f"✓ Database backed up to: {dest.name}")
                self._data_status_lbl.setStyleSheet("color: #0A84FF; font-weight: 600; font-size: 12px;")
            except Exception as exc:
                self._data_status_lbl.setText(f"✗ Backup failed: {exc}")
                self._data_status_lbl.setStyleSheet("color: #FF453A; font-weight: 600; font-size: 12px;")

    def _on_restore_db(self) -> None:
        reply = QMessageBox.question(
            self, "Confirm Database Restore", "Restoring database will overwrite your current tracking data. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Database Backup", str(Path.home() / "Documents"), "Database Files (*.db)",
            )
            if file_path:
                try:
                    repo = Repository()
                    repo.restore_database(Path(file_path))
                    self._data_status_lbl.setText(f"✓ Database restored successfully from: {Path(file_path).name}")
                    self._data_status_lbl.setStyleSheet("color: #0A84FF; font-weight: 600; font-size: 12px;")
                except Exception as exc:
                    self._data_status_lbl.setText(f"✗ Restore failed: {exc}")
                    self._data_status_lbl.setStyleSheet("color: #FF453A; font-weight: 600; font-size: 12px;")

    def _on_clear_history(self) -> None:
        reply = QMessageBox.warning(
            self, "Confirm Clear History", "Are you sure you want to permanently delete all tracking history? This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                repo = Repository()
                count = repo.clear_all_sessions()
                self._data_status_lbl.setText(f"✓ Cleared {count} sessions from history.")
                self._data_status_lbl.setStyleSheet("color: #0A84FF; font-weight: 600; font-size: 12px;")
            except Exception as exc:
                self._data_status_lbl.setText(f"✗ Clear history failed: {exc}")
                self._data_status_lbl.setStyleSheet("color: #FF453A; font-weight: 600; font-size: 12px;")

    def _save(self) -> None:
        if self._selected_theme:
            self._sm.theme = self._selected_theme
        self._sm.set_int("idle_threshold_s", self._idle_spin.value() * 60)
        self._sm.set_bool("notifications_enabled", self._notif_check.isChecked())
        self._sm.set_bool("minimize_to_tray", self._minimize_tray_check.isChecked())
        self._sm.display_name = self._display_name_edit.text().strip()
        self._sm.debug_tracking = self._debug_tracking_check.isChecked()
        self._sm.set_int("daily_limit_minutes", self._limit_spin.value())

        self._sm.set_bool("parental_controls_enabled", self._pc_enabled.isChecked())
        self._sm.set_bool("shortform_blocking_enabled", self._pc_shortform.isChecked())
        self._sm.set_bool("pc_block_yt_shorts", self._pc_shorts.isChecked())
        self._sm.set_bool("pc_block_ig_reels", self._pc_reels.isChecked())
        self._sm.set_bool("pc_block_tiktok", self._pc_tiktok.isChecked())
        import json
        self._sm.set("content_guard_presets", json.dumps([key for key, check in self._pc_preset_checks.items() if check.isChecked()]))
        self._content_guard.invalidate()
        self._sm.set_bool("attention_nudge_enabled", self._prod_nudge.isChecked())
        self._sm.set_bool("focus_break_reminders", self._prod_break.isChecked())
        if hasattr(self, "_prod_notch"):
            self._sm.set_bool("ambient_notch_enabled", self._prod_notch.isChecked())
        self._sm.set_int("prod_screen_goal_hours", self._prod_screen_goal_spin.value())
        self._sm.set_bool("prod_startup_focus", self._prod_startup_focus.isChecked())

        self._sm.sleepguard_enabled = self._sg_enable_check.isChecked()
        act_val = self._sg_action_combo.currentData()
        if act_val:
            self._sm.sleepguard_action = act_val
        mode_val = self._sg_mode_combo.currentData()
        if mode_val:
            self._sm.shutdown_mode = mode_val
        self._sm.idle_timeout_minutes = self._sg_timeout_spin.value()
        self._sm.countdown_seconds = self._sg_countdown_spin.value()
        
        test_val = self._sg_test_timeout_combo.currentData()
        if test_val is not None:
            self._sm.testing_idle_timeout_s = test_val
        
        media_timeout_val = self._sg_media_timeout_combo.currentData()
        if media_timeout_val is not None:
            self._sm.media_idle_timeout_minutes = media_timeout_val
            
        self._sm.auto_update_enabled = self._auto_update_check.isChecked()
        self._sm.notify_updates = self._notify_update_check.isChecked()

        ret_val = self._retention_combo.currentData()
        if ret_val is not None:
            self._sm.set_int("history_retention_days", ret_val)
            if ret_val > 0:
                from analytics.engine import AnalyticsEngine
                try:
                    AnalyticsEngine().run_cleanup(ret_val)
                except Exception as e:
                    print(f"Cleanup error: {e}")

        if self._autostart_check.isChecked():
            try:
                enable_autostart()
            except Exception as exc:
                QMessageBox.warning(self, "Autostart Failed", str(exc))
        else:
            try:
                disable_autostart()
            except Exception as exc:
                QMessageBox.warning(self, "Autostart Failed", str(exc))

        if self._tracker:
            self._tracker.reload_settings()

        self.settings_changed.emit()
        QMessageBox.information(self, "Settings Saved", "Preferences have been successfully saved.")

    def on_data_changed(self) -> None:
        if hasattr(self, "_display_name_edit"):
            self._display_name_edit.setText(self._sm.display_name)

    # ─── In-App Update Handlers & State Updaters ───────────────────────────

    def _on_check_updates_clicked(self) -> None:
        self._upd_status_lbl.setText("Checking for updates...")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 500; color: #A1A1A6;")
        self._check_updates_btn.setEnabled(False)
        self.manual_update_requested.emit()

    def _on_update_now_clicked(self) -> None:
        self._update_now_btn.setEnabled(False)
        self._update_later_btn.setEnabled(False)
        self._check_updates_btn.setEnabled(False)
        self.update_now_requested.emit()

    def _on_update_later_clicked(self) -> None:
        self._update_now_btn.setVisible(False)
        self._update_later_btn.setVisible(False)
        self._upd_status_lbl.setText("Update postponed for this session")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 500; color: #A1A1A6;")
        self.update_later_requested.emit()

    def set_update_status_up_to_date(self) -> None:
        self._upd_status_lbl.setText("You're up to date")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #0A84FF;")
        self._check_updates_btn.setEnabled(True)
        self._update_now_btn.setVisible(False)
        self._update_later_btn.setVisible(False)
        self._upd_progress_lbl.setVisible(False)
        self._upd_progress_bar.setVisible(False)
        if hasattr(self, "_upd_notes_title"):
            self._upd_notes_title.setVisible(False)
        if hasattr(self, "_upd_notes_box"):
            self._upd_notes_box.setVisible(False)

    def set_update_available(self, version: str, notes: str = "") -> None:
        clean_ver = str(version).lstrip("vV")
        self._upd_status_lbl.setText(f"Digital Wellbeing {clean_ver} is available")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #0A84FF;")
        self._check_updates_btn.setEnabled(True)
        self._update_now_btn.setVisible(True)
        self._update_now_btn.setEnabled(True)
        self._update_later_btn.setVisible(True)
        self._update_later_btn.setEnabled(True)
        self._upd_progress_lbl.setVisible(False)
        self._upd_progress_bar.setVisible(False)
        clean_notes = (notes or "").strip()
        if hasattr(self, "_upd_notes_title") and hasattr(self, "_upd_notes_box"):
            if clean_notes:
                self._upd_notes_title.setText(f"What's New in v{clean_ver}")
                self._upd_notes_title.setVisible(True)
                self._upd_notes_box.setPlainText(clean_notes)
                self._upd_notes_box.setVisible(True)
            else:
                self._upd_notes_title.setVisible(True)
                self._upd_notes_title.setText(f"What's New in v{clean_ver}")
                self._upd_notes_box.setPlainText("Bug fixes, performance improvements, and visual polish.")
                self._upd_notes_box.setVisible(True)

    def set_update_error(self, message: str = "Couldn't check for updates right now.") -> None:
        self._upd_status_lbl.setText("Couldn't check for updates right now.")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 500; color: #A1A1A6;")
        self._check_updates_btn.setEnabled(True)
        self._update_now_btn.setVisible(False)
        self._update_later_btn.setVisible(False)
        self._upd_progress_lbl.setVisible(False)
        self._upd_progress_bar.setVisible(False)

    def set_download_progress(self, percent: int, version: str = "") -> None:
        clean_ver = str(version).lstrip("vV") if version else ""
        ver_str = f"Digital Wellbeing {clean_ver}" if clean_ver else "update"
        self._upd_progress_lbl.setVisible(True)
        self._upd_progress_bar.setVisible(True)
        self._upd_progress_bar.setValue(percent)
        self._upd_progress_lbl.setText(f"Downloading {ver_str} — {percent}%")
        self._upd_status_lbl.setText(f"Downloading {ver_str}...")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #0A84FF;")

    def set_installing_status(self, version: str = "") -> None:
        clean_ver = str(version).lstrip("vV") if version else ""
        ver_str = f"Digital Wellbeing {clean_ver}" if clean_ver else "update"
        self._upd_progress_lbl.setVisible(True)
        self._upd_progress_lbl.setText(f"Installing {ver_str}...")
        self._upd_progress_bar.setVisible(True)
        self._upd_progress_bar.setValue(100)
        self._upd_status_lbl.setText(f"Installing {ver_str}...")
        self._upd_status_lbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #0A84FF;")
        self._check_updates_btn.setEnabled(False)
        self._update_now_btn.setEnabled(False)
        self._update_later_btn.setEnabled(False)

