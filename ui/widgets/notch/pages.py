"""
pages.py — Pixel-accurate QPainter renderers for every Isle notch view.
Matches the exact metrics, typography, colors, and layouts extracted from
zickrian/isle (win/pages/*.rs, win/alert.rs, win/island.rs).
"""
from __future__ import annotations

import calendar as pycal
import datetime
import math
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)

from ui.widgets.notch.icons import draw_icon
from ui.widgets.notch.look import (
    ACCENT,
    BLACK_CHIP_BOT,
    BLACK_CHIP_TOP,
    BLACK_CONTROL,
    BLACK_ROW,
    BLUE_PRIMARY,
    GREEN,
    ORANGE,
    RED,
    RED_SOFT,
    Theme,
    color_alpha,
    paint_battery,
    paint_equalizer,
    qfont,
    white_alpha,
)
from ui.widgets.notch.mascot import BotMascot


def _fmt_mmss(seconds: float) -> str:
    s = max(0, int(round(seconds)))
    return f"{s // 60}:{s % 60:02d}"


def _fmt_duration(seconds: float) -> str:
    s = max(0, int(seconds))
    h = s // 3600
    m = (s % 3600) // 60
    if h > 0:
        return f"{h}h {m}m" if m > 0 else f"{h}h"
    if m > 0:
        return f"{m}m"
    return f"{s}s"


def _round_pixmap(painter: QPainter, pix: QPixmap, rect: QRectF, radius: float) -> None:
    if pix.isNull():
        return
    painter.save()
    clip = QPainterPath()
    clip.addRoundedRect(rect, radius, radius)
    painter.setClipPath(clip)
    # Cover crop
    sw, sh = float(pix.width()), float(pix.height())
    tw, th = rect.width(), rect.height()
    scale = max(tw / max(1.0, sw), th / max(1.0, sh))
    dw, dh = sw * scale, sh * scale
    dx = rect.center().x() - dw * 0.5
    dy = rect.center().y() - dh * 0.5
    painter.drawPixmap(QRectF(dx, dy, dw, dh), pix, QRectF(0, 0, sw, sh))
    painter.restore()


def _elide(painter: QPainter, text: str, max_w: float) -> str:
    if not text or max_w <= 6:
        return ""
    fm = painter.fontMetrics()
    return fm.elidedText(text, Qt.TextElideMode.ElideRight, int(max_w))


@dataclass
class HitZone:
    rect: QRectF
    action: str
    data: object = None


@dataclass
class AlertData:
    kind: str = "charging"  # "charging" | "notification" | "info" | "agent"
    title: str = ""
    subtitle: str = ""
    value_text: str = ""  # e.g. "57%"
    icon: str = "isle-bolt"
    tone: QColor = field(default_factory=lambda: GREEN)
    app_pixmap: Optional[QPixmap] = None
    action_label: str = ""
    expires_at: float = 0.0
    started_at: float = 0.0


@dataclass
class NotchState:
    # Tabs & navigation
    tab: str = "music"  # music, notifications, timer, reminders, shelf, calendar, apps, devices
    lyrics_open: bool = False
    timer_more: bool = False
    shelf_tab: str = "clipboard"  # clipboard | files
    apps_range: str = "today"  # today | 7d | 30d

    # Media
    track_title: str = ""
    track_artist: str = ""
    track_album: str = ""
    track_playing: bool = False
    track_pos: float = 0.0
    track_dur: float = 0.0
    track_art: Optional[QPixmap] = None
    track_color: QColor = field(default_factory=lambda: QColor(36, 98, 78))
    lyrics_lines: List[Tuple[float, str]] = field(default_factory=list)
    eq_levels: List[float] = field(default_factory=lambda: [0.45, 1.0, 0.70, 0.35])

    # Timer / Focus
    timer_running: bool = False
    timer_phase: str = "Focus"  # Focus | Break
    timer_remaining: int = 25 * 60
    timer_duration: int = 25 * 60
    work_mins: int = 25
    break_mins: int = 5
    session_round: int = 1
    session_total: int = 4

    # Reminders (synced from Repository.get_smart_tasks)
    reminders: List[dict] = field(default_factory=list)
    ticking_ids: Dict[int, float] = field(default_factory=dict)

    # Notifications
    notifications: List[dict] = field(default_factory=list)
    dnd_on: bool = False
    unread_notif: bool = False

    # Calendar
    cal_year: int = field(default_factory=lambda: datetime.date.today().year)
    cal_month: int = field(default_factory=lambda: datetime.date.today().month)
    cal_selected: datetime.date = field(default_factory=datetime.date.today)
    cal_events: List[dict] = field(default_factory=list)

    # Shelf
    clipboard_items: List[dict] = field(default_factory=list)
    shelf_files: List[dict] = field(default_factory=list)
    shelf_copied_idx: int = -1
    shelf_copied_at: float = 0.0

    # Apps usage (from Repository.get_top_apps_for_range)
    apps_usage: List[dict] = field(default_factory=list)
    apps_total_secs: float = 0.0

    # Devices / battery
    devices: List[dict] = field(default_factory=list)

    # Weather
    weather_enabled: bool = False
    weather_loading: bool = False
    weather_city: str = ""
    weather_temp: str = "--°"
    weather_feels: str = "--°"
    weather_humidity: str = "--%"
    weather_wind: str = "--"
    weather_desc: str = ""
    weather_kind: str = "sun"
    weather_hourly: List[dict] = field(default_factory=list)
    weather_error: str = ""

    # Power
    battery_pct: int = 100
    battery_charging: bool = False
    battery_present: bool = False

    # Hover tracking
    hover_pos: QPointF = field(default_factory=lambda: QPointF(-999, -999))
    pressed_action: str = ""

    # Mascot & clock
    show_mascot: bool = True
    use_24h: bool = True


# Tab definitions (id, label, icon_name, fill_icon_name)
TABS: List[Tuple[str, str, str, str]] = [
    ("music", "Music", "isle-music", "isle-music-fill"),
    ("notifications", "Notifications", "isle-bell", "isle-bell-fill"),
    ("timer", "Timer", "isle-timer", "isle-timer-fill"),
    ("reminders", "Reminders", "isle-tasks", "isle-tasks-fill"),
    ("shelf", "Shelf", "isle-shelf", "isle-shelf-fill"),
    ("calendar", "Calendar", "isle-calendar", "isle-calendar-fill"),
    ("apps", "Apps", "isle-apps", "isle-apps-fill"),
    ("weather", "Weather", "isle-globe", "isle-globe"),
    ("devices", "Devices", "isle-headphones-symbolic", "isle-headphones-symbolic"),
]


def _hover_in(state: NotchState, rect: QRectF) -> bool:
    return rect.contains(state.hover_pos)


def _draw_pill_btn(
    painter: QPainter,
    rect: QRectF,
    label: str,
    theme: Theme,
    hovered: bool,
    bg: Optional[QColor] = None,
    fg: Optional[QColor] = None,
    icon: Optional[str] = None,
    font_size: float = 12.0,
    weight: int = 600,
    alpha: float = 1.0,
) -> None:
    painter.save()
    if alpha < 0.99:
        painter.setOpacity(painter.opacity() * alpha)
    if bg is not None:
        fill = bg.lighter(112) if hovered else bg
    else:
        fill = theme.control_hover_bg if hovered else theme.control_bg
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(fill)
    painter.drawRoundedRect(rect, rect.height() * 0.5, rect.height() * 0.5)

    text_col = fg if fg is not None else QColor(255, 255, 255)
    painter.setFont(qfont(font_size, weight))
    painter.setPen(text_col)
    if icon:
        isz = min(13.0, rect.height() * 0.55)
        fm = painter.fontMetrics()
        tw = fm.horizontalAdvance(label) if label else 0
        gap = 6.0 if label else 0.0
        total = isz + gap + tw
        sx = rect.center().x() - total * 0.5
        draw_icon(painter, icon, QRectF(sx, rect.center().y() - isz * 0.5, isz, isz), text_col)
        if label:
            painter.drawText(
                QRectF(sx + isz + gap, rect.top(), tw + 2.0, rect.height()),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                label,
            )
    else:
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)
    painter.restore()


# ── Closed Island Bar ────────────────────────────────────────────────────────

def paint_closed(
    painter: QPainter,
    rect: QRectF,
    state: NotchState,
    theme: Theme,
    mascot: BotMascot,
    hits: List[HitZone],
) -> None:
    """Exact State::Closed layout from win/island.rs."""
    now = datetime.datetime.now()
    cy = rect.center().y()
    inset = 10.0

    # Left sign: album art if playing, else timer ring, else mascot / unread dot
    left_x = rect.left() + inset
    if state.track_playing and state.track_art is not None and not state.track_art.isNull():
        art_r = QRectF(left_x, cy - 9.0, 18.0, 18.0)
        _round_pixmap(painter, state.track_art, art_r, 5.0)
        hits.append(HitZone(art_r.adjusted(-4, -4, 4, 4), "open_tab", "music"))
    elif state.timer_running:
        ring_r = QRectF(left_x, cy - 9.0, 18.0, 18.0)
        frac = state.timer_remaining / max(1.0, float(state.timer_duration))
        _paint_mini_ring(painter, ring_r, frac, theme.timer_accent if state.timer_phase == "Focus" else GREEN)
        hits.append(HitZone(ring_r.adjusted(-4, -4, 4, 4), "open_tab", "timer"))
    elif state.show_mascot:
        mascot.draw(painter, left_x + 9.0, cy, 18.0, badge="bang" if state.unread_notif else None)
        hits.append(HitZone(QRectF(left_x - 3, cy - 11, 24, 22), "open_tab", "notifications" if state.unread_notif else "music"))
    elif state.unread_notif:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(QPointF(left_x + 6.0, cy), 3.0, 3.0)

    # Center clock (or song title when playing)
    painter.save()
    t_str = now.strftime("%H:%M") if state.use_24h else now.strftime("%I:%M %p").lstrip("0")
    if state.track_playing and state.track_title:
        painter.setFont(qfont(13.0, 600))
        painter.setPen(white_alpha(0.95))
        avail = max(40.0, rect.width() - 68.0)
        txt = _elide(painter, state.track_title, avail)
        painter.drawText(
            QRectF(rect.left() + 34.0, rect.top(), avail, rect.height()),
            Qt.AlignmentFlag.AlignCenter,
            txt,
        )
    else:
        painter.setFont(qfont(13.5, 600))
        painter.setPen(white_alpha(0.98))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, t_str)
    painter.restore()

    # Right sign: live 4-bar equalizer if playing, else countdown if timer running
    right_x = rect.right() - inset
    if state.track_playing:
        paint_equalizer(painter, right_x - 18.0, cy, 13.0, state.eq_levels, True)
        hits.append(HitZone(QRectF(right_x - 22.0, cy - 10.0, 24.0, 20.0), "open_tab", "music"))
    elif state.timer_running:
        painter.save()
        painter.setFont(qfont(12.0, 600))
        painter.setPen(theme.timer_accent if state.timer_phase == "Focus" else GREEN)
        txt = _fmt_mmss(state.timer_remaining)
        painter.drawText(
            QRectF(right_x - 42.0, rect.top(), 42.0, rect.height()),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
            txt,
        )
        painter.restore()
        hits.append(HitZone(QRectF(right_x - 46.0, rect.top(), 48.0, rect.height()), "open_tab", "timer"))


def _paint_mini_ring(painter: QPainter, rect: QRectF, frac: float, color: QColor) -> None:
    painter.save()
    r = rect.adjusted(1.5, 1.5, -1.5, -1.5)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(white_alpha(0.20), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawEllipse(r)
    painter.setPen(QPen(color, 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    span = -int(round(max(0.0, min(1.0, frac)) * 360.0 * 16.0))
    painter.drawArc(r, 90 * 16, span)
    painter.restore()


# ── Compact Alert / Charging / Notification Pill ─────────────────────────────

def paint_alert(
    painter: QPainter,
    rect: QRectF,
    alert: AlertData,
    state: NotchState,
    theme: Theme,
    mascot: BotMascot,
    hits: List[HitZone],
) -> None:
    """Exact State::Alert pill matching pill-charging & pill-notification screenshots."""
    cy = rect.center().y()
    lx = rect.left() + 10.0

    # Lead badge (32x32)
    badge_r = QRectF(lx, cy - 16.0, 32.0, 32.0)
    if alert.kind == "charging":
        # Circular charging ring + bolt matching screenshot
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color_alpha(alert.tone, 0.22))
        painter.drawEllipse(badge_r)
        ring_r = badge_r.adjusted(2.0, 2.0, -2.0, -2.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(color_alpha(alert.tone, 0.25), 2.5))
        painter.drawEllipse(ring_r)
        painter.setPen(QPen(alert.tone, 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        pct = max(0, min(100, state.battery_pct))
        painter.drawArc(ring_r, 90 * 16, -int(round(pct / 100.0 * 360.0 * 16.0)))
        draw_icon(painter, "isle-bolt", badge_r.adjusted(8, 8, -8, -8), QColor(255, 255, 255))
        painter.restore()
    elif alert.kind == "agent":
        mascot.draw(painter, badge_r.center().x(), badge_r.center().y(), 30.0)
    elif alert.app_pixmap is not None and not alert.app_pixmap.isNull():
        _round_pixmap(painter, alert.app_pixmap, badge_r.adjusted(2, 2, -2, -2), 7.0)
    else:
        painter.save()
        grad = QLinearGradient(QPointF(0, badge_r.top()), QPointF(0, badge_r.bottom()))
        grad.setColorAt(0.0, color_alpha(alert.tone, 0.34))
        grad.setColorAt(1.0, color_alpha(alert.tone, 0.16))
        painter.setPen(QPen(white_alpha(0.08), 1.0))
        painter.setBrush(grad)
        painter.drawEllipse(badge_r)
        draw_icon(painter, alert.icon, badge_r.adjusted(8, 8, -8, -8), alert.tone)
        painter.restore()

    # Right accessory (percentage value or action button)
    right_end = rect.right() - 14.0
    if alert.value_text:
        painter.save()
        painter.setFont(qfont(18.0, 600, -0.2))
        painter.setPen(QColor(255, 255, 255))
        vw = painter.fontMetrics().horizontalAdvance(alert.value_text)
        painter.drawText(
            QRectF(right_end - vw - 4.0, rect.top(), vw + 4.0, rect.height()),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
            alert.value_text,
        )
        painter.restore()
        right_end -= vw + 14.0
    elif alert.action_label:
        bw = 62.0
        br = QRectF(right_end - bw, cy - 12.0, bw, 24.0)
        _draw_pill_btn(painter, br, alert.action_label, theme, _hover_in(state, br))
        hits.append(HitZone(br, "alert_action", alert))
        right_end -= bw + 10.0

    # Title + Subtitle
    tx = lx + 42.0
    tw = max(40.0, right_end - tx)
    painter.save()
    painter.setFont(qfont(14.0, 600))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(
        QRectF(tx, cy - 17.0, tw, 18.0),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
        _elide(painter, alert.title, tw),
    )
    painter.setFont(qfont(12.0, 400))
    painter.setPen(white_alpha(theme.hint_alpha))
    painter.drawText(
        QRectF(tx, cy + 1.0, tw, 16.0),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
        _elide(painter, alert.subtitle, tw),
    )
    painter.restore()

    hits.append(HitZone(rect, "alert_click", alert))


# ── Open Header Tab Bar ──────────────────────────────────────────────────────

def paint_header(
    painter: QPainter,
    header_rect: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    """Exact 32px header matching win/island.rs & screenshots."""
    cy = header_rect.center().y()
    x = header_rect.left()

    # Left tab pills
    painter.setFont(qfont(12.5, 600))
    fm = painter.fontMetrics()
    for tid, label, ico, ico_fill in TABS:
        active = tid == state.tab
        tw = fm.horizontalAdvance(label) if active else 0.0
        pad_x = 10.0 if active else 6.0
        gap = 6.0 if active else 0.0
        pw = pad_x + 15.0 + gap + tw + pad_x
        ph = 24.0
        pr = QRectF(x, cy - ph * 0.5, pw, ph)
        hov = _hover_in(state, pr)

        if active or hov:
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.tab_active_bg if active else theme.tab_hover_bg)
            painter.drawRoundedRect(pr, ph * 0.5, ph * 0.5)
            painter.restore()

        ico_alpha = 1.0 if active else (0.78 if hov else 0.55)
        draw_icon(
            painter,
            ico_fill if active else ico,
            QRectF(x + pad_x, cy - 7.5, 15.0, 15.0),
            white_alpha(ico_alpha),
        )
        # Unread dot on notifications tab
        if tid == "notifications" and state.unread_notif and not active:
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(RED)
            painter.drawEllipse(QPointF(x + pad_x + 13.0, cy - 5.5), 2.8, 2.8)
            painter.restore()

        if active:
            painter.save()
            painter.setFont(qfont(12.5, 600))
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(
                QRectF(x + pad_x + 15.0 + gap, pr.top(), tw + 2.0, ph),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                label,
            )
            painter.restore()

        hits.append(HitZone(pr, "select_tab", tid))
        x += pw + 2.0

    # Right status cluster: equalizer, timer ring, date + time, settings gear
    rx = header_rect.right()
    gear_r = QRectF(rx - 22.0, cy - 11.0, 22.0, 22.0)
    ghov = _hover_in(state, gear_r)
    if ghov:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme.flat_hover_bg)
        painter.drawEllipse(gear_r)
    draw_icon(painter, "isle-settings", gear_r.adjusted(3.5, 3.5, -3.5, -3.5), white_alpha(1.0 if ghov else 0.62))
    hits.append(HitZone(gear_r, "open_settings", None))
    rx -= 28.0

    now = datetime.datetime.now()
    time_str = now.strftime("%H:%M") if state.use_24h else now.strftime("%I:%M %p").lstrip("0")
    date_str = now.strftime("%a %#d %b") if hasattr(now, "strftime") else now.strftime("%a %d %b")
    try:
        date_str = now.strftime("%a %#d %b")
    except ValueError:
        date_str = now.strftime("%a %d %b")

    painter.save()
    painter.setFont(qfont(12.5, 600))
    time_w = painter.fontMetrics().horizontalAdvance(time_str)
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(
        QRectF(rx - time_w, header_rect.top(), time_w, header_rect.height()),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
        time_str,
    )
    rx -= time_w + 6.0

    painter.setFont(qfont(12.0, 400))
    date_w = painter.fontMetrics().horizontalAdvance(date_str)
    painter.setPen(white_alpha(0.82))
    painter.drawText(
        QRectF(rx - date_w, header_rect.top(), date_w, header_rect.height()),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
        date_str,
    )
    rx -= date_w + 10.0
    painter.restore()

    if state.timer_running:
        ring_r = QRectF(rx - 15.0, cy - 7.5, 15.0, 15.0)
        frac = state.timer_remaining / max(1.0, float(state.timer_duration))
        _paint_mini_ring(painter, ring_r, frac, theme.timer_accent if state.timer_phase == "Focus" else GREEN)
        rx -= 23.0

    # Hide decorative header equalizer when tabs + clock are tight
    if state.track_playing and (rx - 28.0) > (x + 12.0):
        paint_equalizer(painter, rx - 18.0, cy, 12.0, state.eq_levels, True)


# ── Page 1: Music & Lyrics ───────────────────────────────────────────────────

def paint_music(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    if state.lyrics_open:
        _paint_music_lyrics(painter, area, state, theme, hits)
        return

    cy = area.center().y()
    art_r = QRectF(area.left(), cy - 52.0, 104.0, 104.0)
    if state.track_art is not None and not state.track_art.isNull():
        _round_pixmap(painter, state.track_art, art_r, 16.0)
    else:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(BLACK_CONTROL if not theme.is_glass else white_alpha(0.10))
        painter.drawRoundedRect(art_r, 16.0, 16.0)
        draw_icon(painter, "isle-music", art_r.adjusted(33, 33, -33, -33), white_alpha(0.45))

    col_x = area.left() + 124.0
    col_w = area.right() - col_x

    # Top-right mode buttons (Lyrics, Output)
    btn_y = cy - 42.0
    out_r = QRectF(area.right() - 28.0, btn_y, 28.0, 28.0)
    lyr_r = QRectF(out_r.left() - 34.0, btn_y, 28.0, 28.0)
    for r, ico, act in ((lyr_r, "isle-lyrics", "toggle_lyrics"), (out_r, "isle-output", "open_audio")):
        if _hover_in(state, r):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.flat_hover_bg)
            painter.drawEllipse(r)
        draw_icon(painter, ico, r.adjusted(5, 5, -5, -5), white_alpha(0.85))
        hits.append(HitZone(r, act, None))

    # Title + subtitle
    title = state.track_title or "Nothing playing"
    sub = " — ".join(p for p in (state.track_artist, state.track_album) if p) or "Play something in Spotify or YouTube"
    tw = max(40.0, lyr_r.left() - col_x - 8.0)
    painter.save()
    painter.setFont(qfont(17.0, 600))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(
        QRectF(col_x, cy - 43.0, tw, 22.0),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
        _elide(painter, title, tw),
    )
    painter.setFont(qfont(13.0, 400))
    painter.setPen(white_alpha(theme.subtitle_alpha))
    painter.drawText(
        QRectF(col_x, cy - 20.0, tw, 18.0),
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
        _elide(painter, sub, tw),
    )
    painter.restore()

    # Progress bar
    bar_y = cy + 12.0
    _paint_seekbar(painter, QRectF(col_x, bar_y - 8.0, col_w, 16.0), state, theme, hits)

    # Transport controls
    ctrl_y = cy + 40.0
    ctrl_cx = col_x + col_w * 0.5
    prev_r = QRectF(ctrl_cx - 66.0, ctrl_y - 15.0, 30.0, 30.0)
    play_r = QRectF(ctrl_cx - 17.0, ctrl_y - 17.0, 34.0, 34.0)
    next_r = QRectF(ctrl_cx + 36.0, ctrl_y - 15.0, 30.0, 30.0)
    for r, ico, act, pad in (
        (prev_r, "isle-backward-symbolic", "media_prev", 6.0),
        (play_r, "isle-pause-symbolic" if state.track_playing else "isle-play-symbolic", "media_play", 6.0),
        (next_r, "isle-forward-symbolic", "media_next", 6.0),
    ):
        if _hover_in(state, r):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.flat_hover_bg)
            painter.drawEllipse(r)
        draw_icon(painter, ico, r.adjusted(pad, pad, -pad, -pad), QColor(255, 255, 255))
        hits.append(HitZone(r, act, None))


def _paint_seekbar(painter: QPainter, rect: QRectF, state: NotchState, theme: Theme, hits: List[HitZone]) -> None:
    cy = rect.center().y()
    pos_txt = _fmt_mmss(state.track_pos)
    rem_txt = f"-{_fmt_mmss(max(0.0, state.track_dur - state.track_pos))}" if state.track_dur > 0 else "0:00"
    painter.save()
    painter.setFont(qfont(11.5, 500))
    painter.setPen(white_alpha(0.68))
    painter.drawText(QRectF(rect.left(), rect.top(), 36.0, rect.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, pos_txt)
    painter.drawText(QRectF(rect.right() - 40.0, rect.top(), 40.0, rect.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, rem_txt)
    x0 = rect.left() + 44.0
    x1 = rect.right() - 46.0
    tw = max(10.0, x1 - x0)
    track = QRectF(x0, cy - 2.0, tw, 4.0)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(theme.track_bg)
    painter.drawRoundedRect(track, 2.0, 2.0)
    frac = state.track_pos / state.track_dur if state.track_dur > 0 else 0.0
    frac = max(0.0, min(1.0, frac))
    fill_w = tw * frac
    if fill_w > 1.0:
        painter.setBrush(QColor(255, 255, 255))
        painter.drawRoundedRect(QRectF(x0, cy - 2.0, fill_w, 4.0), 2.0, 2.0)
    painter.restore()
    hits.append(HitZone(QRectF(x0 - 4, rect.top() - 4, tw + 8, rect.height() + 8), "media_seek", (x0, tw)))


def _paint_music_lyrics(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    """Exact 720px Lyrics split view matching screenshots."""
    cy = area.center().y()
    side_w = 248.0
    side_r = QRectF(area.left(), area.top(), side_w, area.height())

    # 64x64 cover + side title/artist/eq
    art_r = QRectF(side_r.left(), cy - 58.0, 64.0, 64.0)
    if state.track_art is not None and not state.track_art.isNull():
        _round_pixmap(painter, state.track_art, art_r, 12.0)
    else:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(white_alpha(0.12))
        painter.drawRoundedRect(art_r, 12.0, 12.0)
        draw_icon(painter, "isle-music", art_r.adjusted(18, 18, -18, -18), white_alpha(0.55))

    tx = art_r.right() + 12.0
    tw = max(40.0, side_r.right() - tx)
    painter.save()
    painter.setFont(qfont(15.0, 700))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(QRectF(tx, art_r.top() + 6.0, tw, 20.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, state.track_title or "Nothing playing", tw))
    painter.setFont(qfont(12.0, 400))
    painter.setPen(white_alpha(0.72))
    painter.drawText(QRectF(tx, art_r.top() + 26.0, tw, 16.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, state.track_artist or "", tw))
    painter.restore()
    paint_equalizer(painter, tx, art_r.top() + 52.0, 11.0, state.eq_levels, state.track_playing)

    # Seekbar inside left column
    _paint_seekbar(painter, QRectF(side_r.left(), cy + 16.0, side_w, 16.0), state, theme, hits)

    # Controls row
    ctrl_y = cy + 48.0
    lyr_r = QRectF(side_r.left(), ctrl_y - 15.0, 30.0, 30.0)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(ACCENT if _hover_in(state, lyr_r) else white_alpha(0.22))
    painter.drawEllipse(lyr_r)
    draw_icon(painter, "isle-lyrics-fill", lyr_r.adjusted(6, 6, -6, -6), QColor(255, 255, 255))
    hits.append(HitZone(lyr_r, "toggle_lyrics", None))

    cx = side_r.center().x() + 10.0
    for r, ico, act in (
        (QRectF(cx - 46.0, ctrl_y - 15.0, 30.0, 30.0), "isle-backward-symbolic", "media_prev"),
        (QRectF(cx - 17.0, ctrl_y - 17.0, 34.0, 34.0), "isle-pause-symbolic" if state.track_playing else "isle-play-symbolic", "media_play"),
        (QRectF(cx + 16.0, ctrl_y - 15.0, 30.0, 30.0), "isle-forward-symbolic", "media_next"),
    ):
        if _hover_in(state, r):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.flat_hover_bg)
            painter.drawEllipse(r)
        draw_icon(painter, ico, r.adjusted(6, 6, -6, -6), QColor(255, 255, 255))
        hits.append(HitZone(r, act, None))

    # Right lyrics pane
    lx = side_r.right() + 26.0
    lw = max(80.0, area.right() - lx)
    pane = QRectF(lx, area.top() + 8.0, lw, area.height() - 12.0)
    if not state.lyrics_lines:
        painter.save()
        painter.setFont(qfont(14.0, 600))
        painter.setPen(white_alpha(0.75))
        painter.drawText(pane.adjusted(0, -10, 0, -10), Qt.AlignmentFlag.AlignCenter, "No synced lyrics")
        painter.setFont(qfont(12.0, 400))
        painter.setPen(white_alpha(0.50))
        painter.drawText(pane.adjusted(0, 14, 0, 14), Qt.AlignmentFlag.AlignCenter, "Play a track to load lyrics automatically")
        painter.restore()
        return

    # Find active lyric line
    active_idx = 0
    for i, (ts, _txt) in enumerate(state.lyrics_lines):
        if ts <= state.track_pos + 0.15:
            active_idx = i
        else:
            break

    painter.save()
    painter.setClipRect(pane)
    row_h = 28.0
    anchor_y = pane.top() + pane.height() * 0.44
    for i in range(max(0, active_idx - 2), min(len(state.lyrics_lines), active_idx + 3)):
        dist = i - active_idx
        y = anchor_y + dist * row_h
        _, line = state.lyrics_lines[i]
        if dist == 0:
            alpha = 1.0
            painter.setFont(qfont(18.0, 700))
        elif dist == -1:
            alpha = 0.34
            painter.setFont(qfont(15.5, 600))
        elif dist == 1:
            alpha = 0.62
            painter.setFont(qfont(16.0, 600))
        else:
            alpha = 0.25
            painter.setFont(qfont(14.5, 500))
        painter.setPen(white_alpha(alpha))
        painter.drawText(
            QRectF(lx, y - row_h * 0.5, lw, row_h),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            _elide(painter, line, lw),
        )
    painter.restore()


# ── Page 2: Notifications ────────────────────────────────────────────────────

def paint_notifications(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    top_y = area.top() + 4.0
    painter.save()
    painter.setFont(qfont(14.0, 600))
    painter.setPen(white_alpha(0.95 if not theme.is_glass else 0.85))
    painter.drawText(QRectF(area.left(), top_y, 180.0, 24.0), Qt.AlignmentFlag.AlignVCenter, "Notifications")
    painter.restore()

    # Right buttons: DND bell + Clear pill
    clear_r = QRectF(area.right() - 56.0, top_y, 56.0, 24.0)
    dnd_r = QRectF(clear_r.left() - 32.0, top_y, 24.0, 24.0)
    _draw_pill_btn(
        painter, clear_r, "Clear", theme, _hover_in(state, clear_r),
        alpha=1.0 if state.notifications else 0.45,
    )
    hits.append(HitZone(clear_r, "clear_notifs", None))

    dnd_bg = QColor(255, 255, 255) if (state.dnd_on and not theme.is_glass) else (ACCENT if state.dnd_on else None)
    dnd_fg = QColor(0, 0, 0) if state.dnd_on else QColor(255, 255, 255)
    _draw_pill_btn(painter, dnd_r, "", theme, _hover_in(state, dnd_r), bg=dnd_bg, fg=dnd_fg, icon="isle-bell-off" if state.dnd_on else "isle-bell")
    hits.append(HitZone(dnd_r, "toggle_dnd", None))

    y = top_y + 34.0
    if not state.notifications:
        painter.save()
        painter.setFont(qfont(14.0, 600))
        painter.setPen(white_alpha(0.65))
        painter.drawText(QRectF(area.left(), y, area.width(), area.bottom() - y - 10), Qt.AlignmentFlag.AlignCenter, "All caught up")
        painter.restore()
        return

    for idx, n in enumerate(state.notifications[:2]):
        card_r = QRectF(area.left(), y, area.width(), 48.0)
        hov = _hover_in(state, card_r)
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme.row_hover_bg if hov else theme.row_bg)
        painter.drawRoundedRect(card_r, 12.0, 12.0)

        ico_r = QRectF(card_r.left() + 10.0, card_r.center().y() - 10.0, 20.0, 20.0)
        painter.setBrush(color_alpha(ACCENT, 0.25))
        painter.drawRoundedRect(ico_r, 6.0, 6.0)
        draw_icon(painter, "isle-info-symbolic", ico_r.adjusted(4, 4, -4, -4), QColor(255, 255, 255))

        tx = ico_r.right() + 10.0
        tw = card_r.right() - tx - 52.0
        painter.setFont(qfont(13.0, 600))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(QRectF(tx, card_r.top() + 6.0, tw, 18.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, str(n.get("title", "")), tw))
        painter.setFont(qfont(12.5, 400))
        painter.setPen(white_alpha(theme.subtitle_alpha))
        painter.drawText(QRectF(tx, card_r.top() + 24.0, tw, 18.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, str(n.get("body", "")), tw))

        if hov:
            xr = QRectF(card_r.right() - 28.0, card_r.center().y() - 9.0, 18.0, 18.0)
            painter.setBrush(theme.control_hover_bg)
            painter.drawEllipse(xr)
            draw_icon(painter, "isle-close-symbolic", xr.adjusted(4, 4, -4, -4), QColor(255, 255, 255))
            hits.append(HitZone(xr, "dismiss_notif", idx))
        else:
            painter.setFont(qfont(11.5, 400))
            painter.setPen(white_alpha(0.48))
            painter.drawText(QRectF(card_r.right() - 48.0, card_r.top() + 6.0, 38.0, 18.0), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(n.get("age", "now")))
        painter.restore()
        y += 54.0


# ── Page 3: Timer / Focus ────────────────────────────────────────────────────

def paint_timer(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    cy = area.center().y()
    ring_col = theme.timer_accent if state.timer_phase == "Focus" else GREEN
    ring_r = QRectF(area.left(), cy - 52.0, 104.0, 104.0)

    # Ring track & progress arc
    painter.save()
    arc_r = ring_r.adjusted(3.5, 3.5, -3.5, -3.5)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(white_alpha(0.16), 5.0))
    painter.drawEllipse(arc_r)

    frac = state.timer_remaining / max(1.0, float(state.timer_duration))
    painter.setPen(QPen(ring_col, 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    span = -int(round(max(0.0, min(1.0, frac)) * 360.0 * 16.0))
    painter.drawArc(arc_r, 90 * 16, span)

    # Moving dot at top/tip of arc
    ang = math.radians(90.0 - frac * 360.0)
    dx = arc_r.center().x() + math.cos(ang) * (arc_r.width() * 0.5)
    dy = arc_r.center().y() - math.sin(ang) * (arc_r.height() * 0.5)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(ring_col)
    painter.drawEllipse(QPointF(dx, dy), 3.2, 3.2)

    painter.setFont(qfont(24.0, 600, -0.25))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(ring_r.adjusted(0, -10, 0, -10), Qt.AlignmentFlag.AlignCenter, _fmt_mmss(state.timer_remaining))
    painter.setFont(qfont(12.0, 500))
    painter.setPen(white_alpha(theme.subtitle_alpha))
    painter.drawText(ring_r.adjusted(0, 20, 0, 20), Qt.AlignmentFlag.AlignCenter, state.timer_phase)
    painter.restore()

    # Middle column: Work / Break steppers (matching screenshot!)
    mid_x = area.left() + 170.0
    pill_w = 186.0
    for row_i, (label, val, minus_act, plus_act) in enumerate((
        ("Work", state.work_mins, "work_minus", "work_plus"),
        ("Break", state.break_mins, "break_minus", "break_plus"),
    )):
        ry = cy - 34.0 + row_i * 38.0
        pr = QRectF(mid_x, ry, pill_w, 30.0)
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme.row_bg)
        painter.drawRoundedRect(pr, 15.0, 15.0)
        painter.setFont(qfont(12.0, 500))
        painter.setPen(white_alpha(theme.subtitle_alpha))
        painter.drawText(QRectF(pr.left() + 14.0, pr.top(), 60.0, 30.0), Qt.AlignmentFlag.AlignVCenter, label)
        painter.setFont(qfont(15.0, 600))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(QRectF(pr.left() + 68.0, pr.top(), 46.0, 30.0), Qt.AlignmentFlag.AlignCenter, str(val))
        painter.restore()

        mr = QRectF(pr.right() - 56.0, ry + 3.0, 24.0, 24.0)
        plr = QRectF(pr.right() - 28.0, ry + 3.0, 24.0, 24.0)
        for br, ico, act in ((mr, "isle-minus-symbolic", minus_act), (plr, "isle-plus-symbolic", plus_act)):
            if _hover_in(state, br):
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(theme.control_hover_bg)
                painter.drawEllipse(br)
            draw_icon(painter, ico, br.adjusted(6, 6, -6, -6), white_alpha(0.75))
            hits.append(HitZone(br, act, None))

    # Right action buttons: Reset + Start/Pause
    reset_r = QRectF(area.right() - 128.0, cy - 17.0, 34.0, 34.0)
    play_r = QRectF(area.right() - 86.0, cy - 17.0, 86.0, 34.0)
    _draw_pill_btn(painter, reset_r, "", theme, _hover_in(state, reset_r), icon="isle-reset")
    hits.append(HitZone(reset_r, "timer_reset", None))

    play_label = "Pause" if state.timer_running else "Start"
    play_ico = "isle-pause-symbolic" if state.timer_running else "isle-play-symbolic"
    if state.timer_running:
        _draw_pill_btn(painter, play_r, play_label, theme, _hover_in(state, play_r), icon=play_ico, font_size=13.5)
    else:
        _draw_pill_btn(painter, play_r, play_label, theme, _hover_in(state, play_r), bg=ring_col, fg=QColor(0, 0, 0), icon=play_ico, font_size=13.5)
    hits.append(HitZone(play_r, "timer_toggle", None))


# ── Page 4: Reminders ────────────────────────────────────────────────────────

def paint_reminders(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    top_y = area.top() + 4.0
    accent = theme.timer_accent if theme.is_glass else ORANGE
    painter.save()
    painter.setFont(qfont(14.0, 600))
    painter.setPen(accent)
    painter.drawText(QRectF(area.left(), top_y, 160.0, 24.0), Qt.AlignmentFlag.AlignVCenter, "Reminders")
    painter.restore()

    plus_r = QRectF(area.right() - 25.0, top_y, 25.0, 25.0)
    _draw_pill_btn(painter, plus_r, "", theme, _hover_in(state, plus_r), icon="isle-plus-symbolic")
    hits.append(HitZone(plus_r, "add_reminder", None))

    painter.save()
    painter.setFont(qfont(14.0, 600))
    painter.setPen(accent)
    cnt = str(len(state.reminders))
    painter.drawText(QRectF(plus_r.left() - 40.0, top_y, 30.0, 25.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, cnt)
    painter.restore()

    y = top_y + 32.0
    for idx, task in enumerate(state.reminders[:3]):
        row_r = QRectF(area.left(), y, area.width(), 28.0)
        hov = _hover_in(state, row_r)
        tid = int(task.get("id", idx))
        ticked = tid in state.ticking_ids

        ring_r = QRectF(row_r.left(), row_r.center().y() - 9.0, 18.0, 18.0)
        painter.save()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(accent if ticked else white_alpha(0.60 if hov else 0.35), 1.5))
        painter.drawEllipse(ring_r)
        if ticked:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(accent)
            painter.drawEllipse(ring_r.adjusted(4, 4, -4, -4))

        tx = ring_r.right() + 10.0
        tw = row_r.width() - 56.0
        painter.setFont(qfont(13.0, 400))
        painter.setPen(white_alpha(0.42 if ticked else 0.96))
        title = str(task.get("title", "Task"))
        painter.drawText(QRectF(tx, row_r.top(), tw, 28.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, title, tw))

        # Bottom hairline separator
        painter.setPen(QPen(theme.sep_color, 1.0))
        painter.drawLine(QPointF(tx, row_r.bottom()), QPointF(row_r.right(), row_r.bottom()))
        painter.restore()

        hits.append(HitZone(ring_r.adjusted(-4, -4, 4, 4), "toggle_reminder", tid))
        if hov:
            xr = QRectF(row_r.right() - 18.0, row_r.center().y() - 8.0, 16.0, 16.0)
            draw_icon(painter, "isle-close-symbolic", xr.adjusted(3, 3, -3, -3), white_alpha(0.65))
            hits.append(HitZone(xr, "delete_reminder", tid))
        y += 30.0

    # Inline "New reminder" ghost row
    nr = QRectF(area.left(), y, area.width(), 28.0)
    painter.save()
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(white_alpha(0.20), 1.5))
    painter.drawEllipse(QRectF(nr.left(), nr.center().y() - 9.0, 18.0, 18.0))
    painter.setFont(qfont(13.0, 400))
    painter.setPen(white_alpha(0.45))
    painter.drawText(QRectF(nr.left() + 28.0, nr.top(), nr.width() - 32.0, 28.0), Qt.AlignmentFlag.AlignVCenter, "New reminder")
    painter.restore()
    hits.append(HitZone(nr, "add_reminder", None))


# ── Page 5: Shelf (Clipboard & Files) ────────────────────────────────────────

def paint_shelf(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    top_y = area.top() + 2.0
    # Segmented toggle: Clipboard | Files
    seg_r = QRectF(area.left(), top_y, 138.0, 26.0)
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(BLACK_ROW if not theme.is_glass else white_alpha(0.08))
    painter.drawRoundedRect(seg_r, 13.0, 13.0)
    painter.restore()
    for i, (sid, lbl) in enumerate((("clipboard", "Clipboard"), ("files", "Files"))):
        sr = QRectF(seg_r.left() + 3.0 + i * 66.0, seg_r.top() + 3.0, 66.0, 20.0)
        act = state.shelf_tab == sid
        if act:
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            grad = QLinearGradient(QPointF(0, sr.top()), QPointF(0, sr.bottom()))
            grad.setColorAt(0.0, BLACK_CHIP_TOP if not theme.is_glass else white_alpha(0.24))
            grad.setColorAt(1.0, BLACK_CHIP_BOT if not theme.is_glass else white_alpha(0.18))
            painter.setBrush(grad)
            painter.drawRoundedRect(sr, 10.0, 10.0)
            painter.restore()
        painter.save()
        painter.setFont(qfont(11.5, 600))
        painter.setPen(white_alpha(1.0 if act else 0.62))
        painter.drawText(sr, Qt.AlignmentFlag.AlignCenter, lbl)
        painter.restore()
        hits.append(HitZone(sr, "shelf_tab", sid))

    cy = top_y + 38.0
    if state.shelf_tab == "clipboard":
        trash_r = QRectF(area.right() - 26.0, top_y, 26.0, 26.0)
        _draw_pill_btn(painter, trash_r, "", theme, _hover_in(state, trash_r), icon="isle-trash")
        hits.append(HitZone(trash_r, "clear_clipboard", None))

        if not state.clipboard_items:
            painter.save()
            painter.setFont(qfont(13.0, 500))
            painter.setPen(white_alpha(0.55))
            painter.drawText(QRectF(area.left(), cy, area.width(), 96.0), Qt.AlignmentFlag.AlignCenter, "Copy text or a link to save it here")
            painter.restore()
            return

        cw = 136.0
        for idx, item in enumerate(state.clipboard_items[:3]):
            cr = QRectF(area.left() + idx * (cw + 10.0), cy, cw, 98.0)
            hov = _hover_in(state, cr)
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.row_hover_bg if hov else theme.row_bg)
            painter.drawRoundedRect(cr, 12.0, 12.0)
            painter.setFont(qfont(11.0, 500))
            painter.setPen(white_alpha(0.55))
            painter.drawText(QRectF(cr.left() + 10.0, cr.top() + 8.0, cr.width() - 20.0, 14.0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, str(item.get("age", "now")))
            painter.setFont(qfont(12.0, 500))
            painter.setPen(white_alpha(0.95))
            painter.drawText(
                QRectF(cr.left() + 10.0, cr.top() + 28.0, cr.width() - 20.0, 62.0),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
                str(item.get("text", ""))[:120],
            )
            painter.restore()
            hits.append(HitZone(cr, "paste_clip", idx))
    else:
        # Files drop zone
        zone = QRectF(area.left(), cy, area.width(), 98.0)
        if not state.shelf_files:
            painter.save()
            pen = QPen(white_alpha(0.24), 1.2, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(white_alpha(0.03))
            painter.drawRoundedRect(zone, 16.0, 16.0)
            painter.setFont(qfont(13.0, 500))
            painter.setPen(white_alpha(0.65))
            painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, "Drop files here to keep them handy")
            painter.restore()
        else:
            for idx, f in enumerate(state.shelf_files[:5]):
                tx = area.left() + idx * 90.0
                tr = QRectF(tx, cy, 82.0, 96.0)
                if _hover_in(state, tr):
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(white_alpha(0.09))
                    painter.drawRoundedRect(tr, 14.0, 14.0)
                fr = QRectF(tr.center().x() - 26.0, tr.top() + 8.0, 52.0, 52.0)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(white_alpha(0.12))
                painter.drawRoundedRect(fr, 12.0, 12.0)
                draw_icon(painter, "isle-file", fr.adjusted(12, 12, -12, -12), QColor(255, 255, 255))
                painter.save()
                painter.setFont(qfont(11.0, 400))
                painter.setPen(white_alpha(0.90))
                painter.drawText(QRectF(tr.left() + 4.0, fr.bottom() + 6.0, tr.width() - 8.0, 26.0), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, _elide(painter, str(f.get("name", "file")), tr.width() - 8.0))
                painter.restore()
                hits.append(HitZone(tr, "open_file", idx))


# ── Page 6: Calendar ─────────────────────────────────────────────────────────

def paint_calendar(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    y0 = area.top() + 6.0
    col_w = 196.0
    today = datetime.date.today()

    # Left: Month grid
    mname = pycal.month_name[state.cal_month].upper()
    painter.save()
    painter.setFont(qfont(12.0, 700))
    painter.setPen(RED if not theme.is_glass else RED_SOFT)
    mw = painter.fontMetrics().horizontalAdvance(mname)
    painter.drawText(QRectF(area.left() + 6.0, y0, mw + 2.0, 18.0), Qt.AlignmentFlag.AlignVCenter, mname)
    painter.setFont(qfont(12.0, 600))
    painter.setPen(white_alpha(0.55))
    painter.drawText(QRectF(area.left() + 12.0 + mw, y0, 44.0, 18.0), Qt.AlignmentFlag.AlignVCenter, str(state.cal_year))
    painter.restore()

    prev_r = QRectF(area.left() + col_w - 42.0, y0, 18.0, 18.0)
    next_r = QRectF(area.left() + col_w - 20.0, y0, 18.0, 18.0)
    draw_icon(painter, "isle-chevron-left-symbolic", prev_r.adjusted(3, 3, -3, -3), white_alpha(0.75))
    draw_icon(painter, "isle-chevron-right-symbolic", next_r.adjusted(3, 3, -3, -3), white_alpha(0.75))
    hits.append(HitZone(prev_r, "cal_prev", None))
    hits.append(HitZone(next_r, "cal_next", None))

    cell = 28.0
    wy = y0 + 22.0
    painter.save()
    painter.setFont(qfont(10.0, 600))
    painter.setPen(white_alpha(0.55))
    for i, d in enumerate(("S", "M", "T", "W", "T", "F", "S")):
        painter.drawText(QRectF(area.left() + i * cell, wy, cell, 14.0), Qt.AlignmentFlag.AlignCenter, d)
    painter.restore()

    cal = pycal.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(state.cal_year, state.cal_month)
    row_h = min(19.0, 96.0 / max(1, len(weeks)))
    gy = wy + 16.0
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk):
            if day == 0:
                continue
            dt = datetime.date(state.cal_year, state.cal_month, day)
            cr = QRectF(area.left() + di * cell, gy + wi * row_h, cell, row_h)
            circ = QRectF(cr.center().x() - 9.0, cr.center().y() - 9.0, 18.0, 18.0)
            is_today = dt == today
            is_sel = dt == state.cal_selected
            painter.save()
            if is_today:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(RED)
                painter.drawEllipse(circ)
            elif is_sel or _hover_in(state, cr):
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(white_alpha(0.22 if is_sel else 0.12))
                painter.drawEllipse(circ)
            painter.setFont(qfont(10.5, 700 if is_today else 500))
            painter.setPen(QColor(255, 255, 255) if (is_today or is_sel) else white_alpha(0.88))
            painter.drawText(circ, Qt.AlignmentFlag.AlignCenter, str(day))
            painter.restore()
            hits.append(HitZone(cr, "cal_select", dt))

    # Right: Agenda
    ax = area.left() + col_w + 22.0
    aw = max(120.0, area.right() - ax)
    painter.save()
    painter.setFont(qfont(14.0, 600))
    painter.setPen(QColor(255, 255, 255))
    heading = f"Today, {today.day} {today.strftime('%B')}" if state.cal_selected == today else state.cal_selected.strftime("%a, %d %B")
    painter.drawText(QRectF(ax, y0, aw - 28.0, 20.0), Qt.AlignmentFlag.AlignVCenter, heading)
    painter.restore()
    draw_icon(painter, "isle-globe", QRectF(area.right() - 18.0, y0 + 2.0, 16.0, 16.0), white_alpha(0.65))

    # Add event pill
    add_r = QRectF(ax, y0 + 26.0, aw, 28.0)
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(theme.row_bg)
    painter.drawRoundedRect(add_r, 14.0, 14.0)
    draw_icon(painter, "isle-plus-symbolic", QRectF(add_r.left() + 10.0, add_r.center().y() - 6.0, 12.0, 12.0), white_alpha(0.55))
    painter.setFont(qfont(12.0, 400))
    painter.setPen(white_alpha(0.48))
    painter.drawText(QRectF(add_r.left() + 28.0, add_r.top(), aw - 36.0, 28.0), Qt.AlignmentFlag.AlignVCenter, "Add event · e.g. Dinner 20:00")
    painter.restore()
    hits.append(HitZone(add_r, "add_reminder", None))

    ey = y0 + 62.0
    events = state.cal_events or [
        {"title": t.get("title", "Focus task"), "time": t.get("due_time", "") or "Today"}
        for t in state.reminders[:2]
    ]
    if not events:
        painter.save()
        painter.setFont(qfont(12.5, 500))
        painter.setPen(white_alpha(0.50))
        painter.drawText(QRectF(ax, ey, aw, 42.0), Qt.AlignmentFlag.AlignCenter, "No events scheduled")
        painter.restore()
    else:
        for ev in events[:2]:
            er = QRectF(ax, ey, aw, 28.0)
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.row_bg)
            painter.drawRoundedRect(er, 8.0, 8.0)
            painter.setBrush(ORANGE)
            painter.drawEllipse(QPointF(er.left() + 12.0, er.center().y()), 3.0, 3.0)
            painter.setFont(qfont(12.5, 600))
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(QRectF(er.left() + 22.0, er.top(), aw - 84.0, 28.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, str(ev.get("title", "")), aw - 84.0))
            painter.setFont(qfont(11.5, 400))
            painter.setPen(white_alpha(0.62))
            painter.drawText(QRectF(er.right() - 62.0, er.top(), 54.0, 28.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, str(ev.get("time", "")))
            painter.restore()
            ey += 34.0


# ── Page 7: Apps / Screen Time ───────────────────────────────────────────────

def paint_apps(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    top_y = area.top() + 4.0
    painter.save()
    painter.setFont(qfont(13.0, 600))
    painter.setPen(white_alpha(0.75))
    painter.drawText(QRectF(area.left(), top_y, 120.0, 24.0), Qt.AlignmentFlag.AlignVCenter, "App Usage")
    painter.restore()

    # Segmented control: Today | 7 days | 30 days
    seg_w = 204.0
    seg_r = QRectF(area.right() - seg_w, top_y, seg_w, 24.0)
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(BLACK_ROW if not theme.is_glass else white_alpha(0.08))
    painter.drawRoundedRect(seg_r, 12.0, 12.0)
    painter.restore()
    sw = (seg_w - 4.0) / 3.0
    for i, (rid, lbl) in enumerate((("today", "Today"), ("7d", "7 days"), ("30d", "30 days"))):
        sr = QRectF(seg_r.left() + 2.0 + i * sw, seg_r.top() + 2.0, sw, 20.0)
        act = state.apps_range == rid
        if act:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(white_alpha(0.22))
            painter.drawRoundedRect(sr, 10.0, 10.0)
        painter.save()
        painter.setFont(qfont(11.5, 600))
        painter.setPen(white_alpha(1.0 if act else 0.62))
        painter.drawText(sr, Qt.AlignmentFlag.AlignCenter, lbl)
        painter.restore()
        hits.append(HitZone(sr, "apps_range", rid))

    # Total label left of segmented control
    painter.save()
    painter.setFont(qfont(11.0, 400))
    painter.setPen(white_alpha(0.55))
    tot_str = f"{_fmt_duration(state.apps_total_secs)} today" if state.apps_range == "today" else _fmt_duration(state.apps_total_secs)
    painter.drawText(QRectF(seg_r.left() - 108.0, top_y, 98.0, 24.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, tot_str)
    painter.restore()

    y = top_y + 36.0
    if not state.apps_usage:
        painter.save()
        painter.setFont(qfont(13.0, 500))
        painter.setPen(white_alpha(0.55))
        painter.drawText(QRectF(area.left(), y, area.width(), 96.0), Qt.AlignmentFlag.AlignCenter, "No app usage tracked yet")
        painter.restore()
        return

    max_secs = max(1.0, float(state.apps_usage[0].get("seconds", 1.0)))
    rank_alphas = (1.0, 0.78, 0.60, 0.45)
    for idx, app in enumerate(state.apps_usage[:4]):
        rr = QRectF(area.left(), y, area.width(), 22.0)
        name = str(app.get("name", "App"))
        secs = float(app.get("seconds", 0.0))
        painter.save()
        # Real app icon pixmap with rounded initial fallback
        ico_r = QRectF(rr.left(), rr.center().y() - 8.5, 17.0, 17.0)
        pm = app.get("pixmap")
        if isinstance(pm, QPixmap) and not pm.isNull():
            _round_pixmap(painter, pm, ico_r, 4.0)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(white_alpha(0.18))
            painter.drawRoundedRect(ico_r, 4.0, 4.0)
            painter.setFont(qfont(9.5, 700))
            painter.setPen(white_alpha(0.9))
            painter.drawText(ico_r, Qt.AlignmentFlag.AlignCenter, (name[:1] or "A").upper())
        painter.setFont(qfont(12.5, 400))
        painter.setPen(white_alpha(0.92))
        painter.drawText(QRectF(rr.left() + 24.0, rr.top(), 200.0, 22.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, name, 200.0))

        bar_x = rr.right() - 186.0
        bar_w = 126.0
        painter.setBrush(white_alpha(0.14))
        painter.drawRoundedRect(QRectF(bar_x, rr.center().y() - 2.0, bar_w, 4.0), 2.0, 2.0)
        fw = max(4.0, bar_w * (secs / max_secs))
        painter.setBrush(white_alpha(rank_alphas[min(idx, 3)]))
        painter.drawRoundedRect(QRectF(bar_x, rr.center().y() - 2.0, fw, 4.0), 2.0, 2.0)

        painter.setFont(qfont(12.0, 400))
        painter.setPen(white_alpha(0.68))
        painter.drawText(QRectF(rr.right() - 52.0, rr.top(), 52.0, 22.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, _fmt_duration(secs))
        painter.restore()
        y += 26.0


# ── Page 8: Devices / Battery ────────────────────────────────────────────────

def paint_devices(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    y = area.top() + 6.0
    devs = list(state.devices)
    if not devs and state.battery_present:
        devs = [{
            "name": "This PC Battery",
            "status": "Charging" if state.battery_charging else ("Low battery" if state.battery_pct <= 20 else "On battery"),
            "level": state.battery_pct,
            "charging": state.battery_charging,
            "icon": "isle-bolt" if state.battery_charging else "isle-battery-symbolic",
        }]
    if not devs:
        painter.save()
        painter.setFont(qfont(13.0, 500))
        painter.setPen(white_alpha(0.55))
        painter.drawText(area, Qt.AlignmentFlag.AlignCenter, "No Bluetooth or battery devices found")
        painter.restore()
        return

    for d in devs[:3]:
        cr = QRectF(area.left(), y, area.width(), 44.0)
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme.row_bg)
        painter.drawRoundedRect(cr, 12.0, 12.0)

        tile = QRectF(cr.left() + 10.0, cr.center().y() - 15.0, 30.0, 30.0)
        painter.setBrush(white_alpha(0.14))
        painter.drawRoundedRect(tile, 8.0, 8.0)
        draw_icon(painter, str(d.get("icon", "isle-headphones-symbolic")), tile.adjusted(7, 7, -7, -7), QColor(255, 255, 255))

        tx = tile.right() + 12.0
        lvl = int(d.get("level", 100))
        low = lvl <= 20 and not d.get("charging", False)
        painter.setFont(qfont(13.5, 600))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(QRectF(tx, cr.top() + 5.0, 260.0, 18.0), Qt.AlignmentFlag.AlignVCenter, str(d.get("name", "Device")))

        dot_col = RED if low else GREEN
        painter.setBrush(dot_col)
        painter.drawEllipse(QPointF(tx + 3.0, cr.top() + 31.0), 3.0, 3.0)
        painter.setFont(qfont(11.5, 400))
        painter.setPen(RED_SOFT if low else white_alpha(theme.subtitle_alpha))
        painter.drawText(QRectF(tx + 11.0, cr.top() + 23.0, 220.0, 16.0), Qt.AlignmentFlag.AlignVCenter, str(d.get("status", "Connected")))

        paint_battery(painter, cr.right() - 88.0, cr.center().y(), lvl, bool(d.get("charging", False)), theme.fill)
        painter.setFont(qfont(12.5, 600))
        painter.setPen(white_alpha(0.95))
        painter.drawText(QRectF(cr.right() - 50.0, cr.top(), 38.0, 44.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{lvl}%")
        painter.restore()
        y += 49.0


# ── Page 9: Weather ──────────────────────────────────────────────────────────

def _draw_weather_glyph(painter: QPainter, kind: str, cx: float, cy: float, size: float, color: QColor) -> None:
    """Minimal crisp monochrome weather icon drawn in QPainter."""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    r = size * 0.28
    pen = QPen(color, max(1.4, size * 0.075), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    if kind == "sun":
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(cx, cy), r, r)
        for i in range(8):
            a = i * math.pi * 0.25
            painter.drawLine(
                QPointF(cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45),
                QPointF(cx + math.cos(a) * r * 1.95, cy + math.sin(a) * r * 1.95),
            )
    elif kind == "partly":
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(cx - r * 0.55, cy - r * 0.5), r * 0.72, r * 0.72)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(cx - r * 1.1, cy - r * 0.15, r * 2.4, r * 1.15), r * 0.55, r * 0.55)
    elif kind in ("rain", "storm"):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(cx - r * 1.25, cy - r * 0.9, r * 2.5, r * 1.15), r * 0.55, r * 0.55)
        painter.setPen(pen)
        col = ACCENT if kind == "rain" else ORANGE
        painter.setPen(QPen(col, max(1.4, size * 0.07), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for ox in (-0.55, 0.0, 0.55):
            painter.drawLine(QPointF(cx + ox * r, cy + r * 0.55), QPointF(cx + (ox - 0.18) * r, cy + r * 1.15))
    elif kind == "snow":
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(cx - r * 1.25, cy - r * 0.9, r * 2.5, r * 1.15), r * 0.55, r * 0.55)
        for ox in (-0.55, 0.0, 0.55):
            painter.drawEllipse(QPointF(cx + ox * r, cy + r * 0.85), r * 0.18, r * 0.18)
    else:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(cx - r * 1.3, cy - r * 0.45, r * 2.6, r * 1.15), r * 0.55, r * 0.55)
        painter.drawEllipse(QPointF(cx - r * 0.25, cy - r * 0.45), r * 0.72, r * 0.72)
    painter.restore()


def paint_weather(
    painter: QPainter,
    area: QRectF,
    state: NotchState,
    theme: Theme,
    hits: List[HitZone],
) -> None:
    cy = area.center().y()
    # Location permission / empty prompt
    if not state.weather_enabled and not state.weather_loading:
        painter.save()
        _draw_weather_glyph(painter, "partly", area.center().x(), area.top() + 34.0, 38.0, white_alpha(0.85))
        painter.setFont(qfont(14.0, 600))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(QRectF(area.left(), area.top() + 58.0, area.width(), 20.0), Qt.AlignmentFlag.AlignCenter, "Enable live weather for your location")
        painter.setFont(qfont(12.0, 400))
        painter.setPen(white_alpha(theme.hint_alpha))
        sub = state.weather_error or "Allow location access or pick a city manually"
        painter.drawText(QRectF(area.left(), area.top() + 78.0, area.width(), 18.0), Qt.AlignmentFlag.AlignCenter, sub)
        painter.restore()

        allow_r = QRectF(area.center().x() - 146.0, area.top() + 104.0, 146.0, 28.0)
        city_r = QRectF(area.center().x() + 8.0, area.top() + 104.0, 134.0, 28.0)
        _draw_pill_btn(painter, allow_r, "Use My Location", theme, _hover_in(state, allow_r), bg=ACCENT, fg=QColor(0, 0, 0))
        _draw_pill_btn(painter, city_r, "Choose City…", theme, _hover_in(state, city_r))
        hits.append(HitZone(allow_r, "weather_allow_loc", None))
        hits.append(HitZone(city_r, "weather_set_city", None))
        return

    if state.weather_loading and state.weather_temp == "--°":
        painter.save()
        painter.setFont(qfont(13.5, 500))
        painter.setPen(white_alpha(0.75))
        painter.drawText(area, Qt.AlignmentFlag.AlignCenter, "Fetching current weather…")
        painter.restore()
        return

    # Left: Current weather hero
    _draw_weather_glyph(painter, state.weather_kind, area.left() + 30.0, cy - 8.0, 46.0, QColor(255, 255, 255))
    painter.save()
    painter.setFont(qfont(36.0, 600, -0.5))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(QRectF(area.left() + 66.0, cy - 38.0, 96.0, 42.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, state.weather_temp)

    painter.setFont(qfont(13.5, 600))
    painter.setPen(white_alpha(0.95))
    painter.drawText(QRectF(area.left() + 68.0, cy + 4.0, 180.0, 18.0), Qt.AlignmentFlag.AlignVCenter, _elide(painter, state.weather_city or "Current Location", 180.0))
    painter.setFont(qfont(11.5, 400))
    painter.setPen(white_alpha(theme.subtitle_alpha))
    painter.drawText(QRectF(area.left() + 68.0, cy + 22.0, 210.0, 16.0), Qt.AlignmentFlag.AlignVCenter, f"{state.weather_desc} · Feels {state.weather_feels}")
    painter.drawText(QRectF(area.left() + 68.0, cy + 38.0, 210.0, 16.0), Qt.AlignmentFlag.AlignVCenter, f"Humidity {state.weather_humidity} · Wind {state.weather_wind}")
    painter.restore()

    # Top-right actions: Change city + Refresh
    chg_r = QRectF(area.right() - 88.0, area.top() + 4.0, 88.0, 22.0)
    _draw_pill_btn(painter, chg_r, "Change City", theme, _hover_in(state, chg_r), font_size=10.5)
    hits.append(HitZone(chg_r, "weather_set_city", None))

    # Right: 5-hour forecast strip
    hourly = state.weather_hourly[:5]
    if hourly:
        strip_w = 270.0
        sx = area.right() - strip_w
        card_w = (strip_w - 16.0) / 5.0
        for i, h in enumerate(hourly):
            cr = QRectF(sx + i * (card_w + 4.0), cy - 18.0, card_w, 64.0)
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme.row_bg)
            painter.drawRoundedRect(cr, 10.0, 10.0)
            painter.setFont(qfont(10.0, 500))
            painter.setPen(white_alpha(0.58))
            painter.drawText(QRectF(cr.left(), cr.top() + 6.0, cr.width(), 14.0), Qt.AlignmentFlag.AlignCenter, str(h.get("time", "")))
            _draw_weather_glyph(painter, str(h.get("kind", "cloud")), cr.center().x(), cr.center().y() + 1.0, 18.0, white_alpha(0.92))
            painter.setFont(qfont(11.5, 600))
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(QRectF(cr.left(), cr.bottom() - 19.0, cr.width(), 15.0), Qt.AlignmentFlag.AlignCenter, str(h.get("temp", "")))
            painter.restore()
