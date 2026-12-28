"""Plain-words "why" for Telegram: per-trade detail and the strategy explainer. Read-only."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from ..config.validated_defaults import MIN_PCT, RETRACE_ATR, STOP_ATR, TARGET_R
from .runner_display import NO_PROFIT_TARGET, RUNNER_EXIT, is_runner, reward_label, target_label

FACTOR_NAMES = {
    "v_emastack": "price / 50 / 800 EMA stack",
    "v_emafast": "13 vs 50 EMA",
    "v_cloud": "EMA cloud",
    "v_vwap": "session VWAP",
    "v_dopen": "daily open",
    "v_pivot": "daily pivot",
    "v_pd": "discount / premium",
    "v_sweep": "liquidity sweep",
    "v_vector": "vector candle",
    "v_fvg": "fair value gap",
}

# The one quote we hold as Tino's own words. It reaches us through a third party's
# transcript digest (see reports/Tino of Traders Reality.md), so it is labelled as such.
TINO_QUOTE = (
    "“When you see a green vector candle appearing at the highs, understand that it's the "
    "market maker running retail shorts — price is coming back down. The vector candle is "
    "not your signal to buy.”\n"
    "— Tino, Lesson 1 (2022-08-02), as quoted in a third-party transcript digest; "
    "not checked against the video."
)


def factor_lines(factors: dict | None, direction: float) -> list[str]:
    if not factors:
        return []
    side = 1 if direction > 0 else -1
    groups = (("✅ For", lambda v: v * side > 0), ("❌ Against", lambda v: v * side < 0),
              ("➖ Neutral", lambda v: v == 0))
    out = []
    for label, keep in groups:
        names = [FACTOR_NAMES.get(k, k) for k, v in factors.items() if keep(v)]
        if names:
            out.append(f"{label}: {', '.join(names)}")
    return out


def zone_line(zone_ahead: bool | None) -> str | None:
    if zone_ahead is None:
        return None
    return f"Zone ahead: {'yes' if zone_ahead else 'no'} (tracking only, not proven)"


def _utc(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%m-%d %H:%M UTC")


def trade_detail(p, unrealized_r: float | None = None, vectors: list[str] | None = None) -> str:
    """Everything stored about one open or pending bracket."""
    long = p.direction > 0
    risk = abs(p.entry - p.stop) if p.stop is not None else 0.0
    setup_tag = getattr(p, "setup", None)
    lines = [f"[{p.id}] {p.symbol} {'LONG' if long else 'SHORT'} {p.timeframe} — {p.status}"]
    if p.status == "open" and unrealized_r is not None:
        lines.append(f"Now: {unrealized_r:+.2f}R")
    lines.append(f"Entry {p.entry:.6g} | Stop {p.stop:.6g} | Target {target_text(p.entry, p.target, p.direction, setup_tag)}")
    if is_runner(getattr(p, "setup", None)):
        lines.append(RUNNER_EXIT)
    elif risk and (rw := reward_label(getattr(p, "setup", None), p.entry, p.target, p.stop, p.direction)):
        lines.append(f"Risk {risk / p.entry:.2%} of price | Reward {rw}")
    elif risk:
        lines.append(f"Risk {risk / p.entry:.2%} of price")
    if p.signal_price:
        lines.append(f"Signal price {p.signal_price:.6g} (limit waits for a pullback)")
    made = datetime.fromisoformat(p.created_at)
    lines.append(f"Signal at {_utc(made)}")
    if p.status == "pending":
        lines.append(f"Cancels if unfilled by {_utc(made + timedelta(days=p.fill_deadline_days))}")
    else:
        lines.append(f"Time exit {_utc(p.deadline)}")
    lines.append(f"Setup: {p.setup}")
    if p.note:
        lines.append(f"Note: {p.note}")
    lines += factor_lines(p.factors, p.direction)
    if (z := zone_line(p.zone_ahead)):
        lines.append(z)
    if vectors:
        lines += ["Nearby vectors:", *vectors]
    return "\n".join(lines)


NO_TARGET = NO_PROFIT_TARGET


def target_text(entry: float, target: float | None, direction: float, setup=None) -> str:
    """The target as a price, or NO_PROFIT_TARGET for let-run trades and placeholder prices."""
    return target_label(setup, entry, target, direction)


HOURLY_NOTES = [
    f"We act only when the 10 factors net {MIN_PCT:.0%} or more one way.",
    "Never against the 800 EMA: don't fight the big trend.",
    f"Limit entry on a {RETRACE_ATR} ATR pullback, so we don't chase the candle.",
    f"Stop {STOP_ATR} ATR, target {TARGET_R:.0f}R. Most trades lose; the winners must pay for them.",
    "Judge results after fees. Before fees looks better than it is.",
    "A vector zone ahead is being tracked, not acted on: the test did not confirm it.",
    TINO_QUOTE,
]
_MAX_LISTED = 15


def hourly_detail(trades, unrealized: dict, hour: int) -> str:
    """Every open/pending trade with its reasons, plus one rotating strategy note."""
    live = sorted((p for p in trades if p.status in ("open", "pending") and p.kind == "bracket"),
                  key=lambda p: p.status != "open")
    lines = [f"⬡ Trade detail — {len(live)} open/pending"]
    for p in live[:_MAX_LISTED]:
        r = unrealized.get(p.id)
        setup_tag = getattr(p, "setup", None)
        state = f"{r:+.2f}R" if p.status == "open" and r is not None else p.status
        lines += ["", f"{p.symbol} {'LONG' if p.direction > 0 else 'SHORT'} · {state} · {p.setup} [{p.id}]",
                  f"Entry {p.entry:.6g} | Stop {p.stop:.6g} | Target {target_text(p.entry, p.target, p.direction, setup_tag)}",
                  *([RUNNER_EXIT] if is_runner(getattr(p, "setup", None)) else []),
                  *factor_lines(p.factors, p.direction)]
        if (z := zone_line(p.zone_ahead)):
            lines.append(z)
    if len(live) > _MAX_LISTED:
        lines += ["", f"+{len(live) - _MAX_LISTED} more — send /trades"]
    lines += ["", "💡 " + HOURLY_NOTES[hour % len(HOURLY_NOTES)]]
    return "\n".join(lines)


def strategy_text() -> str:
    return "\n".join([
        "⬡ KUDBEE QUANT — What we do and why (paper only)",
        "",
        "RULES",
        f"▸ 10 factors vote long or short; we act at {MIN_PCT:.0%} net agreement or more",
        "▸ Never against the 800 EMA (the big trend)",
        f"▸ Limit entry on a {RETRACE_ATR} ATR pullback, so we don't chase",
        f"▸ Stop {STOP_ATR} ATR (= 1R), target {TARGET_R:.0f}R, time exit after 24 bars",
        "",
        "WHY",
        "▸ No single setup has proved itself here; stacking them is what we test",
        "▸ Most trades lose. At 3R, break-even is about a 25% win rate before fees",
        "▸ Fees matter: judge results after fees",
        "",
        "WHAT THE TESTS SAY (after fees, 10 coins, 1h)",
        "▸ 2019–2024: about +0.10R per trade",
        "▸ 2024-06 to 2026-12: about +0.07R, and could be zero (95% range -0.01 to +0.15)",
        "▸ Vector zones: no filter proven",
        "",
        "TINO / TRADERS REALITY",
        "We borrow his vector candles and EMAs. This is not his system and he does not endorse it.",
        TINO_QUOTE,
        "We tested letting vector candles vote his way: no measurable difference, "
        "so the bot's vote is unchanged.",
    ])
