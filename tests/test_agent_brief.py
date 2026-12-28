"""Files written for AI agents (§101): after-fee numbers, nothing double-counted."""
from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timedelta, timezone

import pytest

from kudbee_quant import agent_brief as ab
from kudbee_quant.journal import Prediction, TradeJournal, net_outcome_r

NOW = datetime(2026, 12, 25, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def journal(tmp_path):
    j = TradeJournal(path=tmp_path / "j.json", client=object())

    def add(setup, r=None, days=1.0, status=None, **kw):
        t = (NOW - timedelta(days=days)).isoformat()
        d = dict(symbol="BTCUSDT", kind="bracket", level=100.0, entry=100.0, stop=98.5, target=104.5,
                 direction=1.0, target_r=3.0, deadline_days=1.0, timeframe="1h", setup=setup,
                 created_at=t)
        if r is not None:
            d.update(status="hit" if r > 0 else "miss", outcome_r=r, resolved_at=t)
        j.add(Prediction(**{**d, **({"status": status} if status else {}), **kw}))
    add("confluence_r_50pct_tf", 3.0)
    add("confluence_r_50pct_tf_cts", 3.0)                    # same signal, second book
    add("confluence_r_60pct_tf", -1.0, days=20)
    add("confluence_r_50pct_tf", -1.0, days=190)             # before the current rules
    add("confluence_r_50pct_tf_run", 30.0)                   # side test
    add("confluence_r_60pct_tf", pending_limit=True)
    add("confluence_r_60pct_tf", status="cancelled", pending_limit=True)
    return j


def test_windows_fees_and_side_test(journal):
    b = ab.build(journal, now=NOW)
    r = b["results"]
    assert [r[k]["closed"] for k in ("last_7d", "last_30d", "current_rules", "all_time")] == [2, 3, 3, 4]
    assert r["last_7d"]["unique_signals"] == 1
    assert r["all_time"]["total_r_before_fees"] == 4.0
    main = [p for p in journal.predictions if p.outcome_r is not None and "_run" not in p.setup]
    assert r["all_time"]["total_r_after_fees"] == round(sum(net_outcome_r(p) for p in main), 2)
    assert r["all_time"]["total_r_after_fees"] < 4.0
    assert b["test_book_let_winners_run"]["closed"] == 1
    assert set(b["current_rules_by"]["confluence_pct"]) == {"50", "60"}
    assert len(b["active_trades"]) == 1
    json.dumps(b)


def test_markdown_and_csv(journal):
    b = ab.build(journal, now=NOW, scans=ab.scan_stats(
        ["2026-12-25T09:02:00+00:00", "2026-12-25T09:40:00+00:00", "2026-12-23T09:00:00+00:00"], NOW))
    md = ab.to_markdown(b)
    assert "scanned in 1 of the last 24 hours and 2 of the last 72" in md
    assert f"`{b['active_trades'][0]['id']}` BTCUSDT long (core)" in md
    assert "limit order not filled yet" in md
    rows = list(csv.DictReader(io.StringIO(ab.to_csv(journal))))
    assert len(rows) == 7
    assert rows[0]["result_r_before_fees"] == "3.0" and float(rows[0]["result_r_after_fees"]) < 3


def test_empty_journal_and_write(tmp_path):
    j = TradeJournal(path=tmp_path / "none.json", client=object())
    paths = ab.write(j, tmp_path / "out")
    assert [p.name for p in paths] == ["agent_brief.json", "agent_brief.md", "trades.csv",
                                        "track-record.json"]
    assert "None." in paths[1].read_text()


def test_telegram_alerts_show_the_same_id(journal, monkeypatch):
    from kudbee_quant.notifications import notify as nt
    from kudbee_quant.telegram_commands import _position_lines
    from kudbee_quant.notifications.trade_tracker import format_trade_update
    sent = []
    monkeypatch.setattr(nt, "send_telegram", lambda t, *a, **k: sent.append(t) or True)
    won = journal.predictions[0]
    pending = next(p for p in journal.predictions if p.status == "pending")
    assert nt.notify_trade_opened("", "", nt._open_alert_dict(pending))
    assert nt.notify_trade_closed("", "", nt._close_alert_dict(won))
    assert sent[0].endswith(f"Trade ID: {pending.id}") and sent[1].endswith(f"Trade ID: {won.id}")
    assert f"#{pending.id}" in nt.format_trades_opened([pending])
    assert f"#{won.id}" in nt.format_trades_resolved([won])
    assert f"#{won.id}" in format_trade_update(won, {})
    assert _position_lines({}, journal)[0].startswith(f"[{pending.id}] ")
    from kudbee_quant.notifications import events as ev
    was = {"trades": {pending.id: {"symbol": "BTCUSDT", "status": "pending"}}}
    now = {"trades": {pending.id: {"symbol": "BTCUSDT", "status": "open"}}}
    assert ev.format_event(ev.diff_events(was, now)[0]).endswith(f"Trade ID: {pending.id}")


def test_public_record_hides_levels_and_tracks_drawdown(journal):
    d = ab.public_record(journal, now=NOW)
    assert d["totals"]["closed"] == 3                  # current rules, no side test
    assert d["curve"][-1]["total_r"] == d["totals"]["total_r_after_fees"]
    assert d["totals"]["max_drawdown_r"] >= 0
    assert d["active"]
    text = json.dumps(d)
    assert not any(k in text for k in ('"entry"', '"stop"', '"target"', '"id"', "factors"))


def test_cancelled_trades_say_why_they_are_not_losses(journal):
    from kudbee_quant.notifications import notify as nt
    cancelled = next(p for p in journal.predictions if p.status == "cancelled")
    msg = nt.format_trades_resolved([cancelled])
    assert "entry never reached" in msg
    assert "no trade was opened" in msg and "0R, not a loss" in msg
    won = next(p for p in journal.predictions if p.status == "hit")
    hit = nt.format_trades_resolved([won])
    assert "no trade was opened" not in hit and "entry never reached" not in hit
