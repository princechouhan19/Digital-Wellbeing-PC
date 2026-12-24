"""
shape.py — Exact Rust -> Python translation of isle's shape.rs & layout.rs dimensions.

Produces exact circular quarter-turn concave ear/shoulder notch silhouettes
and stadium pill silhouettes using cubic Bézier quarter-circle arcs (kappa = 0.55228475).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainterPath

# Exact quarter-circle cubic Bézier constant: 4 * (sqrt(2) - 1) / 3
KAPPA = 0.5522847498307936

# ── Exact dimensions from layout.rs (CSS px) ─────────────────────────────────
CLOSED_NOTCH_MIN_W = 140.0
CLOSED_NOTCH_H = 30.0
CLOSED_NOTCH_R = 10.0
CLOSED_NOTCH_SH = 7.0

CLOSED_PILL_MIN_W = 116.0
CLOSED_PILL_H = 28.0
CLOSED_PILL_R = 14.0
PILL_CLOSED_GAP = 3.0

ALERT_MIN_SONG_W = 300.0
ALERT_MIN_NOTIF_W = 290.0
ALERT_MAX_W = 400.0
ASKING_MAX_W = 560.0
ALERT_H = 50.0
ALERT_NOTCH_R = 18.0
ALERT_NOTCH_SH = 13.0
ALERT_PILL_R = 28.0
PILL_GAP = 8.0

OPEN_W = 640.0
LYRICS_W = 740.0
HEADER_H = 32.0
PILL_HEADER_TOP = 8.0
PAGE_H = 150.0
PAGE_INSET = 20.0
OPEN_R = 32.0
OPEN_SH = 22.0

OPEN_NOTCH_H = HEADER_H + PAGE_H + PAGE_INSET  # 202.0
OPEN_PILL_H = PILL_GAP + PILL_HEADER_TOP + HEADER_H + PAGE_H + PAGE_INSET  # 218.0


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


@dataclass(frozen=True)
class Outline:
    left: float
    right: float
    bottom: float
    radius: float
    shoulder: float = 0.0
    gap: Optional[float] = None  # None = Notch mode, float = Pill mode top gap

    @property
    def width(self) -> float:
        return max(0.0, self.right - self.left)

    @property
    def top(self) -> float:
        return 0.0 if self.gap is None else self.gap

    def body_rect(self) -> QRectF:
        return QRectF(self.left, self.top, self.width, max(0.0, self.bottom - self.top))

    def fitted(self) -> "Outline":
        w = max(0.0, self.right - self.left)
        if self.gap is None:
            h = max(self.bottom, 0.0)
            sh = clamp(self.shoulder, 0.0, h * 0.5)
            rad = clamp(self.radius, 0.0, min(max(h - sh, 0.0), w * 0.5))
            return Outline(self.left, self.right, h, rad, sh, None)
        gap = max(0.0, self.gap)
        h = max(self.bottom - gap, 0.0)
        most = min(h * 0.5, w * 0.5)
        rad = clamp(self.radius, 0.0, most)
        return Outline(self.left, self.right, gap + h, rad, 0.0, gap)

    def to_path(self) -> QPainterPath:
        """Build exact clockwise QPainterPath matching shape.rs::Outline::steps()."""
        o = self.fitted()
        l, r, b, rad, sh = o.left, o.right, o.bottom, o.radius, o.shoulder
        p = QPainterPath()

        if o.gap is None:
            # Docked Notch silhouette with concave circular quarter-turn ears
            p.moveTo(l - sh, 0.0)
            p.lineTo(r + sh, 0.0)
            if sh > 0.01:
                ksh = KAPPA * sh
                # Right concave ear: (r + sh, 0) -> (r, sh)
                p.cubicTo(r + sh - ksh, 0.0, r, sh - ksh, r, sh)
            p.lineTo(r, b - rad)
            if rad > 0.01:
                kr = KAPPA * rad
                # Bottom-right convex corner: (r, b - rad) -> (r - rad, b)
                p.cubicTo(r, b - rad + kr, r - rad + kr, b, r - rad, b)
            p.lineTo(l + rad, b)
            if rad > 0.01:
                kr = KAPPA * rad
                # Bottom-left convex corner: (l + rad, b) -> (l, b - rad)
                p.cubicTo(l + rad - kr, b, l, b - rad + kr, l, b - rad)
            p.lineTo(l, sh)
            if sh > 0.01:
                ksh = KAPPA * sh
                # Left concave ear: (l, sh) -> (l - sh, 0)
                p.cubicTo(l, sh - ksh, l - sh + ksh, 0.0, l - sh, 0.0)
            p.closeSubpath()
        else:
            # Floating Pill silhouette
            top = o.gap
            crown = rad
            p.moveTo(l + crown, top)
            p.lineTo(r - crown, top)
            if crown > 0.01:
                kc = KAPPA * crown
                p.cubicTo(r - crown + kc, top, r, top + crown - kc, r, top + crown)
            p.lineTo(r, b - rad)
            if rad > 0.01:
                kr = KAPPA * rad
                p.cubicTo(r, b - rad + kr, r - rad + kr, b, r - rad, b)
            p.lineTo(l + rad, b)
            if rad > 0.01:
                kr = KAPPA * rad
                p.cubicTo(l + rad - kr, b, l, b - rad + kr, l, b - rad)
            p.lineTo(l, top + crown)
            if crown > 0.01:
                kc = KAPPA * crown
                p.cubicTo(l, top + crown - kc, l + crown - kc, top, l + crown, top)
            p.closeSubpath()
        return p


def build_outline(room_w: float, width: float, height: float, radius: float, shoulder: float, gap: float, is_pill: bool) -> Outline:
    mid = round(room_w * 0.5)
    half = round(width * 0.5)
    return Outline(
        left=float(mid - half),
        right=float(mid + half),
        bottom=float(height),
        radius=float(radius),
        shoulder=0.0 if is_pill else float(shoulder),
        gap=float(gap) if is_pill else None,
    )
