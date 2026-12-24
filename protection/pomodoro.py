"""
pomodoro.py — Adaptive Smart Pomodoro cycle engine for Digital Wellbeing.

Coordinates focus ↔ short break ↔ long break rhythms on top of FocusManager
without interfering with strict mode or lockout enforcement.

Key capabilities:
* Preset rhythms: Sprint (15/3), Classic (25/5), Deep (50/10), Ultra (90/20).
* Adaptive recommendation engine powered by recent `focus_sessions` history
  (completion rate + average actual duration).
* Daily round counter & configurable daily goal.
* Automatic short/long break scheduling with a live break countdown timer.
* Optional auto-start break / auto-start next focus toggles.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Tuple

from PySide6.QtCore import QObject, QTimer, Signal

from core.logger import logger
from database.repository import Repository


@dataclass(frozen=True)
class PomodoroPreset:
    id: str
    name: str
    short_label: str
    focus_min: int
    short_break_min: int
    long_break_min: int
    rounds_before_long: int
    description: str


POMODORO_PRESETS: dict[str, PomodoroPreset] = {
    "sprint": PomodoroPreset(
        id="sprint",
        name="Sprint",
        short_label="15/3",
        focus_min=15,
        short_break_min=3,
        long_break_min=10,
        rounds_before_long=4,
        description="Quick wins to build momentum",
    ),
    "classic": PomodoroPreset(
        id="classic",
        name="Classic",
        short_label="25/5",
        focus_min=25,
        short_break_min=5,
        long_break_min=15,
        rounds_before_long=4,
        description="Balanced focus & recovery",
    ),
    "deep": PomodoroPreset(
        id="deep",
        name="Deep",
        short_label="50/10",
        focus_min=50,
        short_break_min=10,
        long_break_min=20,
        rounds_before_long=4,
        description="Sustained deep work blocks",
    ),
    "ultra": PomodoroPreset(
        id="ultra",
        name="Ultra",
        short_label="90/20",
        focus_min=90,
        short_break_min=20,
        long_break_min=30,
        rounds_before_long=2,
        description="Full ultradian performance cycle",
    ),
}

PRESET_ORDER: Tuple[str, ...] = ("sprint", "classic", "deep", "ultra")

_SETTING_PRESET = "pomodoro_preset"
_SETTING_AUTO_BREAK = "pomodoro_auto_break"
_SETTING_AUTO_NEXT = "pomodoro_auto_next"
_SETTING_DAILY_GOAL = "pomodoro_daily_goal"


def recommend_preset(sessions: List[dict]) -> Tuple[str, str]:
    """Recommend the best Pomodoro preset from recent focus sessions.

    Returns ``(preset_id, reason)``.
    """
    if not sessions or len(sessions) < 2:
        return "classic", "Proven starter rhythm until we learn your pace"

    sample = sessions[:10]
    total = len(sample)
    completed = sum(1 for s in sample if bool(s.get("was_completed")))
    rate = completed / max(total, 1)
    avg_min = sum(float(s.get("actual_s") or 0) for s in sample) / max(total, 1) / 60.0

    last_two_aborted = len(sample) >= 2 and not any(
        bool(s.get("was_completed")) for s in sample[:2]
    )
    if last_two_aborted or rate < 0.50:
        return "sprint", "Recent sessions ended early — rebuild momentum with quick wins"

    if rate >= 0.80 and avg_min >= 42:
        return "ultra", f"{int(rate * 100)}% completion · ready for longer ultradian blocks"

    if rate >= 0.75 and avg_min >= 22:
        return "deep", f"{int(rate * 100)}% completion · try leveling up to 50/10 blocks"

    return "classic", f"{int(rate * 100)}% completion · 25/5 fits your current pace"


class PomodoroEngine(QObject):
    """Singleton controller managing Smart Pomodoro cycles and break timers."""

    phase_changed = Signal(str)       # 'idle' | 'focus' | 'short_break' | 'long_break'
    break_tick = Signal(int)          # seconds remaining in active break
    break_completed = Signal()        # fired when a break reaches 0
    state_updated = Signal()          # fired when preset/goal/counts change

    _instance: Optional["PomodoroEngine"] = None

    def __init__(self, repo: Optional[Repository] = None) -> None:
        super().__init__()
        self._repo = repo or Repository()

        self._preset_id = self._load_preset_id()
        self._auto_break = self._get_bool(_SETTING_AUTO_BREAK, True)
        self._auto_next = self._get_bool(_SETTING_AUTO_NEXT, False)
        self._daily_goal = max(1, min(20, self._get_int(_SETTING_DAILY_GOAL, 6)))

        self._phase: str = "idle"
        self._break_remaining_s: int = 0
        self._break_total_s: int = 0
        self._completed_today: int = 0
        self._cycle_completed: int = 0

        self._break_timer = QTimer(self)
        self._break_timer.setInterval(1000)
        self._break_timer.timeout.connect(self._on_break_tick)

        self.refresh_history()

    @classmethod
    def instance(cls) -> "PomodoroEngine":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ── Settings helpers ───────────────────────────────────────────────
    def _load_preset_id(self) -> str:
        raw = (self._repo.get_setting(_SETTING_PRESET) or "classic").strip().lower()
        return raw if raw in POMODORO_PRESETS else "classic"

    def _get_bool(self, key: str, default: bool) -> bool:
        raw = self._repo.get_setting(key)
        if raw is None:
            return default
        return str(raw).strip().lower() in ("1", "true", "yes", "on")

    def _get_int(self, key: str, default: int) -> int:
        raw = self._repo.get_setting(key)
        try:
            return int(raw) if raw is not None else default
        except (TypeError, ValueError):
            return default

    # ── Public properties ──────────────────────────────────────────────
    @property
    def preset(self) -> PomodoroPreset:
        return POMODORO_PRESETS[self._preset_id]

    @property
    def preset_id(self) -> str:
        return self._preset_id

    @property
    def phase(self) -> str:
        return self._phase

    @property
    def is_on_break(self) -> bool:
        return self._phase in ("short_break", "long_break")

    @property
    def break_remaining_s(self) -> int:
        return self._break_remaining_s

    @property
    def break_total_s(self) -> int:
        return self._break_total_s

    @property
    def auto_break(self) -> bool:
        return self._auto_break

    @property
    def auto_next(self) -> bool:
        return self._auto_next

    @property
    def daily_goal(self) -> int:
        return self._daily_goal

    @property
    def completed_today(self) -> int:
        return self._completed_today

    @property
    def current_round(self) -> int:
        """1-indexed round number inside the current long-break cycle."""
        n = self.preset.rounds_before_long
        return (self._cycle_completed % n) + 1

    @property
    def next_break_is_long(self) -> bool:
        n = self.preset.rounds_before_long
        return self.current_round >= n

    @property
    def next_break_minutes(self) -> int:
        return (
            self.preset.long_break_min
            if self.next_break_is_long
            else self.preset.short_break_min
        )

    # ── Mutators ───────────────────────────────────────────────────────
    def set_preset(self, preset_id: str) -> None:
        if preset_id not in POMODORO_PRESETS:
            return
        self._preset_id = preset_id
        self._repo.set_setting(_SETTING_PRESET, preset_id)
        self.state_updated.emit()

    def set_auto_break(self, enabled: bool) -> None:
        self._auto_break = bool(enabled)
        self._repo.set_setting(_SETTING_AUTO_BREAK, "true" if enabled else "false")
        self.state_updated.emit()

    def set_auto_next(self, enabled: bool) -> None:
        self._auto_next = bool(enabled)
        self._repo.set_setting(_SETTING_AUTO_NEXT, "true" if enabled else "false")
        self.state_updated.emit()

    def set_daily_goal(self, rounds: int) -> None:
        self._daily_goal = max(1, min(20, int(rounds)))
        self._repo.set_setting(_SETTING_DAILY_GOAL, str(self._daily_goal))
        self.state_updated.emit()

    # ── History & Recommendation ───────────────────────────────────────
    def refresh_history(self) -> None:
        try:
            today_sessions = self._repo.get_focus_sessions(
                limit=50, start_date=date.today(), end_date=date.today()
            )
            self._completed_today = sum(
                1 for s in today_sessions if bool(s.get("was_completed"))
            )
            self._cycle_completed = self._completed_today
        except Exception as exc:
            logger.debug("[POMODORO] Could not refresh history: %s", exc)
        self.state_updated.emit()

    def get_recommendation(self) -> Tuple[str, str]:
        try:
            recent = self._repo.get_focus_sessions(limit=12)
        except Exception:
            recent = []
        return recommend_preset(recent)

    # ── Cycle transitions ──────────────────────────────────────────────
    def on_focus_started(self) -> None:
        self._stop_break_timer()
        self._phase = "focus"
        self.phase_changed.emit(self._phase)
        self.state_updated.emit()

    def on_focus_completed(self) -> str:
        """Advance round counter and return the recommended break phase."""
        self.refresh_history()
        is_long = self._completed_today > 0 and (
            self._completed_today % self.preset.rounds_before_long == 0
        )
        phase = "long_break" if is_long else "short_break"
        if self._auto_break:
            self.start_break(is_long=is_long)
        else:
            self._phase = "idle"
            self.phase_changed.emit(self._phase)
        self.state_updated.emit()
        return phase

    def on_focus_stopped_early(self) -> None:
        if not self.is_on_break:
            self._phase = "idle"
            self.phase_changed.emit(self._phase)
            self.state_updated.emit()

    def start_break(self, is_long: Optional[bool] = None) -> None:
        if is_long is None:
            is_long = self._completed_today > 0 and (
                self._completed_today % self.preset.rounds_before_long == 0
            )
        minutes = self.preset.long_break_min if is_long else self.preset.short_break_min
        self._break_total_s = max(60, minutes * 60)
        self._break_remaining_s = self._break_total_s
        self._phase = "long_break" if is_long else "short_break"
        self._break_timer.start()
        logger.info("[POMODORO] Started %s (%dm).", self._phase, minutes)
        self.phase_changed.emit(self._phase)
        self.break_tick.emit(self._break_remaining_s)
        self.state_updated.emit()

    def extend_break(self, minutes: int = 2) -> None:
        if not self.is_on_break:
            return
        delta = max(1, int(minutes)) * 60
        self._break_remaining_s += delta
        self._break_total_s += delta
        self.break_tick.emit(self._break_remaining_s)

    def skip_break(self) -> None:
        if not self.is_on_break:
            return
        self._stop_break_timer()
        self._phase = "idle"
        self._break_remaining_s = 0
        self._break_total_s = 0
        logger.info("[POMODORO] Break skipped.")
        self.phase_changed.emit(self._phase)
        self.state_updated.emit()

    def _stop_break_timer(self) -> None:
        if self._break_timer.isActive():
            self._break_timer.stop()

    def _on_break_tick(self) -> None:
        if not self.is_on_break:
            self._stop_break_timer()
            return
        self._break_remaining_s = max(0, self._break_remaining_s - 1)
        self.break_tick.emit(self._break_remaining_s)
        if self._break_remaining_s <= 0:
            self._stop_break_timer()
            self._phase = "idle"
            logger.info("[POMODORO] Break finished.")
            self.phase_changed.emit(self._phase)
            self.break_completed.emit()
            self.state_updated.emit()
