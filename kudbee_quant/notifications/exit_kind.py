"""How a closed trade actually ended. The journal stores only hit/miss (the sign of R), so a
24h or 72-bar time exit would otherwise be announced as a target or a stop."""
from __future__ import annotations

_EPS = 1e-6


def _risk(p) -> float:
    return abs((getattr(p, "entry", 0.0) or 0.0) - (getattr(p, "stop", 0.0) or 0.0))


def _partial_exits(p) -> bool:
    return getattr(p, "tp1", None) is not None or getattr(p, "trailing_atr", None) is not None


def exit_label(p) -> str:
    """'TARGET', 'STOPPED', 'TIME EXIT', or 'CLOSED' when partial/trailing exits hide which."""
    r, risk = getattr(p, "outcome_r", None), _risk(p)
    plain = "TARGET" if p.status == "hit" else "STOPPED"
    if r is None or risk <= 0:
        return plain
    if _partial_exits(p):
        return "CLOSED"
    target_r = getattr(p, "target_r", None)
    if target_r is None:
        target_r = p.direction * (p.target - p.entry) / risk
    if r <= -1 + _EPS:
        return "STOPPED"
    if target_r > 0 and r >= target_r - _EPS:
        return "TARGET"
    return "TIME EXIT"


def exit_price(p) -> float:
    """The price the trade left at, from its gross R. Partial/trailing exits have no single price."""
    r, risk = getattr(p, "outcome_r", None), _risk(p)
    if r is None or risk <= 0 or _partial_exits(p):
        return p.target if p.status == "hit" else p.stop
    return p.entry + (p.direction or 0) * r * risk
