"""
look.py — Exact Rust -> Python translation of isle's look.rs, lyrics.rs vivid_color,
win/paint.rs rim/sheen, win/battery.rs indicator, and win/text.rs typography table.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)

# ── Exact semantic palette from look.rs ──────────────────────────────────────
GREEN = QColor(0x30, 0xD1, 0x58)
RED = QColor(0xFF, 0x45, 0x3A)
ORANGE = QColor(0xFF, 0x9F, 0x0A)
BLUE_PRIMARY = QColor(0x16, 0x57, 0xA1)
BLUE_PRIMARY_HOVER = QColor(0x22, 0x6F, 0xC5)
ACCENT = QColor(0x4C, 0xC2, 0xFF)
VIOLET = QColor(0xBF, 0x5A, 0xF2)
RED_SOFT = QColor(0xFF, 0x69, 0x61)

BLACK_ROW = QColor(0x1C, 0x1C, 0x1E)
BLACK_CONTROL = QColor(0x2C, 0x2C, 0x2E)
BLACK_CONTROL_HOVER = QColor(0x3A, 0x3A, 0x3C)
BLACK_CHIP_TOP = QColor(0x4A, 0x4A, 0x4D)
BLACK_CHIP_BOT = QColor(0x3A, 0x3A, 0x3C)

SAMPLE_SIZE = 12
HUE_SLICES = 12
MIN_COLOR_WEIGHT = 1.5

_FONT_FAMILY_CACHE: Optional[str] = None
_MONO_FAMILY_CACHE: Optional[str] = None
_BUNDLED_FONTS_LOADED = False


def _load_bundled_fonts() -> None:
    global _BUNDLED_FONTS_LOADED
    if _BUNDLED_FONTS_LOADED:
        return
    _BUNDLED_FONTS_LOADED = True
    from pathlib import Path
    fonts_dir = Path(__file__).resolve().parents[3] / "assets" / "fonts"
    if fonts_dir.exists():
        for name in ("Inter-Regular.ttf", "Inter-Medium.ttf", "Inter-SemiBold.ttf", "Inter-Bold.ttf"):
            p = fonts_dir / name
            if p.exists():
                QFontDatabase.addApplicationFont(str(p))


def primary_font_family() -> str:
    global _FONT_FAMILY_CACHE
    if _FONT_FAMILY_CACHE is None:
        _load_bundled_fonts()
        fams = set(QFontDatabase.families())
        for candidate in ("Segoe UI Variable", "Segoe UI Variable Text", "Inter", "Segoe UI"):
            if candidate in fams:
                _FONT_FAMILY_CACHE = candidate
                break
        else:
            _FONT_FAMILY_CACHE = next(iter(fams), "Segoe UI")
    return _FONT_FAMILY_CACHE


def mono_font_family() -> str:
    global _MONO_FAMILY_CACHE
    if _MONO_FAMILY_CACHE is None:
        fams = set(QFontDatabase.families())
        for candidate in ("Cascadia Mono", "Consolas", "Courier New"):
            if candidate in fams:
                _MONO_FAMILY_CACHE = candidate
                break
        else:
            _MONO_FAMILY_CACHE = "Consolas"
    return _MONO_FAMILY_CACHE


def qfont(size_px: float, weight: int = 400, tracking: float = 0.0, mono: bool = False) -> QFont:
    f = QFont(mono_font_family() if mono else primary_font_family())
    f.setPixelSize(max(1, int(round(size_px))))
    # Map CSS 100..900 weight to Qt QFont.Weight
    if weight >= 700:
        f.setWeight(QFont.Weight.Bold)
    elif weight >= 600:
        f.setWeight(QFont.Weight.DemiBold)
    elif weight >= 500:
        f.setWeight(QFont.Weight.Medium)
    else:
        f.setWeight(QFont.Weight.Normal)
    if abs(tracking) > 0.01:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, tracking)
    return f


def white_alpha(a: float) -> QColor:
    return QColor(255, 255, 255, max(0, min(255, int(round(a * 255.0)))))


def color_alpha(c: QColor, a: float) -> QColor:
    return QColor(c.red(), c.green(), c.blue(), max(0, min(255, int(round(a * 255.0)))))


@dataclass(frozen=True)
class Theme:
    is_glass: bool = True
    glass_light: float = 0.20  # 0=dark glass, 1=crystal light glass

    @property
    def fill(self) -> QColor:
        if not self.is_glass:
            return QColor(0, 0, 0, 255)
        t = max(0.0, min(1.0, self.glass_light))
        # Rich dark translucent slate so it reads like frosted glass even without DWM acrylic
        r = int(round(16 + (34 - 16) * t))
        g = int(round(20 + (38 - 20) * t))
        b = int(round(22 + (42 - 22) * t))
        a = int(round(238 + (205 - 238) * t))
        return QColor(r, g, b, a)

    @property
    def rim_top_alpha(self) -> float:
        if not self.is_glass:
            return 0.10
        return 0.42 + (0.60 - 0.42) * self.glass_light

    @property
    def rim_bot_alpha(self) -> float:
        if not self.is_glass:
            return 0.04
        return 0.26 + (0.38 - 0.26) * self.glass_light

    @property
    def rim_glow(self) -> float:
        return 0.06 if self.is_glass else 0.0

    @property
    def tab_active_bg(self) -> QColor:
        return white_alpha(0.16 if self.is_glass else 0.09)

    @property
    def tab_hover_bg(self) -> QColor:
        return white_alpha(0.08 if self.is_glass else 0.05)

    @property
    def control_bg(self) -> QColor:
        return white_alpha(0.14) if self.is_glass else BLACK_CONTROL

    @property
    def control_hover_bg(self) -> QColor:
        return white_alpha(0.20) if self.is_glass else BLACK_CONTROL_HOVER

    @property
    def flat_hover_bg(self) -> QColor:
        return white_alpha(0.16 if self.is_glass else 0.10)

    @property
    def row_bg(self) -> QColor:
        return white_alpha(0.08 if self.is_glass else 0.055)

    @property
    def row_hover_bg(self) -> QColor:
        return white_alpha(0.12 if self.is_glass else 0.09)

    @property
    def subtitle_alpha(self) -> float:
        return 0.70 if self.is_glass else 0.55

    @property
    def hint_alpha(self) -> float:
        return 0.67 if self.is_glass else 0.50

    @property
    def track_bg(self) -> QColor:
        return white_alpha(0.24 if self.is_glass else 0.20)

    @property
    def timer_accent(self) -> QColor:
        return QColor(255, 255, 255) if self.is_glass else ORANGE

    @property
    def badge_ring(self) -> QColor:
        return QColor(0x16, 0x17, 0x1C) if self.is_glass else QColor(0, 0, 0)

    @property
    def sep_color(self) -> QColor:
        return white_alpha(0.16 if self.is_glass else 0.10)


def vivid_color(pixmap: QPixmap) -> QColor:
    """Exact 12x12 hue-slice dominant color extractor from lyrics.rs::vivid_color."""
    if pixmap.isNull():
        return QColor(36, 98, 78)
    img = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888).scaled(
        SAMPLE_SIZE,
        SAMPLE_SIZE,
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.FastTransformation,
    )
    weights = [0.0] * (HUE_SLICES + 1)
    sums = [[0.0, 0.0, 0.0] for _ in range(HUE_SLICES + 1)]

    w, h = img.width(), img.height()
    for y in range(h):
        for x in range(w):
            c = img.pixelColor(x, y)
            if c.alpha() < 128:
                continue
            r, g, b = float(c.red()), float(c.green()), float(c.blue())
            mx = max(r, g, b)
            mn = min(r, g, b)
            chroma = mx - mn
            if chroma > 24.0 and mx > 40.0:
                if mx == r:
                    hue = ((g - b) / chroma) % 6.0
                elif mx == g:
                    hue = (b - r) / chroma + 2.0
                else:
                    hue = (r - g) / chroma + 4.0
                idx = int(hue / 6.0 * HUE_SLICES) % HUE_SLICES
                wt = (chroma / 255.0) * (0.4 + 0.6 * (mx / 255.0))
            else:
                idx = HUE_SLICES
                wt = 0.05
            weights[idx] += wt
            sums[idx][0] += r * wt
            sums[idx][1] += g * wt
            sums[idx][2] += b * wt

    best_idx = 0
    best_sum = -1.0
    for i in range(HUE_SLICES):
        s = weights[(i - 1) % HUE_SLICES] + weights[i] + weights[(i + 1) % HUE_SLICES]
        if s > best_sum:
            best_sum = s
            best_idx = i

    if weights[best_idx] < MIN_COLOR_WEIGHT:
        best_idx = HUE_SLICES
    total = weights[best_idx]
    if total <= 1e-6:
        return QColor(36, 98, 78)
    avg = [sums[best_idx][0] / total, sums[best_idx][1] / total, sums[best_idx][2] / total]
    peak = max(1.0, max(avg))
    low = min(avg)
    sat = (peak - low) / peak
    brightness = 0.35 + 0.45 * min(sat * 2.0, 1.0)
    return QColor(
        int(max(0, min(255, round(avg[0] / peak * brightness * 255.0)))),
        int(max(0, min(255, round(avg[1] / peak * brightness * 255.0)))),
        int(max(0, min(255, round(avg[2] / peak * brightness * 255.0)))),
    )


def paint_rim(
    painter: QPainter,
    path: QPainterPath,
    rect: QRectF,
    theme: Theme,
    is_pill: bool,
    resting_glass: float = 0.0,
) -> None:
    """Exact paint::rim() from win/paint.rs — clipped crisp inner hairline + subtle glass glow."""
    if not theme.is_glass and not is_pill:
        return
    firm = 1.0 + 0.35 * resting_glass if (theme.is_glass and is_pill) else 1.0
    top_a = min(1.0, theme.rim_top_alpha * firm)
    bot_a = min(1.0, theme.rim_bot_alpha * firm)

    painter.save()
    painter.setClipPath(path)
    if not is_pill:
        # Skip y < 1 so top screen edge has no border in Notch mode
        painter.setClipRect(
            QRectF(rect.left() - 60.0, 1.0, rect.width() + 120.0, rect.bottom() + 4.0),
            Qt.ClipOperation.IntersectClip,
        )

    # Thick subtle inner glass glow
    if theme.rim_glow > 0.0:
        for sw in (10.0, 5.0):
            grad = QLinearGradient(QPointF(0, rect.top()), QPointF(0, rect.bottom()))
            grad.setColorAt(0.0, white_alpha(theme.rim_glow * top_a))
            grad.setColorAt(1.0, white_alpha(theme.rim_glow * bot_a))
            painter.setPen(QPen(grad, sw))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)

    # Crisp 1px inner hairline (stroke width 2 clipped to interior = 1px)
    grad = QLinearGradient(QPointF(0, rect.top()), QPointF(0, rect.bottom()))
    grad.setColorAt(0.0, white_alpha(top_a))
    grad.setColorAt(1.0, white_alpha(bot_a))
    painter.setPen(QPen(grad, 2.0))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(path)
    painter.restore()


def paint_equalizer(
    painter: QPainter,
    x: float,
    y_center: float,
    height: float,
    levels: list[float],
    playing: bool,
    color: Optional[QColor] = None,
) -> None:
    """Exact 4-bar equalizer (3px wide, 2px gap, rest heights [0.45, 1.0, 0.70, 0.35])."""
    bar_w = 3.0
    gap = 2.0
    alpha = 1.0 if playing else (110.0 / 255.0)
    base_col = color if color is not None else QColor(255, 255, 255)
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color_alpha(base_col, alpha))
    rest = (0.45, 1.0, 0.70, 0.35)
    for i in range(4):
        lvl = levels[i] if i < len(levels) else rest[i]
        bh = max(3.0, height * max(0.22, min(1.0, lvl)))
        bx = x + i * (bar_w + gap)
        by = y_center - bh * 0.5
        painter.drawRoundedRect(QRectF(bx, by, bar_w, bh), 1.5, 1.5)
    painter.restore()


def paint_battery(
    painter: QPainter,
    x: float,
    y_center: float,
    level: int,
    charging: bool,
    dark_bg: QColor,
    w: float = 30.0,
    h: float = 14.0,
) -> None:
    """Exact win/battery.rs indicator with inner fill & dual-tone inverted percentage."""
    lvl = max(0, min(100, int(level)))
    top = y_center - h * 0.5
    body = QRectF(x, top, w, h)
    outer_r = 0.3 * h
    inner = body.adjusted(1.5, 1.5, -1.5, -1.5)
    inner_r = max(1.0, outer_r - 1.5)

    if charging:
        fill_col = GREEN
    elif lvl <= 20:
        fill_col = RED
    else:
        fill_col = white_alpha(0.92)

    painter.save()
    # Outline
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(white_alpha(0.40), 1.5))
    painter.drawRoundedRect(body.adjusted(0.75, 0.75, -0.75, -0.75), outer_r, outer_r)

    # Positive nub
    nub_w = 0.1 * h
    nub_h = 0.38 * h
    nub_rect = QRectF(x + w + 1.0, y_center - nub_h * 0.5, nub_w, nub_h)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(fill_col if lvl >= 100 else white_alpha(0.40))
    painter.drawRoundedRect(nub_rect, nub_w * 0.5, nub_w * 0.5)

    # Level fill
    fill_w = inner.width() * (lvl / 100.0)
    fill_rect = QRectF(inner.left(), inner.top(), fill_w, inner.height())
    painter.setBrush(fill_col)
    if fill_w > 0.5:
        painter.save()
        clip_path = QPainterPath()
        clip_path.addRoundedRect(inner, inner_r, inner_r)
        painter.setClipPath(clip_path)
        painter.drawRect(fill_rect)
        painter.restore()

    # Optional crisp percentage text inverted over fill
    txt = f"{lvl}"
    painter.setFont(qfont(0.62 * h, 700))
    painter.setPen(white_alpha(0.95))
    painter.drawText(inner, Qt.AlignmentFlag.AlignCenter, txt)
    if fill_w > 0.5:
        painter.save()
        painter.setClipRect(fill_rect)
        painter.setPen(dark_bg)
        painter.drawText(inner, Qt.AlignmentFlag.AlignCenter, txt)
        painter.restore()

    painter.restore()
