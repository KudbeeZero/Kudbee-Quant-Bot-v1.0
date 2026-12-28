"""Let-run ('_run') trades never show a placeholder price, reward or 99R anywhere (§133)."""
import re
from datetime import datetime, timedelta, timezone

import pytest

from kudbee_quant.notifications import explain, notify as nt
from kudbee_quant.notifications import trade_tracker as tt
from kudbee_quant.notifications.runner_display import NO_PROFIT_TARGET, RUNNER_EXIT, is_runner

RUN = "confluence_r_50pct_tf_run"
ORD = "confluence_r_50pct_tf"
PLACEHOLDERS = [-3.806, 0.0, 11.0]   # negative, zero, and the wrong-side price of the 99R stand-in


class P:  # stand-in for a Prediction with what the message builders read
    def __init__(self, setup, direction, entry, stop, target, status="pending"):
        self.id, self.symbol, self.timeframe, self.status = "abc12345", "LINKUSDT", "1h", status
        self.direction, self.entry, self.stop, self.target = direction, entry, stop, target
        self.setup, self.kind, self.note, self.factors, self.zone_ahead = setup, "bracket", None, None, None
        self.signal_price = None
        self.created_at = "2026-12-28T11:03:08+00:00"  # stored as ISO text, as the journal does
        self.deadline_days = 3.0 if setup == RUN else 1.0
        self.fill_deadline_days, self.target_r, self.tp1, self.tp1_filled_at = 0.5, 99.0 if setup == RUN else 3.0, None, None
        self.pending_limit, self.filled_at, self.be_after_tp1 = status == "pending", None, False

    @property
    def deadline(self):  # same rule as Prediction.deadline
        return datetime.fromisoformat(self.created_at) + timedelta(days=self.deadline_days)


def _alert(setup, entry, stop, target, side="SHORT"):
    return {"symbol": "LINKUSDT", "direction": side, "timeframe": "1h", "entry_price": entry,
            "stop_price": stop, "target_price": target, "book": "let-run" if is_runner(setup) else "trend", "setup": setup}


def _sent(monkeypatch):
    sent = []
    monkeypatch.setattr(nt, "send_telegram", lambda t, *a, **k: sent.append(t) or True)
    return sent


@pytest.mark.parametrize("target", PLACEHOLDERS)
def test_runner_short_placeholder_is_never_shown_as_a_price(monkeypatch, target):
    p = P(RUN, -1.0, 7.48, 7.594, target)
    detail = explain.trade_detail(p)
    assert NO_PROFIT_TARGET in detail and RUNNER_EXIT in detail
    assert f"Target {target:.6g}" not in detail and f"Target {target}" not in detail
    assert "Reward" not in detail and "99" not in detail
    sent = _sent(monkeypatch)
    nt.notify_trade_opened("", "", _alert(RUN, 7.48, 7.594, target, "SHORT"))
    assert NO_PROFIT_TARGET in sent[-1] and RUNNER_EXIT in sent[-1]
    assert "99R" not in sent[-1] and f"${target:.6g}" not in sent[-1]


def test_runner_long_placeholder_is_never_shown_as_a_price(monkeypatch):
    p = P(RUN, 1.0, 7.48, 7.366, 7.48 + 99 * 0.114)
    assert NO_PROFIT_TARGET in explain.trade_detail(p)
    sent = _sent(monkeypatch)
    nt.notify_trade_opened("", "", _alert(RUN, 7.48, 7.366, 7.48 + 99 * 0.114, "LONG"))
    assert NO_PROFIT_TARGET in sent[-1] and "99R" not in sent[-1]


def test_runner_with_missing_target_is_described_the_same_way(monkeypatch):
    assert NO_PROFIT_TARGET in explain.trade_detail(P(RUN, -1.0, 7.48, 7.594, None))
    sent = _sent(monkeypatch)
    nt.notify_trade_opened("", "", _alert(RUN, 7.48, 7.594, None))
    assert NO_PROFIT_TARGET in sent[-1]


def test_ordinary_3r_short_and_long_keep_their_price_and_reward(monkeypatch):
    short = P(ORD, -1.0, 7.48, 7.594, 7.48 - 3 * 0.114, status="open")
    long_ = P(ORD, 1.0, 7.48, 7.366, 7.48 + 3 * 0.114, status="open")
    for p in (short, long_):
        d = explain.trade_detail(p)
        assert NO_PROFIT_TARGET not in d and RUNNER_EXIT not in d
        assert "Reward 3.0R" in d
    sent = _sent(monkeypatch)
    nt.notify_trade_opened("", "", _alert(ORD, 7.48, 7.594, 7.48 - 3 * 0.114, "SHORT"))
    assert "Target   " in sent[-1] and "3.0R if right" in sent[-1] and NO_PROFIT_TARGET not in sent[-1]
    nt.notify_trade_opened("", "", _alert(ORD, 7.48, 7.366, 7.48 + 3 * 0.114, "LONG"))
    assert "3.0R if right" in sent[-1]


def test_hourly_detail_and_batched_opening_use_the_same_wording():
    runner = P(RUN, -1.0, 7.48, 7.594, -3.806)
    hourly = explain.hourly_detail([runner], {}, 0)
    assert NO_PROFIT_TARGET in hourly and RUNNER_EXIT in hourly and "99" not in hourly
    batched = nt.format_trades_opened([runner])
    assert NO_PROFIT_TARGET in batched and "time exit after 72 bars unless stopped" in batched
    assert "-3.806" not in batched and "99R" not in batched
    tgt = 7.48 - 3 * 0.114
    ordinary = nt.format_trades_opened([P(ORD, -1.0, 7.48, 7.594, tgt)])
    assert f"target {tgt:.6g} 3R" in ordinary and NO_PROFIT_TARGET not in ordinary


def test_trade_tracker_update_has_no_placeholder_for_runners(monkeypatch):
    p = P(RUN, -1.0, 7.48, 7.594, -3.806, status="open")
    text = tt.format_trade_update(p, {"time_in_trade_hours": 1.0, "unrealized_r": 0.2})
    assert NO_PROFIT_TARGET in text and "-3.806" not in text and "99" not in text


def test_no_99r_text_in_any_runner_message(monkeypatch):
    runner = P(RUN, -1.0, 7.48, 7.594, -3.806)
    sent = _sent(monkeypatch)
    nt.notify_trade_opened("", "", _alert(RUN, 7.48, 7.594, -3.806))
    texts = [explain.trade_detail(runner), *explain.hourly_detail([runner], {}, 0).splitlines(),
             nt.format_trades_opened([runner]), sent[-1]]
    for t in texts:
        assert not re.search(r"\b99\s?R\b|99R|\b99\.0\b", t), t


def test_signal_card_for_let_run_has_no_placeholder_target_or_99r():
    from kudbee_quant.notifications.card_builder import SignalEvent, build_signal_card
    run = SignalEvent(symbol="LINKUSDT", direction=-1.0, entry=7.48, stop=7.594, target=-3.806,
                      tp2_r=99.0, setup=RUN)
    text = build_signal_card(run)
    assert NO_PROFIT_TARGET in text and RUNNER_EXIT in text
    assert "-3.806" not in text and "99" not in text
    ordinary = SignalEvent(symbol="LINKUSDT", direction=-1.0, entry=7.48, stop=7.594,
                           target=7.138, tp2_r=3.0, setup=ORD)
    text = build_signal_card(ordinary)
    assert "7.138" in text and "(+3.0R)" in text and NO_PROFIT_TARGET not in text
