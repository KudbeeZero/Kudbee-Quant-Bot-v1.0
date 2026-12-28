"""A let-run target below entry (short) or above it (long) is shown as 'none', never as a price (§133)."""
from kudbee_quant.notifications import explain, notify as nt


def test_target_on_the_profit_side_is_shown_as_a_price():
    assert explain.target_text(7.48, 7.0, -1.0) == "7"
    assert explain.target_text(7.48, 8.0, 1.0) == "8"


def test_target_on_the_losing_side_is_none():
    assert explain.target_text(7.48, -3.806, -1.0) == explain.NO_TARGET
    assert explain.target_text(7.48, 11.0, -1.0) == explain.NO_TARGET
    assert explain.target_text(7.48, None, 1.0) == explain.NO_TARGET


def test_open_alert_shows_none_for_let_run_and_price_for_normal_short(monkeypatch):
    sent = []
    monkeypatch.setattr(nt, "send_telegram", lambda t, *a, **k: sent.append(t) or True)
    base = {"symbol": "LINKUSDT", "direction": "SHORT", "timeframe": "1h", "entry_price": 7.48,
            "stop_price": 7.594, "book": "let-run", "setup": "confluence_r_50pct_tf_run"}
    nt.notify_trade_opened("", "", {**base, "target_price": -3.806})
    assert "Target   none" in sent[-1] and "-3.806" not in sent[-1]
    nt.notify_trade_opened("", "", {**base, "target_price": 7.48 - 3 * 0.114})
    assert "Target   $" in sent[-1]


def test_trade_and_hourly_details_use_the_same_label():
    class P:  # minimal stand-in for a Prediction
        id, symbol, direction, timeframe, status = "9c4db976", "LINKUSDT", -1.0, "1h", "pending"
        entry, stop, target, setup, factors, zone_ahead, signal_price = 7.48, 7.594, -3.806, "x", None, None, None
        created_at = "2026-12-28T11:03:08+00:00"
        fill_deadline_days = 0.5
        deadline = "2026-12-29T11:03:08+00:00"
        kind = "bracket"
        note = None
    assert "Target none" in explain.trade_detail(P())
    assert "Target none" in explain.hourly_detail([P()], {}, 0)
