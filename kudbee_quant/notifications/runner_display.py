"""How let-run ('_run') trades are described in messages (§133).

The let-run test book has no profit target: its stored target is a 99R placeholder that can be
a negative price, and it exits by time. Every message must say that instead of showing the
placeholder price or reward. Detection uses the canonical RUNNER_TAG, not the target value.
"""
from __future__ import annotations

from ..journal.journal import RUNNER_TAG

NO_PROFIT_TARGET = "No fixed profit target."
RUNNER_EXIT = "Time exit after 72 bars unless stopped."
RUNNER_EXIT_SHORT = "time exit after 72 bars unless stopped"


def is_runner(setup) -> bool:
    return str(setup or "").endswith(RUNNER_TAG)


def target_label(setup, entry: float, target, direction: float) -> str:
    """The target as a price, or NO_PROFIT_TARGET for a let-run trade or any target that is not
    a real price on the profit side of entry (negative, zero, missing, or the wrong side)."""
    if is_runner(setup) or target is None or target <= 0 or (target - entry) * direction <= 0:
        return NO_PROFIT_TARGET
    return f"{target:.6g}"


def reward_label(setup, entry: float, target, stop, direction: float) -> str | None:
    """The reward in R, or None when there is no real target (never the 99R placeholder)."""
    if is_runner(setup) or target is None or target <= 0 or (target - entry) * direction <= 0:
        return None
    risk = abs(entry - stop)
    return f"{abs(target - entry) / risk:.1f}R" if risk else None
