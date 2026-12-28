"""The component audit sees what the live scan sees (§130)."""
import numpy as np
import pandas as pd

from scripts import component_audit as ca


def test_window_ema_equals_an_ema_of_only_the_latest_window():
    close = pd.Series(100 + np.random.default_rng(1).normal(0, 1, 900).cumsum())
    fast = ca.window_ema(close, span=800, window=599)
    for t in (598, 700, 899):
        slow = close.iloc[t - 598:t + 1].ewm(span=800, adjust=False).mean().iloc[-1]
        assert np.isclose(fast[t], slow)
        assert t == 598 or not np.isclose(fast[t], close.iloc[:t + 1].ewm(span=800, adjust=False).mean().iloc[-1])


def test_gap_states_go_fresh_partly_used_then_traded_through():
    #            0    1    2 (bull gap 11..13)  3    4 enters  5 through  6
    low = np.array([9.0, 11.0, 13.0, 14.0, 12.0, 10.0, 12.0])
    high = np.array([11.0, 14.0, 15.0, 15.0, 14.0, 12.0, 14.0])
    touched, _, state, _ = ca.gap_states(low, high)
    assert state[2] == -1                       # the gap's own third candle does not count
    assert state[3] == 0 and not touched[3]
    assert state[4] == 0 and touched[4]         # first entry is into a fresh gap
    assert state[5] == 1 and touched[5]         # partly used by candle 4
    assert state[6] == 2                        # candle 5 traded below the gap


def _five_minute(rows):
    start = pd.Timestamp("2026-01-05T11:00Z")
    out = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    out["timestamp"] = [start + pd.Timedelta(minutes=5 * i) for i in range(len(out))]
    return out


def test_an_order_already_passed_fills_at_market_only_when_asked():
    n = 40
    df = pd.DataFrame({"close": [100.0] * n})
    time = pd.date_range("2026-01-05T10:00Z", periods=n, freq="h").to_numpy().astype("datetime64[ns]").astype(np.int64)
    s = {"atr": np.full(n, 4.0), "time": time}                  # limit 99, stop 93, target 117
    m5 = _five_minute([(97.0, 97.5, 96.5, 97.0)] + [(97.0, 118.0, 96.8, 117.5)] * 400)
    at_limit = ca.five_minute_orders(df, s, m5, 0)(0, 1)
    at_market = ca.five_minute_orders(df, s, m5, 0, at_market=True)(0, 1)
    assert at_limit[:2] == (True, 3.0)
    assert at_market[1] == 3.0 + 2.0 / 6.0


def test_holm_and_classification():
    assert np.allclose(ca.holm(np.array([0.01, 0.04, 0.03])), [0.03, 0.06, 0.06])
    row = {"filled": 1000, "base_filled": 1000, "d_dev": -0.1, "d_val": -0.1, "d_later": -0.1, "p_holm": 0.01,
           "d_stress": -0.1, "coins_up": 2, "coins": 10, "years_up": 1, "years": 8, "d_normalised": -0.01,
           "orders_changed": 0.5, "lo": -0.15, "hi": -0.05}
    assert ca.classify(row) == "KEEP"
    assert ca.classify({**row, "d_val": 0.01}) == "INCONCLUSIVE"
    assert ca.classify({**row, "filled": 400}) == "INCONCLUSIVE"
