"""
mascot.py — Exact Rust -> Python translation of isle's bot.rs & win/bot.rs.

100% procedural living companion character:
- 8 mathematical body shapes (circle, pebble, squircle, capsule, cloud, hexagon, drop, ghost)
- Smooth 128-point closed Catmull-Rom cubic Bézier outline with morphing
- 11 preset color palettes with 3-stop radial lighting, bottom glow, specular glint, rim stroke
- 3D basis-rotated eyes with foreshortening, upper eyelid clip, capsule & smiling ^ arc morph
- Gaze spring (stiffness=420, damping=25), autonomous glances, blinking, breathing, sway
- Expressions: attentive, surprised, curious, happy, joy, focused, confused, sad, sleepy
- Gestures: nod, shake, hop
- Optional corner status badge (!, check, cross)
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

from ui.widgets.notch.physics import Spring, SpringConfig, clamp, ease_out_back_bot, mix

SAMPLES = 128
HEAD_RATIO = 15.0 / 36.0
EYE_BALL = 17.3 / 15.0
EYE_UNIT = 20.3 / 15.0
LOOK_TURN_X = math.radians(12.0)
LOOK_TURN_Y = math.radians(10.0)
FORESHORTEN = 0.3
EYE_ROLL = 0.4
MORPH_RATE = 10.0
BLINK_S = 0.18
BLINK_CLOSING = 0.45
SMILE_S = 1.6
SLEEPY_S = 8.0
SURPRISE_S = 0.9

CLASSIC_GLOW = ((0.56, 0.40, 1.00), (0.27, 0.56, 1.00), (0.22, 0.84, 0.96))

# (id, body_hex, glow_hex_tuple)
COLORS: Dict[str, Tuple[str, Tuple[str, str, str]]] = {
    "cloud": ("#f5f5f8", ("#8f66ff", "#458fff", "#38d6f5")),
    "ink": ("#2a2a33", ("#7f8cff", "#b9c2ff", "#5fb4ff")),
    "peach": ("#ffb48f", ("#ff7a59", "#ffb36b", "#ff8fa3")),
    "coral": ("#ff6f61", ("#ff4d6d", "#ff7a45", "#ffb347")),
    "amber": ("#ffc94a", ("#ff9f0a", "#ffd60a", "#ff7a2f")),
    "mint": ("#63e2ad", ("#30d158", "#5fe0c0", "#b4f05a")),
    "teal": ("#2fc6b8", ("#30c8d8", "#30d1a0", "#4f9dff")),
    "sky": ("#5eaaff", ("#4f7dff", "#3fb6ff", "#6fe3ff")),
    "lavender": ("#ab8eff", ("#8f66ff", "#c77dff", "#5e7bff")),
    "rose": ("#ff80b8", ("#ff5fa2", "#c86bff", "#ff8a7a")),
    "graphite": ("#8f909c", ("#a0a8c0", "#d6dae6", "#7d8bb0")),
}

SHAPE_IDS = ("cloud", "circle", "pebble", "squircle", "capsule", "hexagon", "drop", "ghost")


def _hex_to_rgb(h: str) -> Tuple[float, float, float]:
    s = h.lstrip("#")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def _mix_rgb(a: Tuple[float, float, float], b: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
    return (mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t))


def _rgb_qcolor(rgb: Tuple[float, float, float], alpha: float = 1.0) -> QColor:
    return QColor(
        int(clamp(rgb[0] * 255.0, 0, 255)),
        int(clamp(rgb[1] * 255.0, 0, 255)),
        int(clamp(rgb[2] * 255.0, 0, 255)),
        int(clamp(alpha * 255.0, 0, 255)),
    )


def _normalize_points(pts: List[Tuple[float, float]], target_peak: float) -> List[Tuple[float, float]]:
    peak = max((math.hypot(x, y) for x, y in pts), default=1.0)
    if peak <= 1e-6:
        return pts
    s = target_peak / peak
    return [(x * s, y * s) for x, y in pts]


def _ray_circle_dist(ang: float, circles: List[Tuple[float, float, float]]) -> float:
    dx, dy = math.cos(ang), math.sin(ang)
    best = 0.2
    for cx, cy, cr in circles:
        b = -(dx * cx + dy * cy)
        c = cx * cx + cy * cy - cr * cr
        disc = b * b - c
        if disc >= 0.0:
            t = -b + math.sqrt(disc)
            if t > best:
                best = t
    return best


def _build_shape(shape_id: str) -> Tuple[List[Tuple[float, float]], Tuple[float, float, float]]:
    """Return (128 (x, y) outline points, (eye_x, eye_y, eye_size))."""
    pts: List[Tuple[float, float]] = []
    if shape_id == "circle":
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            pts.append((math.cos(a), math.sin(a)))
        return pts, (0.0, 0.0, 1.0)

    if shape_id == "pebble":
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            r = 1.0 + 0.075 * math.cos(2.0 * a + 0.5) + 0.035 * math.cos(3.0 * a + 2.1)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return _normalize_points(pts, 1.02), (0.0, -0.03, 0.94)

    if shape_id == "squircle":
        n = 4.2
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** n + abs(sa) ** n) ** (-1.0 / n)
            pts.append((ca * r, sa * r))
        return _normalize_points(pts, 1.10), (0.0, 0.0, 1.0)

    if shape_id == "capsule":
        circles = [(-0.42, 0.0, 0.62), (0.42, 0.0, 0.62)]
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            r = _ray_circle_dist(a, circles)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return _normalize_points(pts, 1.08), (0.0, 0.0, 0.95)

    if shape_id == "cloud":
        circles = [
            (-0.44, 0.20, 0.54),
            (0.46, 0.20, 0.50),
            (0.02, 0.30, 0.60),
            (-0.24, -0.30, 0.48),
            (0.30, -0.24, 0.44),
        ]
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            r = _ray_circle_dist(a, circles)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return _normalize_points(pts, 1.06), (0.0, 0.15, 0.90)

    if shape_id == "hexagon":
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            sector = math.pi / 3.0
            local = ((a + sector * 0.5) % sector) - sector * 0.5
            r_hex = math.cos(sector * 0.5) / max(0.5, math.cos(local))
            r = mix(r_hex, 1.0, 0.26)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return _normalize_points(pts, 1.04), (0.0, 0.0, 0.95)

    if shape_id == "drop":
        circles = [(0.0, 0.28, 0.66), (0.0, -0.60, 0.34), (0.0, -0.92, 0.10)]
        for i in range(SAMPLES):
            a = 2.0 * math.pi * i / SAMPLES
            r = _ray_circle_dist(a, circles)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return _normalize_points(pts, 1.06), (0.0, 0.28, 0.68)

    # ghost
    half = SAMPLES // 2
    for i in range(SAMPLES):
        if i < half:
            u = i / float(half)
            ang = math.pi * u  # 0 (right) -> pi (left) going UP
            pts.append((math.cos(ang) * 0.88, -0.10 - math.sin(ang) * 0.88))
        else:
            u = (i - half) / float(SAMPLES - half)
            x = -0.88 + 1.76 * u
            y = 0.74 + 0.17 * abs(math.sin(3.0 * math.pi * u))
            pts.append((x, y))
    return _normalize_points(pts, 1.04), (0.0, 0.02, 0.90)


_SHAPE_CACHE: Dict[str, Tuple[List[Tuple[float, float]], Tuple[float, float, float]]] = {}


def get_shape(shape_id: str) -> Tuple[List[Tuple[float, float]], Tuple[float, float, float]]:
    if shape_id not in _SHAPE_CACHE:
        _SHAPE_CACHE[shape_id] = _build_shape(shape_id)
    return _SHAPE_CACHE[shape_id]


@dataclass(frozen=True)
class EyeSpec:
    w: float
    h: float
    tilt: float
    open: float
    curve: float


@dataclass(frozen=True)
class ExprSpec:
    yaw: float
    pitch: float
    roll: float
    split: float
    left: EyeSpec
    right: EyeSpec


def _pair(yaw: float, pitch: float, roll: float, split: float, w: float, h: float, tilt: float, open_: float, curve: float) -> ExprSpec:
    e = EyeSpec(w, h, tilt, open_, curve)
    return ExprSpec(yaw, pitch, roll, split, e, e)


EXPRESSIONS: Dict[str, ExprSpec] = {
    "attentive": _pair(3.0, 4.0, 0.0, 16.0, 0.22, 0.44, 0.0, 1.0, 0.0),
    "surprised": _pair(0.0, -2.0, 0.0, 17.5, 0.32, 0.50, 0.0, 1.0, 0.0),
    "curious": _pair(8.0, -5.0, -5.0, 16.0, 0.22, 0.42, 0.0, 1.0, 0.0),
    "happy": _pair(2.0, 7.0, 0.0, 17.0, 0.30, 0.27, 0.0, 1.0, 1.0),
    "joy": _pair(0.0, 8.0, 0.0, 17.5, 0.34, 0.30, 0.0, 1.0, 1.0),
    "focused": _pair(0.0, -4.0, 0.0, 15.5, 0.23, 0.42, 0.0, 0.64, 0.0),
    "confused": ExprSpec(
        -6.0, 2.0, 7.0, 16.0,
        EyeSpec(0.22, 0.44, 0.0, 1.0, 0.0),
        EyeSpec(0.22, 0.44, 0.0, 0.66, 0.0),
    ),
    "sad": _pair(2.0, -9.0, 0.0, 15.5, 0.22, 0.42, 0.0, 0.60, 0.0),
    "sleepy": _pair(3.0, -7.0, -2.0, 16.0, 0.22, 0.42, 0.0, 0.40, 0.0),
}


def _rot_y(v: Tuple[float, float, float], a: float) -> Tuple[float, float, float]:
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def _rot_x(v: Tuple[float, float, float], a: float) -> Tuple[float, float, float]:
    c, s = math.cos(a), math.sin(a)
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def _rot_z(v: Tuple[float, float, float], a: float) -> Tuple[float, float, float]:
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def _trace_closed_spline(pts: List[Tuple[float, float]], cx: float, cy: float, sx: float, sy: float) -> QPainterPath:
    """Closed cubic Catmull-Rom spline matching win/bot.rs."""
    n = len(pts)
    p = QPainterPath()
    if n < 3:
        return p
    p.moveTo(cx + pts[0][0] * sx, cy + pts[0][1] * sy)
    for i in range(n):
        a = pts[(i - 1) % n]
        b = pts[i]
        c = pts[(i + 1) % n]
        d = pts[(i + 2) % n]
        cp1x = b[0] + (c[0] - a[0]) / 6.0
        cp1y = b[1] + (c[1] - a[1]) / 6.0
        cp2x = c[0] - (d[0] - b[0]) / 6.0
        cp2y = c[1] - (d[1] - b[1]) / 6.0
        p.cubicTo(
            cx + cp1x * sx, cy + cp1y * sy,
            cx + cp2x * sx, cy + cp2y * sy,
            cx + c[0] * sx, cy + c[1] * sy,
        )
    p.closeSubpath()
    return p


class BotMascot:
    """Animated procedural mascot companion translated from isle's bot.rs."""

    def __init__(self, shape_id: str = "cloud", color_id: str = "cloud") -> None:
        self.shape_id = shape_id if shape_id in SHAPE_IDS else "cloud"
        self.color_id = color_id if color_id in COLORS else "cloud"
        self.form = "attentive"
        self._form_at = 0.0
        self._time = 0.0

        pts, fit = get_shape(self.shape_id)
        self._pts: List[Tuple[float, float]] = list(pts)
        self._target_pts: List[Tuple[float, float]] = list(pts)
        self._fit: List[float] = list(fit)
        self._target_fit: List[float] = list(fit)

        body_hex, glow_hex = COLORS[self.color_id]
        self._body = list(_hex_to_rgb(body_hex))
        self._target_body = list(self._body)
        self._glow = [list(_hex_to_rgb(g)) for g in glow_hex]
        self._target_glow = [list(g) for g in self._glow]

        saccade = SpringConfig(stiffness=420.0, damping=25.0)
        self.gx = Spring(0.0, saccade)
        self.gy = Spring(0.0, saccade)
        self._glance_x = 0.0
        self._glance_y = 0.0
        self._next_glance = 1.6
        self._pointer_x: Optional[float] = None
        self._pointer_y: Optional[float] = None
        self._pointer_at = -10.0

        self._blink_at = -10.0
        self._next_blink = 1.4
        self._gesture: Optional[str] = None
        self._gesture_at = -10.0

        # Current morphed expression state
        e = EXPRESSIONS["attentive"]
        self._yaw = e.yaw
        self._pitch = e.pitch
        self._roll = e.roll
        self._split = e.split
        self._le = [e.left.w, e.left.h, e.left.tilt, e.left.open, e.left.curve]
        self._re = [e.right.w, e.right.h, e.right.tilt, e.right.open, e.right.curve]
        self._level = 0.0

    def set_shape(self, shape_id: str) -> None:
        if shape_id not in SHAPE_IDS or shape_id == self.shape_id:
            return
        self.shape_id = shape_id
        pts, fit = get_shape(shape_id)
        self._target_pts = list(pts)
        self._target_fit = list(fit)
        self.blink()

    def set_color(self, color_id: str) -> None:
        if color_id not in COLORS or color_id == self.color_id:
            return
        self.color_id = color_id
        body_hex, glow_hex = COLORS[color_id]
        self._target_body = list(_hex_to_rgb(body_hex))
        self._target_glow = [list(_hex_to_rgb(g)) for g in glow_hex]

    def set_form(self, form: str) -> None:
        if form == self.form:
            return
        self.form = form
        self._form_at = self._time
        self.blink()
        if form == "success":
            self.trigger_gesture("hop")

    def set_pointer_gaze(self, nx: float, ny: float) -> None:
        self._pointer_x = clamp(nx, -1.0, 1.0)
        self._pointer_y = clamp(ny, -1.0, 1.0)
        self._pointer_at = self._time

    def blink(self) -> None:
        self._blink_at = self._time

    def trigger_gesture(self, kind: str) -> None:
        self._gesture = kind
        self._gesture_at = self._time

    def set_audio_level(self, level: float) -> None:
        self._level = clamp(level, 0.0, 1.0)

    def _current_expr(self) -> ExprSpec:
        since = self._time - self._form_at
        if self.form == "thinking":
            return EXPRESSIONS["curious"]
        if self.form == "running":
            return EXPRESSIONS["focused"]
        if self.form == "success":
            return EXPRESSIONS["joy"] if since < SMILE_S else EXPRESSIONS["attentive"]
        if self.form == "reply":
            return EXPRESSIONS["happy"] if since < SMILE_S else EXPRESSIONS["attentive"]
        if self.form == "confused":
            return EXPRESSIONS["confused"]
        if self.form == "error":
            return EXPRESSIONS["sad"]
        if self.form == "sleeping":
            return EXPRESSIONS["sleepy"]
        return EXPRESSIONS["attentive"]

    def _lid(self, base_open: float) -> float:
        dur = BLINK_S * 2.0 if base_open < 0.7 else BLINK_S
        dt = self._time - self._blink_at
        if 0.0 <= dt < dur:
            u = dt / dur
            if u < BLINK_CLOSING:
                return 1.0 - (u / BLINK_CLOSING)
            return (u - BLINK_CLOSING) / (1.0 - BLINK_CLOSING)
        return 1.0

    def step(self, dt: float) -> None:
        s = clamp(dt, 0.0, 0.1)
        self._time += s
        t = self._time

        # Autonomous random blinks
        if t >= self._next_blink:
            self._blink_at = t
            if random.random() < 0.18:
                self._next_blink = t + 0.26
            else:
                self._next_blink = t + random.uniform(2.0, 4.6)

        # Gaze target
        if self.form == "thinking":
            tx, ty = 0.30 * math.sin(1.3 * t), -0.15
        elif self.form == "searching":
            tx, ty = 0.90 * math.sin(2.2 * t), 0.15 + 0.10 * math.sin(0.7 * t)
        elif self._pointer_x is not None and (t - self._pointer_at) < 2.5:
            tx, ty = self._pointer_x, self._pointer_y or 0.0
        else:
            if t >= self._next_glance:
                self._glance_x = random.uniform(-0.75, 0.75)
                self._glance_y = random.uniform(-0.45, 0.45)
                self._next_glance = t + random.uniform(1.2, 3.2)
            tx, ty = self._glance_x, self._glance_y

        self.gx.set_target(tx)
        self.gy.set_target(ty)
        self.gx.step(s)
        self.gy.step(s)

        # Exponential morphing
        m = 1.0 - math.exp(-s * MORPH_RATE)
        ex = self._current_expr()
        self._yaw = mix(self._yaw, ex.yaw, m)
        self._pitch = mix(self._pitch, ex.pitch, m)
        self._roll = mix(self._roll, ex.roll, m)
        self._split = mix(self._split, ex.split, m)

        tl = (ex.left.w, ex.left.h, ex.left.tilt, ex.left.open, ex.left.curve)
        tr = (ex.right.w, ex.right.h, ex.right.tilt, ex.right.open, ex.right.curve)
        for i in range(5):
            self._le[i] = mix(self._le[i], tl[i], m)
            self._re[i] = mix(self._re[i], tr[i], m)

        for i in range(3):
            self._fit[i] = mix(self._fit[i], self._target_fit[i], m)
            self._body[i] = mix(self._body[i], self._target_body[i], m)
            for j in range(3):
                self._glow[i][j] = mix(self._glow[i][j], self._target_glow[i][j], m)

        # Morph shape points
        if self._pts != self._target_pts:
            done = True
            for i in range(SAMPLES):
                px, py = self._pts[i]
                qx, qy = self._target_pts[i]
                nx = mix(px, qx, m)
                ny = mix(py, qy, m)
                if abs(nx - qx) > 1e-3 or abs(ny - qy) > 1e-3:
                    done = False
                    self._pts[i] = (nx, ny)
                else:
                    self._pts[i] = (qx, qy)
            if done:
                self._pts = list(self._target_pts)

    def draw(
        self,
        painter: QPainter,
        cx: float,
        cy: float,
        size: float,
        badge: Optional[str] = None,
    ) -> None:
        """Render the mascot centered at (cx, cy) inside a box of width/height `size`."""
        r = size * HEAD_RATIO
        tw = self._time * 2.0 * math.pi

        # Pop-in scale on form change
        since = self._time - self._form_at
        pop = 0.88 + 0.12 * ease_out_back_bot(min(1.0, max(0.0, since / 0.30))) if since < 0.30 else 1.0

        # Gestures (nod, shake, hop)
        lift = 0.0
        squash = 0.0
        g_yaw = 0.0
        g_pitch = 0.0
        if self._gesture is not None:
            gt = self._time - self._gesture_at
            if self._gesture == "nod" and gt < 0.70:
                g_pitch = -11.0 * math.sin(gt * 2.0 * math.pi / 0.34) * (1.0 - gt / 0.70)
            elif self._gesture == "shake" and gt < 0.62:
                g_yaw = 14.0 * math.sin(gt * 2.0 * math.pi / 0.24) * (1.0 - gt / 0.62)
            elif self._gesture == "hop" and gt < 0.60:
                if gt < 0.36:
                    up = max(0.0, math.sin(math.pi * gt / 0.36))
                    lift = up
                    squash = -0.05 * up
                else:
                    squash = 0.09 * math.sin(math.pi * (gt - 0.36) / 0.24)
            else:
                self._gesture = None

        breath = 0.006 * math.sin(tw / 3.4)
        stretch = 1.0 + breath + 0.05 * self._level - squash
        widen = 1.0 - 0.5 * (stretch - 1.0)
        scale = pop * (1.0 + 0.03 * self._level)

        bx = cx + self.gx.value * r * 0.087
        by = cy + self.gy.value * r * 0.067 - lift * r * 0.16

        base = tuple(self._body)
        glow_mid = tuple(self._glow[1])
        lum = 0.2126 * base[0] + 0.7152 * base[1] + 0.0722 * base[2]
        is_dark = lum < 0.42
        light = _mix_rgb(base, (1.0, 1.0, 1.0), 0.22 if is_dark else 0.55)
        shade = (0.74, 0.76, 0.84) if (base[0] > 0.9 and base[1] > 0.9 and base[2] > 0.9) else _mix_rgb(
            base, (0.0, 0.0, 0.04), 0.35 if is_dark else 0.30
        )

        body_path = _trace_closed_spline(self._pts, bx, by, r * scale * widen, r * scale * stretch)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Clipped body fill + lighting layers
        painter.save()
        painter.setClipPath(body_path)

        # 1. Base radial gradient
        bg = QRadialGradient(QPointF(bx - 0.1 * r, by - 0.1 * r), 1.35 * r, QPointF(bx - 0.38 * r, by - 0.42 * r))
        bg.setColorAt(0.0, _rgb_qcolor(light))
        bg.setColorAt(0.45, _rgb_qcolor(base))
        bg.setColorAt(1.0, _rgb_qcolor(shade))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(bg)
        painter.drawPath(body_path)

        # 2. Bottom caught glow
        bgl = QLinearGradient(QPointF(bx, by + 0.35 * r), QPointF(bx, by + 1.15 * r))
        bgl.setColorAt(0.0, _rgb_qcolor(glow_mid, 0.0))
        bgl.setColorAt(1.0, _rgb_qcolor(glow_mid, 0.55 if is_dark else 0.32))
        painter.setBrush(bgl)
        painter.drawRect(QRectF(bx - 1.4 * r, by + 0.3 * r, 2.8 * r, 1.0 * r))

        # 3. Top-left specular glint
        spec = QRadialGradient(QPointF(bx - 0.42 * r, by - 0.50 * r), 0.42 * r)
        spec.setColorAt(0.0, _rgb_qcolor((1.0, 1.0, 1.0), 0.32 if is_dark else 0.60))
        spec.setColorAt(1.0, _rgb_qcolor((1.0, 1.0, 1.0), 0.0))
        painter.setBrush(spec)
        painter.drawRect(QRectF(bx - 1.1 * r, by - 1.1 * r, 1.4 * r, 1.4 * r))

        painter.restore()

        # 4. Crisp rim stroke
        rim = QLinearGradient(QPointF(bx, by - r), QPointF(bx, by + r))
        rim.setColorAt(0.0, _rgb_qcolor((1.0, 1.0, 1.0), 0.35 if is_dark else 0.50))
        rim.setColorAt(0.5, _rgb_qcolor((1.0, 1.0, 1.0), 0.08 if is_dark else 0.0))
        rim.setColorAt(1.0, _rgb_qcolor(glow_mid, 0.60 if is_dark else 0.25))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(rim, max(0.8, r / 15.0)))
        painter.drawPath(body_path)

        # 5. 3D head-rotated eyes
        yaw = math.radians(self._yaw + g_yaw + 2.2 * math.sin(tw / 11.3 + 0.4)) + self.gx.value * LOOK_TURN_X
        pitch = math.radians(self._pitch + g_pitch + 1.7 * math.sin(tw / 9.1 + 1.3)) + self.gy.value * LOOK_TURN_Y
        roll = math.radians(self._roll + 0.9 * math.sin(tw / 13.7 + 3.2))

        fwd = _rot_z(_rot_x(_rot_y((0.0, 0.0, 1.0), yaw), pitch), roll)
        acc = _rot_z(_rot_x(_rot_y((1.0, 0.0, 0.0), yaw), pitch), roll)
        upv = _rot_z(_rot_x(_rot_y((0.0, 1.0, 0.0), yaw), pitch), roll)

        fit_x, fit_y, fit_s = self._fit
        ball = r * EYE_BALL * fit_s * scale
        unit = r * EYE_UNIT * fit_s * scale
        eye_col = QColor(245, 245, 250) if is_dark else QColor(18, 18, 23)
        split_rad = math.radians(self._split)

        for sign, eye in ((-1.0, self._le), (1.0, self._re)):
            a = split_rad * sign
            ca, sa = math.cos(a), math.sin(a)
            at = (fwd[0] * ca + acc[0] * sa, fwd[1] * ca + acc[1] * sa, fwd[2] * ca + acc[2] * sa)
            ac = (-fwd[0] * sa + acc[0] * ca, -fwd[1] * sa + acc[1] * ca, -fwd[2] * sa + acc[2] * ca)
            if at[2] <= 0.05:
                continue
            ex_c = bx + at[0] * ball + r * fit_x
            ey_c = by + at[1] * ball + r * fit_y
            angle = math.atan2(ac[1], ac[0])
            sx_e = 1.0 - FORESHORTEN * (1.0 - math.hypot(ac[0], ac[1]))
            sy_e = 1.0 - FORESHORTEN * (1.0 - abs(-math.sin(angle) * upv[0] + math.cos(angle) * upv[1]))

            ew, eh, _, e_open, e_curve = eye
            lid = self._lid(e_open)
            w = unit * ew
            h = unit * eh * (1.0 + 0.28 * self._level) * (0.08 + 0.92 * lid)
            open_cl = clamp(e_open, 0.12, 1.0)

            painter.save()
            painter.translate(ex_c, ey_c)
            painter.rotate(math.degrees(angle * EYE_ROLL))
            painter.scale(sx_e, sy_e)

            if open_cl < 0.99:
                painter.setClipRect(QRectF(-w, h * 0.5 - h * open_cl, w * 2.0, h * open_cl + 2.0))

            if e_curve < 0.98:
                painter.setOpacity(1.0 - e_curve)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(eye_col)
                rr = min(w, h) * 0.5
                painter.drawRoundedRect(QRectF(-w * 0.5, -h * 0.5, w, h), rr, rr)

            if e_curve > 0.02:
                painter.setOpacity(e_curve)
                arc_r = w * 0.5
                cy_arc = arc_r * 0.55 + (1.0 - lid) * arc_r * 0.30
                pen = QPen(eye_col, max(1.0, w * 0.42), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                arc_rect = QRectF(-arc_r, cy_arc - arc_r, arc_r * 2.0, arc_r * 2.0)
                painter.drawArc(arc_rect, 28 * 16, 124 * 16)

            painter.restore()

        # Optional corner status badge (!, check, cross)
        if badge in ("bang", "check", "cross"):
            br = max(4.5, size * 0.17)
            bcx = cx + size * 0.5 - br * 0.7
            bcy = cy + size * 0.5 - br * 0.7
            bcol = QColor(0xFF, 0x9F, 0x0A) if badge == "bang" else (QColor(0x30, 0xD1, 0x58) if badge == "check" else QColor(0xFF, 0x45, 0x3A))
            painter.setPen(QPen(QColor(0, 0, 0, 220), 2.0))
            painter.setBrush(bcol)
            painter.drawEllipse(QPointF(bcx, bcy), br, br)
            painter.setPen(QPen(QColor(255, 255, 255), max(1.4, br * 0.30), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            s = br * 0.42
            if badge == "check":
                painter.drawLine(QPointF(bcx - s, bcy), QPointF(bcx - s * 0.15, bcy + s * 0.8))
                painter.drawLine(QPointF(bcx - s * 0.15, bcy + s * 0.8), QPointF(bcx + s, bcy - s * 0.7))
            elif badge == "cross":
                painter.drawLine(QPointF(bcx - s * 0.7, bcy - s * 0.7), QPointF(bcx + s * 0.7, bcy + s * 0.7))
                painter.drawLine(QPointF(bcx + s * 0.7, bcy - s * 0.7), QPointF(bcx - s * 0.7, bcy + s * 0.7))
            else:
                painter.drawLine(QPointF(bcx, bcy - s * 0.9), QPointF(bcx, bcy + s * 0.15))
                painter.drawPoint(QPointF(bcx, bcy + s * 0.85))

        painter.restore()
