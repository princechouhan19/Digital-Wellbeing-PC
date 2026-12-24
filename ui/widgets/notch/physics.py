"""
physics.py — Exact Rust -> Python translation of isle's spring.rs and motion.rs.

Symplectic (semi-implicit) Euler spring solver sub-stepped at 1/240s with
critically damped GENTLE defaults (stiffness=155, damping=25), velocity-preserving
re-targeting, pace scaling, Surge envelope, easing curves, ViewTransition,
Lift (auto-hide), IconMotion, and Aside swipe physics.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Optional

# ── Spring constants (from spring.rs) ────────────────────────────────────────
GENTLE_STIFFNESS = 155.0
GENTLE_DAMPING = 25.0
MAX_STEP = 1.0 / 240.0
MAX_FRAME = 0.25
REST_DISTANCE = 0.25
REST_SPEED = 2.0
NUDGE_VELOCITY = 220.0

SURGE_ATTACK = 16.0
SURGE_RELEASE = 2.6

# ── Motion speed defaults (from motion.rs) ───────────────────────────────────
MOTION_MS = 550.0
MOTION_LEAST_MS = 250.0
MOTION_MOST_MS = 1000.0
MOTION_STEP_MS = 50.0

VIEW_SHIFT = 8.0
FADE_OUT_MS = 160.0
FADE_IN_DELAY_MS = 120.0
FADE_IN_MS = 320.0
SLIDE_IN_MS = 400.0

AUTO_HIDE_UP_MS = 260.0
AUTO_HIDE_DOWN_MS = 300.0
AUTO_HIDE_FADE_SHARE = 0.35

HOVER_MS = 120.0
HOVER_TAB_MS = 150.0
HOVER_RING_MS = 160.0
SLIDE_DISTANCE = 48.0
SLIDE_MS = 260.0

ASIDE_OUT_MS = 180.0
ASIDE_BACK_MS = 220.0


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def mix(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def frame_step(since_last: Optional[float]) -> float:
    """Exact frame_step() from spring.rs."""
    if since_last is not None and 0.0 <= since_last <= MAX_FRAME:
        return since_last
    return 1.0 / 60.0


@dataclass
class SpringConfig:
    stiffness: float = GENTLE_STIFFNESS
    damping: float = GENTLE_DAMPING

    @classmethod
    def gentle(cls, pace: float = 1.0) -> "SpringConfig":
        p = max(0.25, float(pace))
        return cls(
            stiffness=GENTLE_STIFFNESS * p * p,
            damping=GENTLE_DAMPING * p,
        )


class Spring:
    """Interruptible, velocity-preserving damped harmonic oscillator."""

    __slots__ = ("value", "target", "velocity", "config")

    def __init__(self, initial: float, config: Optional[SpringConfig] = None) -> None:
        v = float(initial) if math.isfinite(initial) else 0.0
        self.value: float = v
        self.target: float = v
        self.velocity: float = 0.0
        self.config: SpringConfig = config if config is not None else SpringConfig()

    def set_target(self, target: float) -> None:
        if math.isfinite(target):
            self.target = float(target)

    def reset(self, value: float) -> None:
        if math.isfinite(value):
            v = float(value)
            self.value = v
            self.target = v
            self.velocity = 0.0

    def set_pace(self, pace: float) -> None:
        new_cfg = SpringConfig.gentle(pace)
        if self.config.damping > 0.0:
            self.velocity *= new_cfg.damping / self.config.damping
        self.config = new_cfg

    def settled(self) -> bool:
        return abs(self.value - self.target) < REST_DISTANCE and abs(self.velocity) < REST_SPEED

    def step(self, dt: float) -> bool:
        """Advance spring by dt seconds. Returns True when settled."""
        left = clamp(dt, 0.0, MAX_FRAME)
        k = self.config.stiffness
        c = self.config.damping
        val = self.value
        vel = self.velocity
        tgt = self.target
        while left > 0.0:
            if abs(val - tgt) < REST_DISTANCE and abs(vel) < REST_SPEED:
                break
            h = left if left < MAX_STEP else MAX_STEP
            acc = -k * (val - tgt) - c * vel
            vel += acc * h
            val += vel * h
            left -= h
        self.value = val
        self.velocity = vel
        if self.settled():
            self.value = self.target
            self.velocity = 0.0
            return True
        return False


class Surge:
    """Exponential attack/release envelope (0..1) from spring.rs."""

    __slots__ = ("value", "_kick")

    def __init__(self) -> None:
        self.value: float = 0.0
        self._kick: float = 0.0

    def kick(self, strength: float) -> None:
        s = clamp(strength, 0.0, 1.0)
        if s > self._kick:
            self._kick = s

    def step(self, dt: float) -> bool:
        s = clamp(dt, 0.0, MAX_FRAME)
        self.value += (self._kick - self.value) * (1.0 - math.exp(-s * SURGE_ATTACK))
        self._kick *= math.exp(-s * SURGE_RELEASE)
        if self._kick < 0.002 and self.value < 0.002:
            self._kick = 0.0
            self.value = 0.0
            return True
        return False

    @property
    def active(self) -> bool:
        return self._kick > 0.0 or self.value > 0.0


class Curve(Enum):
    OUT_QUAD = "out_quad"
    OUT_CUBIC = "out_cubic"
    IN_QUAD = "in_quad"
    IN_CUBIC = "in_cubic"
    IN_OUT_QUAD = "in_out_quad"
    OUT_BACK = "out_back"
    OUT_SINE = "out_sine"
    IN_OUT_SINE = "in_out_sine"

    def at(self, t: float) -> float:
        x = clamp(t, 0.0, 1.0)
        if self is Curve.OUT_QUAD:
            return x * (2.0 - x)
        if self is Curve.OUT_CUBIC:
            return 1.0 - (1.0 - x) ** 3
        if self is Curve.IN_QUAD:
            return x * x
        if self is Curve.IN_CUBIC:
            return x * x * x
        if self is Curve.IN_OUT_QUAD:
            return 2.0 * x * x if x < 0.5 else 1.0 - 2.0 * (1.0 - x) ** 2
        if self is Curve.OUT_BACK:
            s = 1.70158
            u = x - 1.0
            return u * u * ((s + 1.0) * u + s) + 1.0
        if self is Curve.OUT_SINE:
            return math.sin(x * math.pi * 0.5)
        if self is Curve.IN_OUT_SINE:
            return -0.5 * (math.cos(math.pi * x) - 1.0)
        return x


class Ease:
    """Single interruptible timed scalar animation."""

    __slots__ = ("_start", "_target", "_t0", "_delay", "_duration", "_curve")

    def __init__(self, initial: float = 0.0) -> None:
        self._start: float = float(initial)
        self._target: float = float(initial)
        self._t0: float = 0.0
        self._delay: float = 0.0
        self._duration: float = 0.0
        self._curve: Curve = Curve.OUT_QUAD

    def value(self, now_s: float) -> float:
        if self._duration <= 0.0:
            return self._target
        elapsed = now_s - self._t0 - self._delay
        if elapsed <= 0.0:
            return self._start
        if elapsed >= self._duration:
            return self._target
        return mix(self._start, self._target, self._curve.at(elapsed / self._duration))

    def active(self, now_s: float) -> bool:
        return self._duration > 0.0 and (now_s - self._t0) < (self._delay + self._duration)

    def to(
        self,
        target: float,
        now_s: float,
        duration_ms: float,
        curve: Curve = Curve.OUT_QUAD,
        delay_ms: float = 0.0,
        start: Optional[float] = None,
    ) -> None:
        cur = self.value(now_s) if start is None else float(start)
        if duration_ms <= 0.0:
            self.snap(target)
            return
        self._start = cur
        self._target = float(target)
        self._t0 = now_s
        self._delay = max(0.0, delay_ms / 1000.0)
        self._duration = max(0.001, duration_ms / 1000.0)
        self._curve = curve

    def snap(self, value: float) -> None:
        v = float(value)
        self._start = v
        self._target = v
        self._duration = 0.0
        self._delay = 0.0

    @property
    def target(self) -> float:
        return self._target


class ViewTransition:
    """Exact Views transition manager from motion.rs (leaving + arriving fade/slide)."""

    def __init__(self, initial_state: str = "closed") -> None:
        self.shown: str = initial_state
        self.leaving: Optional[str] = None
        self.alpha = Ease(1.0)
        self.y = Ease(0.0)
        self.leave_alpha = Ease(0.0)
        self.leave_y = Ease(0.0)

    def go(
        self,
        new_state: str,
        now_s: float,
        growing: bool,
        pace: float = 1.0,
        animate: bool = True,
    ) -> None:
        if new_state == self.shown:
            return
        if not animate:
            self.shown = new_state
            self.leaving = None
            self.alpha.snap(1.0)
            self.y.snap(0.0)
            self.leave_alpha.snap(0.0)
            self.leave_y.snap(0.0)
            return

        def paced(ms: float) -> float:
            return ms / max(0.25, pace)

        prev_shown = self.shown
        prev_alpha = self.alpha.value(now_s)
        prev_y = self.y.value(now_s)

        was_leaving = self.leaving == new_state
        la = self.leave_alpha.value(now_s) if was_leaving else 0.0
        ly = self.leave_y.value(now_s) if was_leaving else 0.0

        self.leaving = prev_shown
        self.leave_alpha.to(0.0, now_s, paced(FADE_OUT_MS), Curve.OUT_QUAD, start=prev_alpha)
        self.leave_y.to(
            VIEW_SHIFT if growing else -VIEW_SHIFT,
            now_s,
            paced(FADE_OUT_MS),
            Curve.OUT_CUBIC,
            start=prev_y,
        )

        self.shown = new_state
        if was_leaving and la > 0.01:
            self.alpha.to(1.0, now_s, paced(FADE_IN_MS), Curve.OUT_QUAD, delay_ms=0.0, start=la)
            self.y.to(0.0, now_s, paced(SLIDE_IN_MS), Curve.OUT_CUBIC, delay_ms=0.0, start=ly)
        else:
            start_y = -VIEW_SHIFT if growing else VIEW_SHIFT
            self.alpha.to(
                1.0,
                now_s,
                paced(FADE_IN_MS),
                Curve.OUT_QUAD,
                delay_ms=paced(FADE_IN_DELAY_MS),
                start=0.0,
            )
            self.y.to(
                0.0,
                now_s,
                paced(SLIDE_IN_MS),
                Curve.OUT_CUBIC,
                delay_ms=paced(FADE_IN_DELAY_MS),
                start=start_y,
            )

    def active(self, now_s: float) -> bool:
        if self.leaving is not None and not self.leave_alpha.active(now_s):
            self.leaving = None
        return (
            self.alpha.active(now_s)
            or self.y.active(now_s)
            or self.leave_alpha.active(now_s)
            or self.leave_y.active(now_s)
        )


def ease_out_back_bot(x: float) -> float:
    """Bot pop-in easing from bot.rs: 1 + 2.2*(x-1)^3 + 1.2*(x-1)^2."""
    u = clamp(x, 0.0, 1.0) - 1.0
    return 1.0 + 2.2 * u * u * u + 1.2 * u * u


def icon_motion_pose(kind: str, elapsed_ms: float, delay_ms: float = 0.0) -> tuple[float, float, float, float]:
    """
    Exact IconMotion pose from motion.rs.
    Returns (scale, x, y, opacity).
    """
    t = elapsed_ms - delay_ms
    if kind == "rise":
        if t <= 0.0:
            return (1.0, 0.0, 5.0, 0.0)
        p = Curve.OUT_CUBIC.at(t / 380.0)
        return (1.0, 0.0, mix(5.0, 0.0, p), mix(0.0, 1.0, p))
    if t <= 0.0:
        return (1.0, 0.0, 0.0, 1.0)
    if kind == "bounce":
        if t < 140.0:
            return (mix(1.0, 1.18, Curve.OUT_QUAD.at(t / 140.0)), 0.0, 0.0, 1.0)
        if t < 400.0:
            return (mix(1.18, 1.0, Curve.OUT_BACK.at((t - 140.0) / 260.0)), 0.0, 0.0, 1.0)
    elif kind == "pulse":
        if t < 170.0:
            return (mix(1.0, 1.24, Curve.OUT_SINE.at(t / 170.0)), 0.0, 0.0, 1.0)
        if t < 400.0:
            return (mix(1.24, 1.0, Curve.IN_OUT_SINE.at((t - 170.0) / 230.0)), 0.0, 0.0, 1.0)
    elif kind == "ring":
        steps = [
            (90.0, 1.08, -1.6, Curve.OUT_SINE),
            (110.0, 1.08, 1.6, Curve.IN_OUT_SINE),
            (100.0, 1.08, -1.1, Curve.IN_OUT_SINE),
            (90.0, 1.08, 0.6, Curve.IN_OUT_SINE),
            (100.0, 1.0, 0.0, Curve.OUT_SINE),
        ]
        s0, x0 = 1.0, 0.0
        rem = t
        for dur, s1, x1, crv in steps:
            if rem < dur:
                p = crv.at(rem / dur)
                return (mix(s0, s1, p), mix(x0, x1, p), 0.0, 1.0)
            rem -= dur
            s0, x0 = s1, x1
    elif kind == "shake":
        steps = [
            (60.0, -3.0, Curve.OUT_SINE),
            (80.0, 3.0, Curve.IN_OUT_SINE),
            (70.0, -2.0, Curve.IN_OUT_SINE),
            (60.0, 0.0, Curve.OUT_SINE),
        ]
        x0 = 0.0
        rem = t
        for dur, x1, crv in steps:
            if rem < dur:
                return (1.0, mix(x0, x1, crv.at(rem / dur)), 0.0, 1.0)
            rem -= dur
            x0 = x1
    return (1.0, 0.0, 0.0, 1.0)
