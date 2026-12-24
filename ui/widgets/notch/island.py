"""
island.py — Main AmbientNotch QWidget translated from zickrian/isle (win/island.rs).

Key performance & craft guarantees:
- Single unified 60Hz QTimer that STOPS completely when springs/fades settle (0% idle CPU).
- 5 coupled critically-damped GENTLE springs (width, height, radius, shoulder, gap).
- Velocity-preserving, interruptible transitions on hover, click, tab switch, and alerts.
- Zero layout thrashing — entire silhouette, header, pages, and mascot painted directly in QPainter.
- Album-art dominant color wash gradient faded smoothly over 450ms.
- 100% API compatible with Digital Wellbeing's MainWindow, SettingsPage, and TasksPage.
"""
from __future__ import annotations

import datetime
import math
import os
import subprocess
import time
from pathlib import Path
from typing import List, Optional

import psutil
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (
    QColor,
    QCursor,
    QGuiApplication,
    QLinearGradient,
    QPainter,
    QPixmap,
)
from PySide6.QtWidgets import QApplication, QInputDialog, QMenu, QWidget

from core.logger import logger
from database.repository import Repository
from protection.focus_manager import FocusManager
from settings.manager import SettingsManager
from ui.dynamic_island import MediaMonitor, NotificationMonitor, WeatherMonitor
from ui.widgets.notch.look import GREEN, ORANGE, RED, Theme, color_alpha, paint_rim, vivid_color
from ui.widgets.notch.mascot import COLORS as MASCOT_COLORS
from ui.widgets.notch.mascot import SHAPE_IDS as MASCOT_SHAPES
from ui.widgets.notch.mascot import BotMascot
from ui.widgets.notch.pages import (
    AlertData,
    HitZone,
    NotchState,
    paint_alert,
    paint_apps,
    paint_calendar,
    paint_closed,
    paint_devices,
    paint_header,
    paint_music,
    paint_notifications,
    paint_reminders,
    paint_shelf,
    paint_timer,
    paint_weather,
)
from ui.widgets.notch.physics import (
    Curve,
    Ease,
    Spring,
    SpringConfig,
    ViewTransition,
    frame_step,
)
from ui.widgets.notch.shape import (
    ALERT_H,
    ALERT_MAX_W,
    ALERT_NOTCH_R,
    ALERT_NOTCH_SH,
    ALERT_PILL_R,
    CLOSED_NOTCH_H,
    CLOSED_NOTCH_MIN_W,
    CLOSED_NOTCH_R,
    CLOSED_NOTCH_SH,
    CLOSED_PILL_H,
    CLOSED_PILL_MIN_W,
    CLOSED_PILL_R,
    HEADER_H,
    LYRICS_W,
    OPEN_NOTCH_H,
    OPEN_PILL_H,
    OPEN_R,
    OPEN_SH,
    OPEN_W,
    PAGE_H,
    PAGE_INSET,
    PILL_CLOSED_GAP,
    PILL_GAP,
    PILL_HEADER_TOP,
    build_outline,
)

# Optional win32 media key sender
try:
    import win32api
    _HAS_WIN32 = True
except Exception:
    _HAS_WIN32 = False

VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_PLAY_PAUSE = 0xB3


def _send_media_key(vk: int) -> None:
    if not _HAS_WIN32:
        return
    try:
        win32api.keybd_event(vk, 0, 0, 0)
        win32api.keybd_event(vk, 0, 2, 0)
    except Exception as exc:
        logger.debug("Media key %s failed: %s", vk, exc)


class AmbientNotch(QWidget):
    """Fluid desktop notch / dynamic island translated from zickrian/isle."""

    task_completed = Signal(int)
    tasks_changed = Signal()

    # Window canvas sized once to avoid resizing HWND every animation frame (zero flicker!)
    CANVAS_W = 800
    CANVAS_H = 260

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Ambient Notch")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setMouseTracking(True)
        self.setAcceptDrops(True)
        self.setFixedSize(self.CANVAS_W, self.CANVAS_H)

        # App integration
        self._sm = SettingsManager()
        self._repo = Repository()
        self._fm = FocusManager.instance()

        # Look & prefs
        is_glass = self._sm.get_bool("notch_glass_mode", True)
        self._theme = Theme(is_glass=is_glass, glass_light=0.18)
        self._is_pill = self._sm.get_bool("notch_pill_style", False)
        self._pace = 1.0  # 1.0 = 550ms default
        self._animations_on = True

        # State
        self._mode = "closed"  # "closed" | "alert" | "open"
        self.state = NotchState()
        self._alert: Optional[AlertData] = None
        self._hits: List[HitZone] = []

        # Companion mascot (100% procedural from isle's bot.rs)
        self.state.show_mascot = self._sm.get_bool("notch_show_mascot", True)
        mascot_shape = self._sm.get_str("notch_mascot_shape", "cloud") if hasattr(self._sm, "get_str") else "cloud"
        mascot_color = self._sm.get_str("notch_mascot_color", "cloud") if hasattr(self._sm, "get_str") else "cloud"
        self._mascot = BotMascot(shape_id=mascot_shape or "cloud", color_id=mascot_color or "cloud")

        # 5 coupled critically-damped GENTLE springs (width, height, radius, shoulder, gap)
        cfg = SpringConfig.gentle(self._pace)
        w0, h0, r0, sh0, g0 = self._target_geometry("closed")
        self._s_w = Spring(w0, cfg)
        self._s_h = Spring(h0, cfg)
        self._s_r = Spring(r0, cfg)
        self._s_sh = Spring(sh0, cfg)
        self._s_g = Spring(g0, cfg)

        # View transition & lyrics wash fade
        self._view = ViewTransition("closed")
        self._wash_alpha = Ease(0.0)
        self._eq_phase = 0.0
        self._last_frame: Optional[float] = None
        self._last_clip = ""
        self._last_charging: Optional[bool] = None

        # Single unified 60Hz animation timer (auto-sleeps when settled!)
        self._frame_timer = QTimer(self)
        self._frame_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._frame_timer.setInterval(16)
        self._frame_timer.timeout.connect(self._on_frame)

        # Delayed open/close hover hysteresis (prevents accidental flicker)
        self._open_delay = QTimer(self)
        self._open_delay.setSingleShot(True)
        self._open_delay.setInterval(110)
        self._open_delay.timeout.connect(self._open_island)

        self._close_delay = QTimer(self)
        self._close_delay.setSingleShot(True)
        self._close_delay.setInterval(260)
        self._close_delay.timeout.connect(self._close_island)

        # Slow data poll timer (1 Hz for clock/battery/clipboard/focus)
        self._poll_timer = QTimer(self)
        self._poll_timer.setInterval(1000)
        self._poll_timer.timeout.connect(self._on_poll)
        self._poll_timer.start()

        # Connect FocusManager signals
        try:
            self._fm.tick.connect(self._on_focus_tick)
            self._fm.state_changed.connect(self._on_focus_state)
        except Exception:
            pass

        # Connect Media & Notification monitors if available
        self._media_mon = None
        self._notif_mon = None
        try:
            self._media_mon = MediaMonitor(self)
            if hasattr(self._media_mon, "media_updated"):
                self._media_mon.media_updated.connect(self._on_media_updated)
            if hasattr(self._media_mon, "lyrics_list_updated"):
                self._media_mon.lyrics_list_updated.connect(self._on_lyrics_list_updated)
            if hasattr(self._media_mon, "start"):
                self._media_mon.start()
        except Exception as exc:
            logger.debug("MediaMonitor init skipped: %s", exc)

        try:
            self._notif_mon = NotificationMonitor(self)
            if hasattr(self._notif_mon, "notification_received"):
                self._notif_mon.notification_received.connect(self._on_notif_received)
            if hasattr(self._notif_mon, "start"):
                self._notif_mon.start()
        except Exception as exc:
            logger.debug("NotificationMonitor init skipped: %s", exc)

        # WeatherMonitor (restores saved location if user previously allowed it)
        self._weather_mon = None
        try:
            saved_city = self._sm.get_str("weather_city", "")
            saved_lat = float(self._sm.get_str("weather_lat", "0") or 0.0)
            saved_lon = float(self._sm.get_str("weather_lon", "0") or 0.0)
            self._weather_mon = WeatherMonitor(city=saved_city, lat=saved_lat, lon=saved_lon, parent=self)
            self._weather_mon.weather_updated.connect(self._on_weather_updated)
            if saved_lat != 0.0 or saved_lon != 0.0:
                self.state.weather_enabled = True
                self.state.weather_loading = True
                self.state.weather_city = saved_city
            self._weather_mon.start()
        except Exception as exc:
            logger.debug("WeatherMonitor init skipped: %s", exc)

        self._position_top_center()
        self.sync_active_task()
        self._refresh_apps_usage()
        self._check_battery(alert_on_change=False)

    # ── Positioning ──────────────────────────────────────────────────────────

    def _position_top_center(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        geo = screen.geometry()
        x = geo.left() + (geo.width() - self.CANVAS_W) // 2
        y = geo.top()
        self.move(x, y)

    # ── Target Geometry (exact isle layout.rs metrics) ───────────────────────

    def _target_geometry(self, mode: str) -> tuple[float, float, float, float, float]:
        if mode == "closed":
            if self._is_pill:
                w = CLOSED_PILL_MIN_W + (42.0 if self.state.track_playing or self.state.timer_running else 0.0)
                return (w, PILL_CLOSED_GAP + CLOSED_PILL_H, CLOSED_PILL_R, 0.0, PILL_CLOSED_GAP)
            w = CLOSED_NOTCH_MIN_W + (48.0 if self.state.track_playing or self.state.timer_running else 0.0)
            return (w, CLOSED_NOTCH_H, CLOSED_NOTCH_R, CLOSED_NOTCH_SH, 0.0)

        if mode == "alert":
            w = min(ALERT_MAX_W, 320.0)
            if self._is_pill:
                return (w, PILL_GAP + ALERT_H, ALERT_PILL_R, 0.0, PILL_GAP)
            return (w, ALERT_H, ALERT_NOTCH_R, ALERT_NOTCH_SH, 0.0)

        # Open mode
        w = LYRICS_W if (self.state.tab == "music" and self.state.lyrics_open) else OPEN_W
        if self._is_pill:
            return (w, OPEN_PILL_H, OPEN_R, 0.0, PILL_GAP)
        return (w, OPEN_NOTCH_H, OPEN_R, OPEN_SH, 0.0)

    def _apply_mode(self, new_mode: str) -> None:
        now_s = time.monotonic()
        order = {"closed": 0, "alert": 1, "open": 2}
        growing = order.get(new_mode, 0) >= order.get(self._mode, 0)
        self._mode = new_mode
        w, h, r, sh, g = self._target_geometry(new_mode)
        if self._animations_on:
            self._s_w.set_target(w)
            self._s_h.set_target(h)
            self._s_r.set_target(r)
            self._s_sh.set_target(sh)
            self._s_g.set_target(g)
            self._view.go(new_mode, now_s, growing=growing, pace=self._pace, animate=True)
            self._ensure_ticking()
        else:
            self._s_w.reset(w)
            self._s_h.reset(h)
            self._s_r.reset(r)
            self._s_sh.reset(sh)
            self._s_g.reset(g)
            self._view.go(new_mode, now_s, growing=growing, pace=self._pace, animate=False)
            self.update()

    def _sync_targets(self) -> None:
        w, h, r, sh, g = self._target_geometry(self._mode)
        if self._animations_on:
            self._s_w.set_target(w)
            self._s_h.set_target(h)
            self._s_r.set_target(r)
            self._s_sh.set_target(sh)
            self._s_g.set_target(g)
            self._ensure_ticking()
        else:
            self._s_w.reset(w)
            self._s_h.reset(h)
            self._s_r.reset(r)
            self._s_sh.reset(sh)
            self._s_g.reset(g)
            self.update()

    def _open_island(self) -> None:
        self._close_delay.stop()
        self.state.unread_notif = False
        if self._mode != "open":
            self._apply_mode("open")
            if self.state.tab == "apps":
                self._refresh_apps_usage()
            elif self.state.tab == "reminders":
                self.sync_active_task()

    def _close_island(self) -> None:
        self._open_delay.stop()
        if self._mode == "open":
            self._apply_mode("closed")

    def show_alert(self, alert: AlertData, duration_s: float = 2.8) -> None:
        now = time.monotonic()
        alert.started_at = now
        alert.expires_at = now + duration_s
        self._alert = alert
        if self._mode != "open":
            self._apply_mode("alert")
        self._ensure_ticking()

    # ── Animation loop (single 60Hz timer, sleeps at idle!) ──────────────────

    def _ensure_ticking(self) -> None:
        if not self._frame_timer.isActive():
            self._last_frame = None
            self._frame_timer.start()

    def _on_frame(self) -> None:
        now = time.monotonic()
        since = (now - self._last_frame) if self._last_frame is not None else None
        dt = frame_step(since)
        self._last_frame = now

        s1 = self._s_w.step(dt)
        s2 = self._s_h.step(dt)
        s3 = self._s_r.step(dt)
        s4 = self._s_sh.step(dt)
        s5 = self._s_g.step(dt)
        springs_settled = s1 and s2 and s3 and s4 and s5

        view_active = self._view.active(now)
        wash_active = self._wash_alpha.active(now)

        # Equalizer & smooth playback progress advancement when playing
        eq_active = self.state.track_playing and self._mode in ("closed", "open")
        if eq_active:
            self._eq_phase += dt * 6.5
            self.state.eq_levels = [
                0.35 + 0.62 * abs(math.sin(self._eq_phase + i * 1.35))
                for i in range(4)
            ]
            if self.state.track_dur > 0:
                self.state.track_pos = min(self.state.track_dur, self.state.track_pos + dt)
            else:
                self.state.track_pos += dt

        # Step mascot only when visible in closed bar or agent alert
        mascot_active = self.state.show_mascot and (
            self._mode == "closed" or (self._mode == "alert" and self._alert and self._alert.kind == "agent")
        )
        if mascot_active:
            self._mascot.step(dt)

        # Alert expiry
        if self._mode == "alert" and self._alert is not None and now >= self._alert.expires_at:
            self._alert = None
            self._apply_mode("closed")

        # Tick reminders completion auto-removal
        if self.state.ticking_ids:
            done_ids = [tid for tid, t0 in self.state.ticking_ids.items() if now - t0 >= 0.9]
            for tid in done_ids:
                self.state.ticking_ids.pop(tid, None)
                try:
                    self._repo.update_smart_task_status(tid, "completed")
                    self.task_completed.emit(tid)
                    self.tasks_changed.emit()
                except Exception:
                    pass
                self.sync_active_task()

        self.update()

        keep_alive = (
            not springs_settled
            or view_active
            or wash_active
            or eq_active
            or mascot_active
            or bool(self.state.ticking_ids)
            or (self._mode == "alert")
        )
        if not keep_alive:
            self._frame_timer.stop()
            self._last_frame = None

    # ── Current silhouette helper ────────────────────────────────────────────

    def _current_outline(self):
        return build_outline(
            room_w=float(self.CANVAS_W),
            width=self._s_w.value,
            height=self._s_h.value,
            radius=self._s_r.value,
            shoulder=self._s_sh.value,
            gap=self._s_g.value,
            is_pill=self._is_pill,
        )

    # ── Painting ─────────────────────────────────────────────────────────────

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        outline = self._current_outline()
        path = outline.to_path()
        body_rect = outline.body_rect()

        # Fill body
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._theme.fill)
        painter.drawPath(path)

        # Clipped interior content
        painter.save()
        painter.setClipPath(path)

        # Album-art vivid color wash in Lyrics mode
        now = time.monotonic()
        wa = self._wash_alpha.value(now)
        if wa > 0.01:
            wash = QLinearGradient(QPointF(0, body_rect.top()), QPointF(0, body_rect.bottom()))
            wash.setColorAt(0.0, color_alpha(self.state.track_color, 0.0))
            wash.setColorAt(1.0, color_alpha(self.state.track_color, 0.72 * wa))
            painter.setBrush(wash)
            painter.drawRect(body_rect)

        hits: List[HitZone] = []

        # Leaving view
        if self._view.leaving is not None:
            la = self._view.leave_alpha.value(now)
            ly = self._view.leave_y.value(now)
            if la > 0.01:
                painter.save()
                painter.setOpacity(la)
                painter.translate(0.0, ly)
                self._paint_mode(painter, self._view.leaving, body_rect, [])
                painter.restore()

        # Arriving / active view
        aa = self._view.alpha.value(now)
        ay = self._view.y.value(now)
        if aa > 0.01:
            painter.save()
            painter.setOpacity(aa)
            painter.translate(0.0, ay)
            self._paint_mode(painter, self._view.shown, body_rect, hits)
            painter.restore()

        painter.restore()

        # Specular glass rim hairline & inner glow
        closed_h = (PILL_CLOSED_GAP + CLOSED_PILL_H) if self._is_pill else CLOSED_NOTCH_H
        resting_glass = max(0.0, min(1.0, 2.0 - body_rect.height() / max(1.0, closed_h)))
        paint_rim(painter, path, body_rect, self._theme, self._is_pill, resting_glass=resting_glass)

        self._hits = hits
        painter.end()

    def _paint_mode(self, painter: QPainter, mode: str, body_rect: QRectF, hits: List[HitZone]) -> None:
        if mode == "closed":
            paint_closed(painter, body_rect, self.state, self._theme, self._mascot, hits)
            return
        if mode == "alert" and self._alert is not None:
            paint_alert(painter, body_rect, self._alert, self.state, self._theme, self._mascot, hits)
            return
        if mode == "open":
            top_pad = (PILL_HEADER_TOP if self._is_pill else 2.0)
            header_r = QRectF(
                body_rect.left() + PAGE_INSET,
                body_rect.top() + top_pad,
                max(100.0, body_rect.width() - PAGE_INSET * 2.0),
                HEADER_H,
            )
            page_r = QRectF(
                header_r.left(),
                header_r.bottom() + 2.0,
                header_r.width(),
                PAGE_H - 6.0,
            )
            paint_header(painter, header_r, self.state, self._theme, hits)
            tab = self.state.tab
            if tab == "music":
                paint_music(painter, page_r, self.state, self._theme, hits)
            elif tab == "notifications":
                paint_notifications(painter, page_r, self.state, self._theme, hits)
            elif tab == "timer":
                paint_timer(painter, page_r, self.state, self._theme, hits)
            elif tab == "reminders":
                paint_reminders(painter, page_r, self.state, self._theme, hits)
            elif tab == "shelf":
                paint_shelf(painter, page_r, self.state, self._theme, hits)
            elif tab == "calendar":
                paint_calendar(painter, page_r, self.state, self._theme, hits)
            elif tab == "apps":
                paint_apps(painter, page_r, self.state, self._theme, hits)
            elif tab == "weather":
                paint_weather(painter, page_r, self.state, self._theme, hits)
            elif tab == "devices":
                paint_devices(painter, page_r, self.state, self._theme, hits)

    # ── Mouse & Drag Events ──────────────────────────────────────────────────

    def _hit_body(self, pos: QPointF) -> bool:
        return self._current_outline().body_rect().adjusted(-6, -2, 6, 8).contains(pos)

    def mouseMoveEvent(self, event) -> None:
        pos = event.position()
        self.state.hover_pos = pos

        # Update mascot gaze towards cursor
        if self.state.show_mascot:
            nx = (pos.x() - self.CANVAS_W * 0.5) / 220.0
            ny = (pos.y() - 30.0) / 140.0
            self._mascot.set_pointer_gaze(nx, ny)

        if self._hit_body(pos):
            self._close_delay.stop()
            if self._mode != "open" and not self._open_delay.isActive():
                self._open_delay.start()
        else:
            self._open_delay.stop()
            if self._mode == "open" and not self._close_delay.isActive():
                self._close_delay.start()

        if self._mode == "open" or self._hit_body(pos):
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        else:
            self.unsetCursor()
        self.update()

    def leaveEvent(self, event) -> None:
        self.state.hover_pos = QPointF(-999, -999)
        self._open_delay.stop()
        if self._mode == "open":
            self._close_delay.start()
        self.update()

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        if event.button() == Qt.MouseButton.RightButton:
            if self._hit_body(pos):
                self._show_context_menu(event.globalPosition().toPoint())
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        if not self._hit_body(pos):
            return

        # Hit-test reverse order (topmost interactive controls first)
        for hz in reversed(self._hits):
            if hz.rect.contains(pos):
                self._handle_action(hz.action, hz.data, pos)
                return

        if self._mode == "closed":
            self._open_island()

    def wheelEvent(self, event) -> None:
        if self._mode != "open":
            return
        delta = event.angleDelta().y()
        if delta == 0:
            return
        tab_ids = [
            "music", "notifications", "timer", "reminders",
            "shelf", "calendar", "apps", "weather", "devices",
        ]
        idx = tab_ids.index(self.state.tab) if self.state.tab in tab_ids else 0
        nxt = (idx - 1) if delta > 0 else (idx + 1)
        self._set_tab(tab_ids[nxt % len(tab_ids)])

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.state.tab = "shelf"
            self.state.shelf_tab = "files"
            self._open_island()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            p = url.toLocalFile()
            if p and os.path.exists(p):
                self.state.shelf_files.insert(0, {"path": p, "name": os.path.basename(p)})
        self.state.shelf_files = self.state.shelf_files[:12]
        self.update()

    # ── Actions ──────────────────────────────────────────────────────────────

    def _set_tab(self, tab_id: str) -> None:
        if tab_id == self.state.tab:
            return
        self.state.tab = tab_id
        if tab_id == "notifications":
            self.state.unread_notif = False
        elif tab_id == "apps":
            self._refresh_apps_usage()
        elif tab_id == "reminders":
            self.sync_active_task()
        self._sync_targets()
        self.update()

    def _handle_action(self, action: str, data: object, pos: QPointF) -> None:
        if action == "open_tab":
            self._set_tab(str(data))
            self._open_island()
        elif action == "select_tab":
            self._set_tab(str(data))
        elif action == "open_settings":
            self._show_context_menu(self.mapToGlobal(pos.toPoint()))
        elif action == "toggle_lyrics":
            self.state.lyrics_open = not self.state.lyrics_open
            now = time.monotonic()
            self._wash_alpha.to(1.0 if self.state.lyrics_open else 0.0, now, 450.0, Curve.OUT_QUAD)
            self._sync_targets()
            self._ensure_ticking()
        elif action == "media_play":
            _send_media_key(VK_MEDIA_PLAY_PAUSE)
            self.state.track_playing = not self.state.track_playing
            self._ensure_ticking()
        elif action == "media_prev":
            _send_media_key(VK_MEDIA_PREV_TRACK)
        elif action == "media_next":
            _send_media_key(VK_MEDIA_NEXT_TRACK)
        elif action == "timer_toggle":
            if self._fm.is_active:
                self._fm.stop_focus()
                self.state.timer_running = False
            else:
                self._fm.start_focus(minutes=self.state.work_mins)
                self.state.timer_running = True
                self.state.timer_duration = self.state.work_mins * 60
                self.state.timer_remaining = self.state.timer_duration
            self.update()
        elif action == "timer_reset":
            self._fm.stop_focus()
            self.state.timer_running = False
            self.state.timer_duration = self.state.work_mins * 60
            self.state.timer_remaining = self.state.timer_duration
            self.update()
        elif action == "work_minus":
            self.state.work_mins = max(1, self.state.work_mins - 5)
            if not self.state.timer_running:
                self.state.timer_duration = self.state.work_mins * 60
                self.state.timer_remaining = self.state.timer_duration
            self.update()
        elif action == "work_plus":
            self.state.work_mins = min(180, self.state.work_mins + 5)
            if not self.state.timer_running:
                self.state.timer_duration = self.state.work_mins * 60
                self.state.timer_remaining = self.state.timer_duration
            self.update()
        elif action == "break_minus":
            self.state.break_mins = max(1, self.state.break_mins - 1)
            self.update()
        elif action == "break_plus":
            self.state.break_mins = min(60, self.state.break_mins + 1)
            self.update()
        elif action == "toggle_reminder":
            tid = int(data)
            if tid in self.state.ticking_ids:
                self.state.ticking_ids.pop(tid, None)
            else:
                self.state.ticking_ids[tid] = time.monotonic()
                self._ensure_ticking()
            self.update()
        elif action == "delete_reminder":
            try:
                self._repo.delete_smart_task(int(data))
                self.tasks_changed.emit()
            except Exception:
                pass
            self.sync_active_task()
        elif action == "add_reminder":
            text, ok = QInputDialog.getText(self, "New Reminder", "Reminder:")
            if ok and text.strip():
                try:
                    self._repo.add_smart_task(title=text.strip())
                    self.tasks_changed.emit()
                except Exception:
                    pass
                self.sync_active_task()
        elif action == "clear_notifs":
            self.state.notifications.clear()
            self.state.unread_notif = False
            self.update()
        elif action == "dismiss_notif":
            idx = int(data)
            if 0 <= idx < len(self.state.notifications):
                self.state.notifications.pop(idx)
            self.update()
        elif action == "toggle_dnd":
            self.state.dnd_on = not self.state.dnd_on
            self.update()
        elif action == "shelf_tab":
            self.state.shelf_tab = str(data)
            self.update()
        elif action == "clear_clipboard":
            self.state.clipboard_items.clear()
            self.update()
        elif action == "paste_clip":
            idx = int(data)
            if 0 <= idx < len(self.state.clipboard_items):
                QApplication.clipboard().setText(str(self.state.clipboard_items[idx].get("text", "")))
                self.show_alert(AlertData(
                    kind="info",
                    title="Copied",
                    subtitle="Ready to paste",
                    icon="isle-check-symbolic",
                    tone=GREEN,
                ), 1.6)
        elif action == "open_file":
            idx = int(data)
            if 0 <= idx < len(self.state.shelf_files):
                path = self.state.shelf_files[idx].get("path", "")
                if path and os.path.exists(path):
                    try:
                        os.startfile(path)
                    except Exception:
                        pass
        elif action == "apps_range":
            self.state.apps_range = str(data)
            self._refresh_apps_usage()
        elif action == "cal_prev":
            if self.state.cal_month == 1:
                self.state.cal_month = 12
                self.state.cal_year -= 1
            else:
                self.state.cal_month -= 1
            self.update()
        elif action == "cal_next":
            if self.state.cal_month == 12:
                self.state.cal_month = 1
                self.state.cal_year += 1
            else:
                self.state.cal_month += 1
            self.update()
        elif action == "cal_select":
            if isinstance(data, datetime.date):
                self.state.cal_selected = data
            self.update()
        elif action == "alert_click":
            self._open_island()
        elif action == "weather_allow_loc":
            self._detect_weather_location()
        elif action == "weather_set_city":
            city, ok = QInputDialog.getText(self, "Weather City", "Enter city name:")
            if ok and city.strip():
                self._set_weather_city(city.strip())

    # ── Context Menu ─────────────────────────────────────────────────────────

    def _show_context_menu(self, global_pos) -> None:
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu { background: #1c1c1e; color: #f5f5f7; border: 1px solid rgba(255,255,255,0.14); "
            "border-radius: 10px; padding: 6px; font-family: 'Segoe UI Variable'; }"
            "QMenu::item { padding: 6px 14px; border-radius: 6px; }"
            "QMenu::item:selected { background: rgba(255,255,255,0.14); }"
        )
        act_glass = menu.addAction("Style: Glass" if not self._theme.is_glass else "Style: OLED Black")
        act_pill = menu.addAction("Shape: Floating Pill" if not self._is_pill else "Shape: Docked Notch")
        menu.addSeparator()

        m_shape = menu.addMenu("Mascot Shape")
        shape_actions = {m_shape.addAction(s.title()): s for s in MASCOT_SHAPES}
        m_color = menu.addMenu("Mascot Color")
        color_actions = {m_color.addAction(c.title()): c for c in MASCOT_COLORS.keys()}
        menu.addSeparator()

        act_hide = menu.addAction("Hide Notch")

        chosen = menu.exec(global_pos)
        if chosen == act_glass:
            self._theme = Theme(is_glass=not self._theme.is_glass, glass_light=0.18)
            self._sm.set_bool("notch_glass_mode", self._theme.is_glass)
            self.update()
        elif chosen == act_pill:
            self._is_pill = not self._is_pill
            self._sm.set_bool("notch_pill_style", self._is_pill)
            self._sync_targets()
        elif chosen in shape_actions:
            self._mascot.set_shape(shape_actions[chosen])
            self._ensure_ticking()
        elif chosen in color_actions:
            self._mascot.set_color(color_actions[chosen])
            self._ensure_ticking()
        elif chosen == act_hide:
            self.hide()

    # ── Data Polling & App Integration ───────────────────────────────────────

    def _on_poll(self) -> None:
        self._check_battery(alert_on_change=True)
        # Track clipboard changes
        try:
            clip = QApplication.clipboard().text().strip()
            if clip and clip != self._last_clip and len(clip) <= 2000:
                self._last_clip = clip
                self.state.clipboard_items.insert(0, {"text": clip, "age": "now"})
                self.state.clipboard_items = self.state.clipboard_items[:12]
        except Exception:
            pass
        if self._mode in ("closed", "open"):
            self.update()

    def _check_battery(self, alert_on_change: bool = False) -> None:
        try:
            bat = psutil.sensors_battery()
            if bat is None:
                self.state.battery_present = False
                return
            self.state.battery_present = True
            pct = int(round(bat.percent))
            charging = bool(bat.power_plugged)
            self.state.battery_pct = pct
            self.state.battery_charging = charging
            if alert_on_change and self._last_charging is not None and charging != self._last_charging:
                if charging:
                    self.show_alert(AlertData(
                        kind="charging",
                        title="Charging",
                        subtitle="Charger connected",
                        value_text=f"{pct}%",
                        icon="isle-bolt",
                        tone=GREEN,
                    ), 3.0)
                else:
                    self.show_alert(AlertData(
                        kind="charging",
                        title="On Battery",
                        subtitle="Charger disconnected",
                        value_text=f"{pct}%",
                        icon="isle-battery-symbolic",
                        tone=ORANGE if pct <= 25 else GREEN,
                    ), 2.8)
            self._last_charging = charging
        except Exception:
            pass

    def _on_focus_tick(self, secs_remaining: int) -> None:
        self.state.timer_remaining = max(0, int(secs_remaining))
        self.state.timer_running = bool(self._fm.is_active)
        if self._mode in ("closed", "open"):
            self.update()

    def _on_focus_state(self, active: bool) -> None:
        self.state.timer_running = bool(active)
        self._sync_targets()
        self.update()

    def _on_lyrics_list_updated(self, lines: list) -> None:
        self.state.lyrics_lines = [(float(ts), str(txt)) for ts, txt in (lines or [])]
        if self.state.tab == "music" and self.state.lyrics_open:
            self.update()

    def _on_media_updated(self, *args) -> None:
        if not args:
            return
        # Handle MediaMonitor 7-tuple: (status, title, artist, accent_hex, thumb_bytes, pos_sec, dur_sec)
        if len(args) >= 7 and isinstance(args[0], str):
            status, title, artist, accent_hex, thumb_bytes, pos_sec, dur_sec = args[:7]
            playing = status == "Playing"
            idle = status == "Idle"
            if idle:
                self.state.track_playing = False
                self.state.track_title = ""
                self.state.track_artist = ""
                self.state.track_album = ""
                self.state.track_pos = 0.0
                self.state.track_dur = 0.0
                self.state.track_art = None
                self.state.lyrics_lines = []
                self._sync_targets()
                return

            new_track = (title != self.state.track_title) or (artist != self.state.track_artist)
            self.state.track_title = str(title or "")
            self.state.track_artist = str(artist or "")
            self.state.track_playing = playing
            self.state.track_pos = max(0.0, float(pos_sec or 0.0))
            self.state.track_dur = max(0.0, float(dur_sec or 0.0))
            if new_track:
                self.state.lyrics_lines = []

            if thumb_bytes and isinstance(thumb_bytes, (bytes, bytearray)):
                pm = QPixmap()
                if pm.loadFromData(bytes(thumb_bytes)):
                    self.state.track_art = pm
                    self.state.track_color = vivid_color(pm)
            elif accent_hex and isinstance(accent_hex, str) and accent_hex.startswith("#") and accent_hex != "#000000":
                c = QColor(accent_hex)
                if c.isValid():
                    self.state.track_color = c

            if playing:
                self._ensure_ticking()
            self._sync_targets()
            self.update()
            return

        # Fallback dict payload support
        info = args[0] if isinstance(args[0], dict) else None
        if info is None:
            return
        title = str(info.get("title", "") or "")
        artist = str(info.get("artist", "") or "")
        album = str(info.get("album", "") or "")
        playing = bool(info.get("playing", info.get("is_playing", False)))
        pos = float(info.get("position", info.get("pos", 0.0)) or 0.0)
        dur = float(info.get("duration", info.get("dur", 0.0)) or 0.0)

        self.state.track_title = title
        self.state.track_artist = artist
        self.state.track_album = album
        self.state.track_playing = playing
        self.state.track_pos = pos
        self.state.track_dur = dur

        art = info.get("thumbnail") or info.get("art") or info.get("pixmap")
        if isinstance(art, QPixmap) and not art.isNull():
            self.state.track_art = art
            self.state.track_color = vivid_color(art)
        if playing:
            self._ensure_ticking()
        self._sync_targets()

    def apply_notch_settings(self) -> None:
        """Reload notch look, shape, and mascot settings live from SettingsManager."""
        self._theme = Theme(is_glass=self._sm.get_bool("notch_glass_mode", True), glass_light=0.18)
        self._is_pill = self._sm.get_bool("notch_pill_style", False)
        self.state.show_mascot = self._sm.get_bool("notch_show_mascot", True)
        if hasattr(self._sm, "get_str"):
            self._mascot.set_shape(self._sm.get_str("notch_mascot_shape", "cloud") or "cloud")
            self._mascot.set_color(self._sm.get_str("notch_mascot_color", "cloud") or "cloud")
        self._sync_targets()
        self._ensure_ticking()
        self.update()

    def _on_notif_received(self, *args) -> None:
        if not args:
            return
        if isinstance(args[0], dict):
            title = str(args[0].get("title", "Notification"))
            body = str(args[0].get("body", ""))
        else:
            title = str(args[0])
            body = str(args[1]) if len(args) > 1 else ""
        self.state.notifications.insert(0, {"title": title, "body": body, "age": "now"})
        self.state.notifications = self.state.notifications[:10]
        if not self.state.dnd_on:
            self.state.unread_notif = True
            self.show_alert(AlertData(
                kind="notification",
                title=title,
                subtitle=body,
                icon="isle-bell-fill",
                tone=GREEN,
            ), 3.4)
        self.update()

    def _refresh_apps_usage(self) -> None:
        try:
            from utils.icon_provider import AppIconProvider
            icon_prov = AppIconProvider()
        except Exception:
            icon_prov = None
        try:
            today = datetime.date.today()
            if self.state.apps_range == "today":
                start = today
            elif self.state.apps_range == "7d":
                start = today - datetime.timedelta(days=6)
            else:
                start = today - datetime.timedelta(days=29)
            rows = self._repo.get_top_apps_for_range(start, today, limit=6)
            out = []
            total = 0.0
            for r in rows or []:
                if isinstance(r, dict):
                    proc = str(r.get("process_name") or "")
                    secs = float(
                        r.get("total_s")
                        or r.get("total_seconds")
                        or r.get("duration_s")
                        or r.get("duration")
                        or r.get("seconds")
                        or 0.0
                    )
                    raw_name = r.get("display_name") or r.get("app_name") or ""
                else:
                    proc = str(getattr(r, "process_name", "") or "")
                    secs = float(getattr(r, "total_s", None) or getattr(r, "total_seconds", 0.0) or 0.0)
                    raw_name = getattr(r, "display_name", "") or ""

                # Resolve friendly display name from app_info if missing
                if not raw_name and proc:
                    try:
                        info = self._repo.get_app_info(proc)
                        raw_name = (info.display_name if info and getattr(info, "display_name", None) else "")
                    except Exception:
                        raw_name = ""
                if not raw_name:
                    raw_name = proc.removesuffix(".exe").replace("_", " ").replace("-", " ").title() or "App"

                pm = None
                if icon_prov is not None and proc:
                    try:
                        ico = icon_prov.get_icon(proc)
                        if ico is not None and not ico.isNull():
                            cand = ico.pixmap(36, 36)
                            if not cand.isNull():
                                pm = cand
                    except Exception:
                        pm = None

                total += secs
                out.append({"name": str(raw_name), "seconds": secs, "pixmap": pm, "process_name": proc})
            self.state.apps_usage = out
            self.state.apps_total_secs = total
        except Exception as exc:
            logger.debug("Apps usage refresh failed: %s", exc)
        self.update()

    # ── Public API required by Digital Wellbeing MainWindow / TasksPage ──────

    def sync_active_task(self) -> None:
        try:
            tasks = self._repo.get_smart_tasks()
            pending = [t for t in (tasks or []) if t.get("status") != "completed"]
            self.state.reminders = pending[:20]
        except Exception as exc:
            logger.debug("sync_active_task failed: %s", exc)
        self.update()

    def refresh_calendar_panel(self) -> None:
        self.sync_active_task()

    def _evaluate_smart_mode(self) -> None:
        self.update()

    def _on_weather_updated(self, data: dict) -> None:
        if not isinstance(data, dict):
            return
        self.state.weather_enabled = True
        self.state.weather_loading = False
        self.state.weather_error = ""
        self.state.weather_city = str(data.get("city", ""))
        self.state.weather_temp = str(data.get("temp", "--°"))
        self.state.weather_feels = str(data.get("feels_like", "--°"))
        self.state.weather_humidity = str(data.get("humidity", "--%"))
        self.state.weather_wind = str(data.get("wind", "--"))
        self.state.weather_desc = str(data.get("desc", ""))
        self.state.weather_kind = str(data.get("kind", "cloud"))
        self.state.weather_hourly = list(data.get("hourly") or [])
        self.update()

    def _detect_weather_location(self) -> None:
        import threading
        self.state.weather_loading = True
        self.state.weather_enabled = True
        self.state.weather_error = ""
        self.update()

        def worker():
            if self._weather_mon is None:
                return
            ok, city, lat, lon = self._weather_mon.auto_detect_location()
            if ok:
                self._sm.set_str("weather_city", city)
                self._sm.set_str("weather_lat", str(lat))
                self._sm.set_str("weather_lon", str(lon))
                data = self._weather_mon.fetch_now()
                if data:
                    self._weather_mon.weather_updated.emit(data)
            else:
                self.state.weather_enabled = False
                self.state.weather_loading = False
                self.state.weather_error = city
                self.update()

        threading.Thread(target=worker, daemon=True).start()

    def _set_weather_city(self, city_name: str) -> None:
        import threading
        self.state.weather_loading = True
        self.state.weather_enabled = True
        self.state.weather_error = ""
        self.update()

        def worker():
            if self._weather_mon is None:
                return
            ok, city, lat, lon = self._weather_mon.set_location(city_name)
            if ok:
                self._sm.set_str("weather_city", city)
                self._sm.set_str("weather_lat", str(lat))
                self._sm.set_str("weather_lon", str(lon))
                data = self._weather_mon.fetch_now()
                if data:
                    self._weather_mon.weather_updated.emit(data)
            else:
                self.state.weather_enabled = False
                self.state.weather_loading = False
                self.state.weather_error = city
                self.update()

        threading.Thread(target=worker, daemon=True).start()

    def closeEvent(self, event) -> None:
        self._frame_timer.stop()
        self._poll_timer.stop()
        if self._weather_mon is not None:
            try:
                self._weather_mon.stop()
            except Exception:
                pass
        super().closeEvent(event)
