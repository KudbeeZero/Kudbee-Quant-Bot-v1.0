"""Data files written for AI agents that read this repo (§101).

``data/journal.json`` is ~2 MB of raw records with no fees in it, so an agent reading it
directly tends to quote pre-fee results. After every scan the bot also writes:

* ``data/agent_brief.md``   - the current picture in plain words, ready to quote
* ``data/agent_brief.json`` - the same numbers, plus breakdowns, as data
* ``data/trades.csv``       - every trade, one row each, with result before and after fees

Read-only over the journal. No network.
"""
from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .journal import RUNNER_TAG, ZONE_TAG, Prediction, TradeJournal, main_book, net_outcome_r
from .notifications.explain import strategy_text
from .notifications.heartbeat import HEARTBEAT_PATH, health_from_history, load_history
from .scorecard import book_of

CURRENT_RULES_SINCE = "2026-07-01"      # last change to entry/exit rules (§76)
OUT_DIR = Path("data")
# Published by the website, so it holds no entry, stop or target of any trade.
SITE_FILE = Path("assets/data/track-record.json")
CSV_COLS = ["id", "symbol", "side", "book", "confluence_pct", "status", "opened_utc",
            "filled_utc", "closed_utc", "entry", "stop", "target", "result_r_before_fees",
            "result_r_after_fees", "zone_ahead", "factors"]

NOTES = [
    "Paper trading only. No real money is traded.",
    "R = the amount risked on one trade. +3R is a full target, -1R is a full stop.",
    "Quote after-fee results. Before-fee results look better than the bot really does.",
    "Win rate alone misleads: with a 3R target, break-even is about 25% before fees.",
    "Core and trend often log the same signal, so their trades are not independent. "
    "'unique_signals' counts each signal once.",
    "7- and 30-day results are mostly luck at this sample size. Do not call a trend from them.",
    "All-time totals mix in old setups that were dropped. Use 'current_rules' to judge the bot today.",
    "'runner(_run)' (let winners run) and 'zone-clear(_zc)' (skips trades with a vector zone ahead) are "
    "side tests. They are left out of every total here except their own rows.",
    "The breakdowns describe the past; they are not advice. '50% confluence beats 60%+' was tested on "
    "2019-2024 prices and did not hold, so do not suggest dropping the 60%+ trades (MEMORY §99).",
    "Cancelled = a limit order that never filled. It is not a loss.",
]


def _dt(s: str | None) -> datetime | None:
    try:
        t = datetime.fromisoformat(s)
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _stats(ps: list[Prediction]) -> dict:
    gross = [float(p.outcome_r) for p in ps]
    net = [net_outcome_r(p) for p in ps]
    n = len(ps)
    signals = {(p.symbol, p.timeframe, p.direction, (p.created_at or "")[:13]) for p in ps}
    return {
        "closed": n, "unique_signals": len(signals),
        "wins": sum(p.status == "hit" for p in ps),
        "win_rate": round(sum(p.status == "hit" for p in ps) / n, 3) if n else None,
        "total_r_after_fees": round(sum(net), 2),
        "avg_r_after_fees": round(sum(net) / n, 3) if n else None,
        "total_r_before_fees": round(sum(gross), 2),
        "avg_r_before_fees": round(sum(gross) / n, 3) if n else None,
    }


def _group(ps: list[Prediction], key) -> dict:
    out: dict[str, list] = {}
    for p in ps:
        out.setdefault(str(key(p)), []).append(p)
    return {k: _stats(v) for k, v in sorted(out.items())}


def _confluence(p: Prediction) -> str:
    for part in (p.setup or "").split("_"):
        if part.endswith("pct") and part[:-3].isdigit():
            return part[:-3]
    return ""


def _side(p: Prediction) -> str:
    return "long" if (p.direction or 0) > 0 else "short"


def _row(p: Prediction) -> dict:
    net = net_outcome_r(p)
    return {
        "id": p.id, "symbol": p.symbol, "side": _side(p), "book": book_of(p.setup),
        "confluence_pct": _confluence(p), "status": p.status, "opened_utc": p.created_at,
        "filled_utc": p.filled_at, "closed_utc": p.resolved_at, "entry": p.entry,
        "stop": p.stop, "target": None if (p.setup or "").endswith(RUNNER_TAG) else p.target,
        "result_r_before_fees": None if p.outcome_r is None else round(float(p.outcome_r), 3),
        "result_r_after_fees": None if net is None else round(net, 3),
        "zone_ahead": p.zone_ahead,
        "factors": None if not p.factors else " ".join(f"{k}:{v:+d}" for k, v in p.factors.items()),
    }


def build(journal: TradeJournal, *, scans: dict | None = None,
          now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    trades = [p for p in journal.predictions if p.kind == "bracket"]
    main = main_book(trades)
    done = [p for p in main if p.status in ("hit", "miss") and p.outcome_r is not None]
    done.sort(key=lambda p: _dt(p.resolved_at or p.created_at) or now)

    def within(days: int) -> list[Prediction]:
        cut = now - timedelta(days=days)
        return [p for p in done if (_dt(p.resolved_at) or cut - timedelta(1)) >= cut]

    current = [p for p in done if (p.created_at or "") >= CURRENT_RULES_SINCE]

    def test_book(tag: str) -> dict:
        ps = [p for p in trades if (p.setup or "").endswith(tag)]
        closed = [p for p in ps if p.status in ("hit", "miss") and p.outcome_r is not None]
        return {**_stats(closed), "active": sum(p.status in ("open", "pending") for p in ps)}

    active = [p for p in main if p.status in ("open", "pending")]
    return {
        "generated_utc": now.isoformat(timespec="seconds"),
        "how_to_read": NOTES,
        "strategy": strategy_text(),
        "results": {
            "last_24h": _stats(within(1)), "last_7d": _stats(within(7)),
            "last_30d": _stats(within(30)), "current_rules": _stats(current),
            "all_time": _stats(done),
        },
        "current_rules_since": CURRENT_RULES_SINCE,
        "current_rules_by": {
            "book": _group(current, lambda p: book_of(p.setup)),
            "coin": _group(current, lambda p: p.symbol),
            "side": _group(current, _side),
            "confluence_pct": _group(current, _confluence),
            "month_closed": _group(current, lambda p: (p.resolved_at or "")[:7]),
        },
        "test_book_let_winners_run": test_book(RUNNER_TAG),
        "test_book_no_zone_ahead": test_book(ZONE_TAG),
        "active_trades": [_row(p) for p in active],
        "last_20_closed": [_row(p) for p in reversed(done[-20:])],
        "scans": scans or {},
        "more": {
            "start here (all sources)": "AGENTS.md",
            "every trade": "data/trades.csv", "raw journal": "data/journal.json",
            "what has been tested and learned": "docs/MEMORY.md (newest sections last)",
            "open decisions": "docs/CROSSROADS.md",
        },
    }


def to_markdown(b: dict) -> str:
    def line(label: str, s: dict) -> str:
        if not s["closed"]:
            return f"| {label} | 0 | - | - | - | - |"
        return (f"| {label} | {s['closed']} | {s['wins']} ({s['win_rate']:.0%}) | "
                f"{s['total_r_after_fees']:+.1f}R | {s['avg_r_after_fees']:+.3f}R | "
                f"{s['total_r_before_fees']:+.1f}R |")

    def trade(t: dict) -> str:
        r = t["result_r_after_fees"]
        tgt = "no fixed profit target, time exit after 72 bars" if t["target"] is None else f"target {t['target']:.6g}"
        end = f", {r:+.2f}R after fees, closed {t['closed_utc'][:16]}" if r is not None else (
            f", stop {t['stop']:.6g}, {tgt}, "
            + ("limit order not filled yet" if t["status"] == "pending" else "in the trade"))
        return f"- `{t['id']}` {t['symbol']} {t['side']} ({t['book']}), entry {t['entry']:.6g}{end}"

    head = ("| Period | Closed | Wins | Total after fees | Average after fees | Total before fees |",
            "|---|---|---|---|---|---|")
    r = b["results"]
    scans = b["scans"]
    out = ["# Kudbee paper bot: current picture", "",
           f"Written by the bot at {b['generated_utc']}. All times UTC.", "",
           "## How to read this", "", *[f"- {n}" for n in b["how_to_read"]], "",
           "## Strategy", "", b["strategy"], "",
           "## Results", "", *head, line("Last 24 hours", r["last_24h"]),
           line("Last 7 days", r["last_7d"]), line("Last 30 days", r["last_30d"]),
           line(f"Current rules (since {b['current_rules_since']})", r["current_rules"]),
           line("All time", r["all_time"]),
           line("Side test: let winners run", b["test_book_let_winners_run"]),
           line("Side test: no zone ahead", b["test_book_no_zone_ahead"]), ""]
    for name, groups in b["current_rules_by"].items():
        out += [f"## Current rules by {name.replace('_', ' ')}", "", head[0].replace("Period", "Group"),
                head[1], *[line(k or "none", v) for k, v in groups.items()], ""]
    out += [f"## Active trades ({len(b['active_trades'])})", "",
            *([trade(t) for t in b["active_trades"]] or ["None."]), "",
            "## Last 20 closed", "", *[trade(t) for t in b["last_20_closed"]], ""]
    if scans:
        out += ["## Scans", "", f"Last scan: {scans['last_scan_utc'] or 'never'}. The bot scanned in "
                f"{scans['hours_scanned_last_24']} of the last 24 hours and "
                f"{scans['hours_scanned_last_72']} of the last 72. The goal is every hour.", ""]
    out += ["## Where to look for more", "", *[f"- {k}: `{v}`" for k, v in b["more"].items()], ""]
    return "\n".join(out)


def to_csv(journal: TradeJournal) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, CSV_COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(_row(p) for p in journal.predictions if p.kind == "bracket")
    return buf.getvalue()


def public_record(journal: TradeJournal, *, scans: dict | None = None,
                  now: datetime | None = None) -> dict:
    """The website's track record: current rules only, after fees."""
    now = now or datetime.now(timezone.utc)
    main = main_book([p for p in journal.predictions
                      if p.kind == "bracket" and (p.created_at or "") >= CURRENT_RULES_SINCE])
    done = sorted((p for p in main if p.status in ("hit", "miss") and p.outcome_r is not None),
                  key=lambda p: p.resolved_at or p.created_at or "")
    total = peak = drawdown = 0.0
    curve = {}  # one point per day: the running total at that day's last close
    for p in done:
        total += net_outcome_r(p)
        peak = max(peak, total)
        drawdown = max(drawdown, peak - total)
        curve[(p.resolved_at or p.created_at)[:10]] = round(total, 2)
    active = sorted((p for p in main if p.status in ("open", "pending")),
                    key=lambda p: p.created_at or "", reverse=True)
    return {
        "generated_utc": now.isoformat(timespec="seconds"),
        "since": CURRENT_RULES_SINCE,
        "totals": {**_stats(done), "max_drawdown_r": round(drawdown, 2)},
        "curve": [{"day": d, "total_r": r} for d, r in curve.items()],
        "months": _group(done, lambda p: (p.resolved_at or p.created_at or "")[:7]),
        "active": [{"coin": p.symbol, "side": _side(p), "opened_utc": p.created_at,
                    "state": "open" if p.status == "open" else "waiting to fill"} for p in active],
        "recent": [{"coin": p.symbol, "side": _side(p), "closed_utc": p.resolved_at,
                    "result_r_after_fees": round(net_outcome_r(p), 2)} for p in reversed(done[-20:])],
        "hours_scanned_last_24": (scans or {}).get("hours_scanned_last_24"),
    }


def scan_stats(history: list[str], now: datetime) -> dict:
    def hours(n: int) -> int:
        cut = now - timedelta(hours=n)
        return len({t.replace(minute=0, second=0, microsecond=0)
                    for t in map(_dt, history) if t and t >= cut})
    return {"last_scan_utc": health_from_history(history, now=now)["last_run"],
            "hours_scanned_last_24": hours(24), "hours_scanned_last_72": hours(72)}


def write(journal: TradeJournal | None = None, out_dir: Path | None = None) -> list[Path]:
    j = journal or TradeJournal()
    out = Path(out_dir or OUT_DIR)
    out.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    scans = scan_stats(load_history(HEARTBEAT_PATH), now)
    brief = build(j, scans=scans, now=now)
    files = {"agent_brief.json": json.dumps(brief, indent=1) + "\n",
             "agent_brief.md": to_markdown(brief), "trades.csv": to_csv(j)}
    for name, text in files.items():
        (out / name).write_text(text)
    site = out / SITE_FILE.name if out_dir else SITE_FILE
    site.parent.mkdir(parents=True, exist_ok=True)
    site.write_text(json.dumps(public_record(j, scans=scans, now=now)) + "\n")
    return [out / n for n in files] + [site]
