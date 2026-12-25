"""Two-way Telegram command handlers (paper-only) for the /api/telegram webhook.

Lets the owner drive the bot FROM Telegram:
  Tier 1 (read-only): /status /score /positions
  Tier 2 (trigger):   /scan (fire the GitHub paper-trade run), /summary
  Tier 3 (paper log): /trade SYMBOL DIR PRICE  ->  /yes | /cancel  (60s gate)

SECURITY / SCOPE (hard rules):
  - The webhook (api.py) verifies the Telegram secret header AND the chat-id
    whitelist BEFORE any handler runs; only the owner's chat can trigger anything.
  - NOTHING here ever calls an exchange or places a real order. A /trade is logged
    as a PAPER bracket through the SAME audited path as /api/alert
    (alert_inbox.inbox_entry + log_alert + push_inbox_entry), tagged "tg_manual",
    so the hourly Action ingests and scores it durably (the host journal is
    ephemeral — see alert_inbox.py).
  - The confirmation gate is one-time and expires in 60s; /yes consumes it.

Handlers are plain functions so they unit-test offline (inject a journal / fake
client). The webhook wires them up in api.py.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from .alert_inbox import inbox_entry, log_alert, push_inbox_entry
from .intelligence import local_store
from .intelligence.d1_client import d1_query
from .notifications.explain import strategy_text, trade_detail
from .notifications.notify import _nearby_vectors
from .journal import TradeJournal, main_book
from .notifications import send_telegram
from .notifications.notify import _g, format_summary
from .review import open_trades_report
from .scorecard import today_autopsy
from .symbols import normalize_symbol
from .universe import TOP_10_CRYPTO

# In-memory state (single-process, single-user). Intentionally NOT persisted —
# a Render restart clears a pending confirmation, which is safe (it just expires).
PENDING_TRADES: dict[str, dict] = {}     # chat_id -> {symbol, side, direction, price, stop, target, ts}
_LAST_SCAN: dict[str, float] = {}        # chat_id -> last /scan epoch (rate limit)

_PENDING_TTL = 60.0          # seconds a /trade confirmation stays valid
_SCAN_COOLDOWN = 300.0       # min seconds between /scan per chat
_STOP_PCT = 0.005            # default 0.5% stop (no live ATR available in-process)
_GH_API = "https://api.github.com"


# ── Tier 1: read-only ────────────────────────────────────────────────────────

def _position_lines(report: dict, journal: TradeJournal) -> list[str]:
    """One line per open trade: 'SOLUSDT LONG @ 72.87 | 4h | est +0.8R'."""
    by_id = {t["id"]: t for t in report.get("trades", [])}
    lines = []
    for p in main_book(journal.predictions):
        if p.status not in ("open", "pending") or p.kind != "bracket":
            continue
        t = by_id.get(p.id, {})
        side = "LONG" if (p.direction or 0) > 0 else "SHORT"
        r = t.get("unrealized_r")
        rtxt = f"{r:+.1f}R" if r is not None else "n/a"
        hrs = t.get("time_in_trade_hours")
        htxt = f"{hrs:.0f}h" if hrs else "—"
        book = p.setup or ""
        tag = f" #{book}" if book else ""
        lines.append(f"[{p.id}] {p.symbol} {side} @ {_g(p.entry)} | {htxt} | est {rtxt}{tag}")
    return lines


def cmd_status(journal: TradeJournal, client=None) -> str:
    """Portfolio summary + each open position (open count, unrealized R, risk)."""
    report = open_trades_report(journal, client)
    summary = format_summary(report, realized_today=today_autopsy(journal))
    lines = _position_lines(report, journal)
    return summary + ("\n\n" + "\n".join(lines) if lines else "")


def cmd_positions(journal: TradeJournal, client=None) -> str:
    """Full open book, one line per trade."""
    report = open_trades_report(journal, client)
    lines = _position_lines(report, journal)
    return "📋 Open positions:\n" + "\n".join(lines) if lines else "No open positions."


def cmd_trades(journal: TradeJournal, client=None) -> str:
    """/trades — every open and pending trade with its full reasoning."""
    live = [p for p in main_book(journal.predictions)
            if p.status in ("open", "pending") and p.kind == "bracket"]
    if not live:
        return "No open or pending trades."
    try:
        now = {t["id"]: t.get("unrealized_r")
               for t in open_trades_report(journal, client).get("trades", [])}
    except Exception:  # noqa: BLE001 — live prices are optional
        now = {}
    blocks = [trade_detail(p, now.get(p.id), _nearby_vectors(p.symbol, p.entry)) for p in live]
    return "\n\n".join([f"📋 {len(live)} open/pending — full detail", *blocks,
                        "/strategy explains the rules."])


def cmd_score(journal: TradeJournal) -> str:
    """Today's closed trades, net R, best/worst (NY-day window, net of fees)."""
    a = today_autopsy(journal)
    if not a.get("n"):
        return "Today: no closed trades yet."
    parts = [f"Today: {a['r']:+.2f}R on {a['n']} closed"]
    best, worst = a.get("best"), a.get("worst")
    if best:
        parts.append(f"Best: {best[0]} {best[1]:+.2f}R")
    if worst and worst != best:
        parts.append(f"Worst: {worst[0]} {worst[1]:+.2f}R")
    return " | ".join(parts)


# ── Tier 2: trigger ──────────────────────────────────────────────────────────

# The validated hourly scan workflow. Renamed 2026-11-03 (was paper-trade.yml) —
# /scan kept dispatching the old, deleted file (silent 404) until 2026-12-02.
# tests/test_workflow_refs.py pins that this file actually exists.
SCAN_WORKFLOW = "paper-trade-confluence.yml"


def cmd_scan(chat_id: str) -> str:
    """Fire workflow_dispatch on the scan workflow (same call the Cloudflare worker
    makes). Rate-limited to 1 per 5 min per chat."""
    now = time.time()
    wait = _SCAN_COOLDOWN - (now - _LAST_SCAN.get(chat_id, 0.0))
    if wait > 0:
        return f"⏳ Scan rate-limited — try again in {int(wait)}s."
    token = os.environ.get("KUDBEE_GH_TOKEN", "")
    if not token:
        return "❌ Scan unavailable: KUDBEE_GH_TOKEN not configured."
    repo = os.environ.get("KUDBEE_GH_REPO", "KudbeeZero/Kudbee-Quant-Bot-v1.0")
    ref = os.environ.get("KUDBEE_GH_BRANCH", "main")
    try:
        import requests
        r = requests.post(
            f"{_GH_API}/repos/{repo}/actions/workflows/{SCAN_WORKFLOW}/dispatches",
            headers={"Authorization": f"Bearer {token}",
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28"},
            json={"ref": ref}, timeout=8,
        )
    except Exception as e:  # noqa: BLE001
        return f"❌ Dispatch error: {type(e).__name__}"
    if r.status_code == 204:
        _LAST_SCAN[chat_id] = now
        return "✅ Scan triggered — results in a minute."
    return f"❌ Dispatch failed: {r.status_code}"


def cmd_summary(journal: TradeJournal | None = None, client=None) -> str:
    """Voice-friendly /summary: a plain-paragraph briefing of the open book,
    today's coverage, and the all-time record — written to be read ALOUD (no
    bullets, glyphs, symbols, or tables). Built from ``open_trades_report``; the
    webhook sends the returned text as the reply."""
    j = journal or TradeJournal()
    report = open_trades_report(j, client)
    p = report.get("portfolio", {})
    trades = report.get("trades", []) or []
    n = p.get("total_open", 0)

    # Coverage = distinct hourly check-windows seen in the last 24h; record =
    # all-time wins / resolved trades across venues.
    try:
        from .notifications.heartbeat import load_health
        coverage = load_health().get("runs_24h", 0)
    except Exception:  # noqa: BLE001 — coverage is best-effort, never fail /summary
        coverage = 0
    rec = j.venue_record()
    wins = sum(v.get("hits", 0) for v in rec.values())
    total = sum(v.get("n", 0) for v in rec.values())
    tail = (f"The bot has run {coverage} check windows today. "
            f"All-time record is {wins} wins from {total} trades across all books.")

    if n == 0:
        return "The bot has no open positions right now. " + tail

    winners, losers = p.get("winners_open", 0), p.get("losers_open", 0)
    if losers == 0 and winners == 0:
        green = "The book is flat right now"
    elif losers == 0:
        green = "Every single one is in profit"
    elif winners == 0:
        green = "All positions underwater but stops are holding"
    else:
        green = f"{winners} in profit, {losers} underwater"
    unreal = p.get("total_unrealized_r", 0) or 0.0

    from .notifications.notify import _book_label

    def _book(label: str) -> tuple[int, float]:
        ts = [t for t in trades if _book_label(t.get("setup")) == label]
        r = sum(t["unrealized_r"] for t in ts if t.get("unrealized_r") is not None)
        return len(ts), r

    core_count, core_r = _book("core")
    trend_count, trend_r = _book("trend")

    marked = [t for t in trades if t.get("unrealized_r") is not None]
    if marked:
        best = max(marked, key=lambda t: t["unrealized_r"])
        worst = min(marked, key=lambda t: t["unrealized_r"])
        bw = (f"Best performer right now is {best['symbol']} at "
              f"{best['unrealized_r']:+.2f}R. Weakest is {worst['symbol']} at "
              f"{worst['unrealized_r']:+.2f}R.")
    else:
        bw = "No position has a live mark yet."

    ctt, cts = p.get("closest_to_tp"), p.get("closest_to_stop")
    tline_t = (f"{ctt} is closest to hitting the full target." if ctt
               else "Nothing is close to the target yet.")
    tline_s = (f"{cts} is the one to watch on the downside." if cts
               else "Nothing is close to a stop right now.")

    para1 = (f"The bot currently has {n} open position{'s' if n != 1 else ''}. "
             f"{green}. Total unrealized is {unreal:+.2f}R across the portfolio.")
    para2 = (f"The core book has {core_count} trade{'s' if core_count != 1 else ''} "
             f"running at {core_r:+.2f}R. The trend book has {trend_count} "
             f"trade{'s' if trend_count != 1 else ''} at {trend_r:+.2f}R. {bw}")
    para3 = f"{tline_t} {tline_s}"
    return "\n\n".join([para1, para2, para3, tail])


# ── Tier 3: paper trade logging with a confirmation gate ─────────────────────

def cmd_trade(text: str, chat_id: str) -> str:
    """Parse '/trade SYMBOL LONG|SHORT PRICE', stage a pending PAPER bracket."""
    parts = text.split()
    if len(parts) != 4:
        return "Usage: /trade SYMBOL LONG|SHORT PRICE   (e.g. /trade SOLUSDT LONG 72.87)"
    _, sym, side, price_s = parts
    sym, side = sym.upper(), side.upper()
    if sym not in TOP_10_CRYPTO:
        return f"❌ Unknown symbol {sym}. Allowed: {', '.join(TOP_10_CRYPTO)}."
    if side not in ("LONG", "SHORT"):
        return "❌ Direction must be LONG or SHORT."
    try:
        price = float(price_s)
    except ValueError:
        return "❌ Price must be a number."
    if price <= 0:
        return "❌ Price must be positive."
    direction = 1.0 if side == "LONG" else -1.0
    stop = price * (1 - _STOP_PCT) if direction > 0 else price * (1 + _STOP_PCT)
    risk = abs(price - stop)
    target = price + 3.0 * risk * direction
    PENDING_TRADES[chat_id] = {"symbol": sym, "side": side, "direction": direction,
                               "price": price, "stop": stop, "target": target, "ts": time.time()}
    return ("⚠️ Paper trade:\n"
            f"{sym} {side} @ {_g(price)}\n"
            f"Stop: {_g(stop)} | Target: {_g(target)} (~3.0R)\n"
            "Reply /yes to log or /cancel to abort\n"
            "(expires in 60s)")


def cmd_yes(chat_id: str, journal: TradeJournal | None = None) -> str:
    """Confirm + log the pending paper trade. PAPER ONLY — never an exchange call."""
    pend = PENDING_TRADES.get(chat_id)
    if not pend:
        return "No pending trade. Use /trade first."
    if time.time() - pend["ts"] > _PENDING_TTL:
        PENDING_TRADES.pop(chat_id, None)
        return "⏱ Confirmation expired. Re-enter /trade to retry."
    alert = {"symbol": pend["symbol"], "direction": pend["direction"],
             "entry": pend["price"], "stop": pend["stop"], "target": pend["target"],
             "target_r": 3.0, "tf": "1h", "note": "Telegram manual entry",
             "setup": "tg_manual"}
    j = journal or TradeJournal()
    try:
        entry = inbox_entry(alert)
        p = log_alert(j, alert, entry["id"])          # host-local journal (instant)
    except Exception as e:  # noqa: BLE001 — never silently succeed on a write failure
        return f"❌ Failed to log trade: {type(e).__name__}: {e}"
    PENDING_TRADES.pop(chat_id, None)
    if p is None:
        return f"⚠️ Not logged — already in a trade on {pend['symbol']} 1h."
    pushed = push_inbox_entry(entry)                  # durable -> Action ingests & scores
    tail = "" if pushed else " (host-local only — set KUDBEE_GH_TOKEN to score it)"
    return f"✅ Paper trade logged: {pend['symbol']} {pend['side']} @ {_g(pend['price'])} | #tg_manual{tail}"


def cmd_cancel(chat_id: str) -> str:
    PENDING_TRADES.pop(chat_id, None)
    return "🚫 Trade cancelled."


# ── TR Level Intelligence (read-only D1 lookups) ─────────────────────────────

def _fmt(val) -> str:
    """Format a price level for Telegram."""
    if val is None:
        return "—"
    try:
        return f"{float(val):.4f}"
    except (TypeError, ValueError):
        return str(val)


def cmd_levels(text: str) -> str:
    """/levels SYMBOL — today's full TR level grid (latest row for the symbol).

    Reads from Cloudflare D1 when provisioned; falls back to the local engine
    snapshot (data/levels_snapshot.json, written each scan) because D1 is not yet
    provisioned (CROSSROADS X2 / MEMORY §67)."""
    parts = text.strip().split()
    if len(parts) < 2:
        return "Usage: /levels SYMBOL (e.g. /levels SOLUSDT or /levels btc)"
    symbol = normalize_symbol(parts[1])
    if symbol is None:
        return f"❌ Unknown symbol '{parts[1]}'. Try e.g. /levels BTCUSDT."

    row = local_store.get_levels_latest(symbol)
    if row is None:
        try:
            rows = d1_query(
                "SELECT * FROM daily_levels WHERE symbol = ? "
                "ORDER BY recorded_at DESC LIMIT 1", [symbol])
        except Exception:  # noqa: BLE001 — D1 outage must not 500 the webhook
            rows = []
        if rows:
            row = rows[0]
    if row is None:
        return (f"No level data for {symbol} yet. Levels are captured on the next "
                f"paper scan (hourly) — it needs at least one completed scan.")

    r = row
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    dow = r.get("day_of_week")
    dow_txt = days[int(dow)] if dow is not None else "—"
    cloud = r.get("ema_cloud_pos")
    cloud_txt = ("↑ above" if cloud == 1 else "↓ below" if cloud == -1 else "→ inside")
    prev = "🟢" if r.get("prev_day_color") == 1 else "🔴"
    return (
        f"📊 TR Levels — {symbol} ({r['date']})\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"M5: {_fmt(r['mlevel_m5'])}  R3: {_fmt(r['pivot_r3'])}\n"
        f"M4: {_fmt(r['mlevel_m4'])}  R2: {_fmt(r['pivot_r2'])}\n"
        f"M3: {_fmt(r['mlevel_m3'])}  R1: {_fmt(r['pivot_r1'])}\n"
        f"PP: {_fmt(r['pivot_pp'])}\n"
        f"M2: {_fmt(r['mlevel_m2'])}  S1: {_fmt(r['pivot_s1'])}\n"
        f"M1: {_fmt(r['mlevel_m1'])}  S2: {_fmt(r['pivot_s2'])}\n"
        f"M0: {_fmt(r['mlevel_m0'])}  S3: {_fmt(r['pivot_s3'])}\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"Daily Open:  {_fmt(r['daily_open'])}\n"
        f"Asia H/L:    {_fmt(r['asian_high'])} / {_fmt(r['asian_low'])}\n"
        f"Brinks(LDN): {_fmt(r['brinks_high'])} / {_fmt(r['brinks_low'])}\n"
        f"Brinks(NY):  {_fmt(r['ny_brinks_high'])} / {_fmt(r['ny_brinks_low'])}\n"
        f"ADR H/L:     {_fmt(r['adr_high'])} / {_fmt(r['adr_low'])}\n"
        f"PDH/PDL:     {_fmt(r['pdh'])} / {_fmt(r['pdl'])}\n"
        f"EMA 5/13/50: {_fmt(r['ema_5'])} / {_fmt(r['ema_13'])} / {_fmt(r['ema_50'])}\n"
        f"Cloud: {cloud_txt}\n"
        f"DOW: {dow_txt}  Prev day: {prev}"
    )


def cmd_history(text: str) -> str:
    """/history SYMBOL — daily open + Asia H/L + PP for the last 7 days.

    Local-store fallback (data/levels_snapshot.json) when D1 is unprovisioned."""
    parts = text.strip().split()
    if len(parts) < 2:
        return "Usage: /history SYMBOL"
    symbol = normalize_symbol(parts[1])
    if symbol is None:
        return f"❌ Unknown symbol '{parts[1]}'. Try e.g. /history BTCUSDT."

    all_rows = local_store.get_levels(symbol)
    rows = sorted(all_rows, key=lambda r: r.get("date", ""))[-7:] if all_rows else []
    if not rows:
        try:
            rows = d1_query(
                "SELECT date, daily_open, asian_high, asian_low, pdh, pdl, "
                "pivot_pp, prev_day_color, day_of_week FROM daily_levels "
                "WHERE symbol = ? GROUP BY date ORDER BY date DESC LIMIT 7", [symbol])
        except Exception:  # noqa: BLE001
            rows = []
    if not rows:
        return f"No history for {symbol} yet."

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    lines = [f"📅 Level History — {symbol}"]
    for r in rows:
        dow = r.get("day_of_week")
        dow_txt = days[int(dow)] if dow is not None else "—"
        color = "🟢" if r.get("prev_day_color") == 1 else "🔴"
        lines.append(
            f"{r['date']} {dow_txt} {color} | "
            f"Open:{_fmt(r['daily_open'])} "
            f"Asia:{_fmt(r['asian_high'])}/{_fmt(r['asian_low'])} "
            f"PP:{_fmt(r['pivot_pp'])}"
        )
    return "\n".join(lines)


_VECTOR_ICONS = {
    "bull_climax": "🟢▲",
    "bear_climax": "🔴▼",
    "bull_rising": "🟩↑",
    "bear_rising": "🟥↓",
}


def cmd_vectors(text: str) -> str:
    """/vectors SYMBOL — unrecovered vector candles (climax + rising magnets).

    Shows body-based zones (open/close, not wicks). Recovery requires BOTH sides
    of the body traded through — matching the canonical TR rule."""
    parts = text.strip().split()
    if len(parts) < 2:
        return "Usage: /vectors SYMBOL"
    symbol = normalize_symbol(parts[1])
    if symbol is None:
        return f"❌ Unknown symbol '{parts[1]}'. Try e.g. /vectors BTCUSDT."

    rows = local_store.get_vectors(symbol)
    if not rows:
        try:
            rows = d1_query(
                "SELECT candle_type, candle_high, candle_low, body_open, body_close, "
                "days_open, candle_time FROM unrecovered_vectors "
                "WHERE symbol = ? AND active = 1 ORDER BY days_open DESC LIMIT 10", [symbol])
        except Exception:  # noqa: BLE001
            rows = []
    if not rows:
        return f"✅ No unrecovered vectors for {symbol}."

    climax = [r for r in rows if "climax" in (r.get("candle_type") or "")]
    rising = [r for r in rows if "rising" in (r.get("candle_type") or "")]
    lines = [f"🧲 Unrecovered Vectors — {symbol}"]
    for r in rows:
        ctype = r.get("candle_type") or "?"
        icon = _VECTOR_ICONS.get(ctype, "•")
        body = [v for v in (r.get("body_open"), r.get("body_close")) if v is not None]
        bt = r.get("body_top") or (max(body) if body else r.get("candle_high"))
        bb = r.get("body_bot") or (min(body) if body else r.get("candle_low"))
        zone = f"{_fmt(bb)}–{_fmt(bt)}"
        days_open = r.get("days_open")
        days_txt = f"{days_open}d" if days_open is not None else "—"
        label = ctype.replace("_", " ").title()
        lines.append(f"{icon} {label} @ {zone} | {days_txt} | {str(r.get('candle_time'))[:10]}")
    lines.append(f"\nClimax: {len(climax)}  Rising: {len(rising)}  Total: {len(rows)}")
    lines.append("Zone = candle body · recovery = both sides traded through")
    return "\n".join(lines)


def cmd_brief(journal: TradeJournal) -> str:
    """/brief — compact agent-style intelligence snapshot."""
    try:
        brief_path = Path("data/agent_brief.json")
        if not brief_path.exists():
            return "No agent brief yet — runs after the next scan."
        data = json.loads(brief_path.read_text())
        active = data.get("active_trades", [])
        n_open = sum(t.get("status") == "open" for t in active)
        lines = [
            "⬡ KUDBEE QUANT — Agent Brief",
            f"As of {data.get('generated_utc', '?')[:16]} UTC",
            f"Open: {n_open}  |  Pending: {len(active) - n_open}",
        ]
        for label, key in (("Last 7 days", "last_7d"), ("Current rules", "current_rules")):
            st = data.get("results", {}).get(key) or {}
            if st.get("closed"):
                lines.append(
                    f"{label}: {st['closed']} closed, {st['win_rate']:.0%} win, "
                    f"{st['avg_r_after_fees']:+.3f}R/trade after fees")
        hours = data.get("scans", {}).get("hours_scanned_last_24")
        if hours is not None:
            lines.append(f"Scans: {hours} of the last 24 hours")
        return "\n".join(lines)
    except Exception as e:  # noqa: BLE001
        return f"⚠️ Brief unavailable: {type(e).__name__}"


def cmd_help() -> str:
    return ("Kudbee commands (paper-only):\n"
            "/status — open positions + unrealized R\n"
            "/score — today's closed trades\n"
            "/positions — full open book\n"
            "/brief — compact intelligence snapshot\n"
            "/trades — full detail and reasons for each open trade\n"
            "/strategy — the rules, why, what tests show, Tino quote\n"
            "/gates — manual-pause, drawdown breaker + feature toggles\n"
            "/recap — weekly performance recap (by-day + top trades)\n"
            "/pnl 7d|30d — realized R over the last N days\n"
            "/scan — trigger a fresh scan now\n"
            "/summary — force the hourly summary now\n"
            "/pause — halt new entries (admin)\n"
            "/resume — re-enable trading (admin)\n"
            "/enable FEATURE — turn a notification feature on (admin)\n"
            "/disable FEATURE — turn it off (admin)\n"
            "/levels SYMBOL — full TR level grid (M0-M5, PP, Asia, Brinks, EMA)\n"
            "/history SYMBOL — daily open + Asia H/L for last 7 days\n"
            "/vectors SYMBOL — unrecovered vectors (climax + rising magnets)\n"
            "/trade SYMBOL LONG|SHORT PRICE — log a paper trade (confirmation required)\n"
            "/yes — confirm pending trade\n"
            "/cancel — cancel pending trade\n"
            "/help — this menu")


# ── Tier 1.5: gates, P&L, and admin controls (pause / feature toggles) ───────

def _admin_ids() -> set[str]:
    """Chat ids allowed to run the mutating commands. Defaults to the owner chat
    when ``TELEGRAM_ADMIN_CHAT_IDS`` is unset."""
    raw = os.environ.get("TELEGRAM_ADMIN_CHAT_IDS", "").strip()
    if raw:
        return {x.strip() for x in raw.split(",") if x.strip()}
    owner = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    return {owner} if owner else set()


def _persist_to_repo(path: str) -> str:
    """Best-effort: commit ``path`` to the repo via the GitHub contents API so the
    hourly cron (a separate machine from this webhook) honors a phone-set flag.
    Fail-open — returns a short note; never raises."""
    token = os.environ.get("KUDBEE_GH_TOKEN", "")
    if not token:
        return "  (host-local — set KUDBEE_GH_TOKEN to sync it to the bot)"
    repo = os.environ.get("KUDBEE_GH_REPO", "KudbeeZero/Kudbee-Quant-Bot-v1.0")
    branch = os.environ.get("KUDBEE_GH_BRANCH", "main")
    try:
        import base64

        import requests
        content = Path(path).read_text()
        url = f"{_GH_API}/repos/{repo}/contents/{path}"
        headers = {"Authorization": f"Bearer {token}",
                   "Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28"}
        cur = requests.get(url, headers=headers, params={"ref": branch}, timeout=8)
        sha = cur.json().get("sha") if cur.status_code == 200 else None
        body = {"message": f"control: update {path} [skip ci]",
                "content": base64.b64encode(content.encode()).decode(),
                "branch": branch}
        if sha:
            body["sha"] = sha
        r = requests.put(url, headers=headers, json=body, timeout=8)
        return "" if r.status_code in (200, 201) else f"  (sync failed: {r.status_code})"
    except Exception as e:  # noqa: BLE001
        return f"  (sync error: {type(e).__name__})"


def cmd_gates(journal: TradeJournal) -> str:
    """Show the manual-pause state, the drawdown breaker, and the notification toggles.
    Read-only and network-free (kept well under the webhook's 3s budget)."""
    from . import control
    from .config.feature_toggles import all_flags
    lines = ["⚙️ Gates & toggles"]
    st = control.status()
    lines.append(f"Manual pause: {'🔴 PAUSED' if st['manual_pause'] else '🟢 active'}")
    try:
        from .risk.drawdown_guard import DrawdownGuard
        g = DrawdownGuard()
        g.update(journal.predictions, persist=False)
        lines.append(g.status_message())
    except Exception:  # noqa: BLE001
        lines.append("Drawdown breaker: n/a")
    lines.append("Notification features:")
    for k, v in all_flags().items():
        lines.append(f"  {'✅' if v else '⬜'} {k}")
    lines.append("(/enable FEATURE · /disable FEATURE · /pause · /resume)")
    return "\n".join(lines)


def _set_feature(text: str, value: bool) -> str:
    from .config.feature_toggles import KNOWN_FLAGS, set_flag
    parts = text.split()
    opts = ", ".join(KNOWN_FLAGS)
    if len(parts) < 2:
        return f"Usage: {'/enable' if value else '/disable'} FEATURE  (one of: {opts})"
    name = parts[1].lower()
    if name not in KNOWN_FLAGS:
        return f"Unknown feature {name!r}. Options: {opts}"
    try:
        set_flag(name, value)
    except Exception as e:  # noqa: BLE001
        return f"❌ Could not set {name}: {type(e).__name__}"
    note = _persist_to_repo("data/feature_flags.json")
    return f"{'✅ enabled' if value else '⬜ disabled'} {name}.{note}"


def cmd_enable(text: str) -> str:
    return _set_feature(text, True)


def cmd_disable(text: str) -> str:
    return _set_feature(text, False)


def cmd_pause(since: str | None = None) -> str:
    from . import control
    control.set_paused(True, reason="Telegram /pause", since=since)
    note = _persist_to_repo("data/control.json")
    return "🔴 Trading PAUSED — new entries halted. Send /resume to re-enable." + note


def cmd_resume() -> str:
    from . import control
    control.set_paused(False)
    note = _persist_to_repo("data/control.json")
    return "🟢 Trading RESUMED." + note


def cmd_recap(text: str, journal: TradeJournal) -> str:
    """/recap — the weekly performance recap (net R, win rate, by-day, top trades)."""
    try:
        from .notifications.recap import format_weekly_recap
        return format_weekly_recap(journal)
    except Exception as e:  # noqa: BLE001
        return f"⚠️ Recap unavailable: {type(e).__name__}"


def cmd_pnl(text: str, journal: TradeJournal) -> str:
    """/pnl 7d|30d — realized R, win rate and trade count over the last N days."""
    parts = text.split()
    days = 7
    if len(parts) >= 2:
        m = re.match(r"(\d+)", parts[1])
        if m:
            days = max(1, int(m.group(1)))
    import datetime
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    rows = []
    for row in journal.resolved_series():
        try:
            t = datetime.datetime.fromisoformat(str(row["t"]).replace("Z", "+00:00"))
            if t.tzinfo is None:
                t = t.replace(tzinfo=datetime.timezone.utc)
        except Exception:  # noqa: BLE001
            continue
        if t >= cutoff and row.get("r") is not None:
            rows.append(float(row["r"]))
    if not rows:
        return f"No closed trades in the last {days}d."
    total = sum(rows)
    wins = sum(1 for r in rows if r > 0)
    return (f"📈 Last {days}d: {total:+.2f}R on {len(rows)} closed "
            f"({wins}W / {len(rows) - wins}L, {wins / len(rows) * 100:.0f}% win)")


# ── webhook glue (gate 1 + dispatch + reply) ─────────────────────────────────

# Commands that change state — restricted to TELEGRAM_ADMIN_CHAT_IDS (a subset of the
# chat-id whitelist; defaults to the owner chat).
_ADMIN_CMDS = {"/pause", "/resume", "/enable", "/disable"}


def dispatch(text: str, chat_id: str, journal: TradeJournal | None = None) -> str:
    """Route a '/command ...' line to its handler and return the reply text.

    Accepts an optional ``/back`` prefix (``/back status`` == ``/status``) — the
    owner often types it expecting a "go back / re-run" semantics; it is stripped
    so the command still resolves instead of hitting the Unknown-command branch.
    """
    j = journal or TradeJournal()
    parts = text.split()
    if not parts:
        return "Unknown command. Try /help."
    cmd = parts[0].lower().split("@")[0]      # tolerate /cmd@botname
    if cmd.startswith("/back") and len(parts) > 1:
        # Re-route "/back status" -> "/status" (keep the rest of the line intact).
        cmd = parts[1].lower().split("@")[0]
        text = " ".join(parts[1:])
    if cmd in _ADMIN_CMDS and chat_id not in _admin_ids():
        return "⛔ Admin only (set TELEGRAM_ADMIN_CHAT_IDS to allow this chat)."
    table = {
        "/status": lambda: cmd_status(j),
        "/score": lambda: cmd_score(j),
        "/positions": lambda: cmd_positions(j),
        "/brief": lambda: cmd_brief(j),
        "/trades": lambda: cmd_trades(j),
        "/strategy": lambda: strategy_text(),
        "/gates": lambda: cmd_gates(j),
        "/recap": lambda: cmd_recap(text, j),
        "/pnl": lambda: cmd_pnl(text, j),
        "/scan": lambda: cmd_scan(chat_id),
        "/summary": lambda: cmd_summary(),
        "/levels": lambda: cmd_levels(text),
        "/history": lambda: cmd_history(text),
        "/vectors": lambda: cmd_vectors(text),
        "/trade": lambda: cmd_trade(text, chat_id),
        "/yes": lambda: cmd_yes(chat_id, j),
        "/cancel": lambda: cmd_cancel(chat_id),
        "/pause": lambda: cmd_pause(),
        "/resume": lambda: cmd_resume(),
        "/enable": lambda: cmd_enable(text),
        "/disable": lambda: cmd_disable(text),
        "/help": lambda: cmd_help(),
    }
    return table.get(cmd, lambda: "Unknown command. Try /help.")()


def handle_update(body: dict, *, journal: TradeJournal | None = None, sender=None) -> str | None:
    """Gate 1 (chat-id whitelist) + dispatch + send the reply. Returns the reply
    text (or None if dropped). The webhook-secret gate (Gate 2) lives in api.py."""
    message = body.get("message") or body.get("edited_message") or {}
    chat_id = str((message.get("chat") or {}).get("id", ""))
    text = (message.get("text") or "").strip()
    if not chat_id or chat_id != os.environ.get("TELEGRAM_CHAT_ID", ""):
        return None                                   # silent drop — not the owner
    if not text.startswith("/"):
        return None
    reply = dispatch(text, chat_id, journal=journal)
    (sender or send_telegram)(reply)
    return reply
