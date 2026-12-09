"""In-run steering: the agent acting on a forest while it grows (REQ-104).

The supervisor calls `policy.on_insitu(view)` after every in-situ reading in a grow step. The policy
returns zero or more `SteerCommand`s. The supervisor accepts a command only if the recipe's grow
step declared that key `adjustable`, the value is inside the declared range and the envelope, and
the command is fresh (issued within steering.max_latency_s of the measurement it cites). Accepted or
refused, every command is a `decisions` event with its inputs and reason.

The policy sees readings only, never the simulator's truth.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class SteerCommand:
    key: str                 # "c2h4_sccm", "h2_sccm" or "end_step_early"
    value: float | bool
    reason: str
    measured_at: float       # instrument time of the reading that prompted it
    actor: str = "agent:termination-watcher"


@dataclass
class InsituView:
    t: float                         # now (instrument time, s)
    step_started: float
    heights: list[tuple[float, float]] = field(default_factory=list)   # (t_s, height_um)
    setpoints: dict[str, float] = field(default_factory=dict)
    adjustable: dict = field(default_factory=dict)


class SteeringPolicy(Protocol):
    def on_insitu(self, view: InsituView) -> list[SteerCommand]: ...


class NoSteering:
    def on_insitu(self, view: InsituView) -> list[SteerCommand]:
        return []


class TerminationWatcher:
    """End a grow step once growth has effectively stopped: the height gained over the last
    `window_s` is below `fraction` of the best gain over any earlier window (after `min_s` of
    growth). Forests can stop abruptly (Meshot and Hart, APL 92, 113107 (2008)); continuing only
    adds time and, at worst, amorphous carbon on top. Needs the in-situ signal, inside the run."""

    def __init__(self, window_s: float = 60.0, fraction: float = 0.05, min_s: float = 180.0):
        self.window_s, self.fraction, self.min_s = window_s, fraction, min_s
        self.best_gain = 0.0
        self.sent = False

    def on_insitu(self, view: InsituView) -> list[SteerCommand]:
        if self.sent or not view.adjustable.get("end_step_early") or len(view.heights) < 2:
            return []
        t_now, h_now = view.heights[-1]
        past = [h for t, h in view.heights if t <= t_now - self.window_s]
        if not past:
            return []
        gain = h_now - past[-1]
        self.best_gain = max(self.best_gain, gain)
        if t_now - view.step_started < self.min_s or self.best_gain < 5.0:
            return []
        if gain < self.fraction * self.best_gain:
            self.sent = True
            return [SteerCommand("end_step_early", True,
                                 f"growth stopped: {gain:.1f} um in the last {self.window_s:.0f} s against a best of "
                                 f"{self.best_gain:.1f} um per {self.window_s:.0f} s",
                                 measured_at=t_now)]
        return []
