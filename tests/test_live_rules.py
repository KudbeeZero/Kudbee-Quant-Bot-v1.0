"""The backtest engine and the real paper journal must give the same answer for the same order (§124)."""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pytest

import kudbee_quant.journal.journal as J
from kudbee_quant.backtest.live_rules import entries_allowed, run_order

H = pd.Timedelta("1h")


class _Clock(datetime):
    at = None

    @classmethod
    def now(cls, tz=None):
        return cls.at


class _Feed:
    def __init__(self, bars):
        self.bars = bars

    def klines(self, symbol, interval="1h", limit=1000):
        return self.bars[self.bars.timestamp + H <= pd.Timestamp(_Clock.at)]       # closed candles only

    def minutes(self, symbol, start, end):
        """The first candle's range in its first minute, then flat at its open."""
        c = self.bars[self.bars.timestamp == start.floor("h")].iloc[0]
        ts = pd.date_range(start, end, freq="min", inclusive="left")
        m = pd.DataFrame({"timestamp": ts, "high": c.open, "low": c.open, "close": c.open})
        m.loc[0, ["high", "low"]] = [c.high, c.low]
        return m


def _market(seed, n=400):
    rng = np.random.default_rng(seed)
    close = 100 + np.cumsum(rng.normal(0, 0.8, n))
    open_ = np.r_[100.0, close[:-1]]
    return pd.DataFrame({"timestamp": pd.date_range("2026-03-02", periods=n, freq="h", tz="UTC"), "open": open_,
                         "high": np.maximum(open_, close) + rng.exponential(0.5, n),
                         "low": np.minimum(open_, close) - rng.exponential(0.5, n), "close": close})


def _journal_run(bars, t, d, limit, sd, tmp_path):
    made = bars.timestamp[t] + H + pd.Timedelta("2min")
    p = J.Prediction(symbol="X", kind="bracket", level=limit, entry=limit, stop=limit - d * sd,
                     target=limit + d * sd * 3, direction=d, target_r=3.0, deadline_days=1.0, fill_deadline_days=0.5,
                     pending_limit=True, first_hour_fill=True, strict_exits=True, strict_fill=True, setup="c",
                     created_at=made.isoformat())
    j = J.TradeJournal(path=tmp_path / "j.json", client=_Feed(bars))
    j.predictions = [p]
    j.save = lambda: None
    for k in range(2, 40):                     # one scan an hour, as in the workflow
        _Clock.at = (bars.timestamp[t] + k * H + pd.Timedelta("5min")).to_pydatetime()
        j.check_open()
        if p.status in ("hit", "miss", "cancelled"):
            return p.status, p.outcome_r, k - 1        # last candle whose scan still saw the order live
    raise AssertionError("never finished")


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_matches_the_journal(seed, tmp_path, monkeypatch):
    monkeypatch.setattr(J, "datetime", _Clock)
    bars, rng = _market(seed), np.random.default_rng(seed + 100)
    hi, lo, cl = (bars[c].to_numpy() for c in ("high", "low", "close"))
    kinds = set()
    for t in range(5, 340, 3):
        d, sd = float(rng.choice([-1, 1])), float(rng.choice([0.6, 1.5, 4.0]))
        limit = cl[t] - d * float(rng.choice([0.2, 1.0, 3.0]))
        filled, r, done = run_order(hi, lo, cl, t, d, limit, sd, 3.0)
        status, journal_r, offset = _journal_run(bars, t, d, limit, sd, tmp_path)
        assert filled == (status != "cancelled"), t
        if filled:
            assert journal_r == pytest.approx(r), t
        assert done - t == offset, (t, status)
        kinds.add((status, filled and abs(r) not in (1.0, 3.0)))
    assert {("cancelled", False), ("hit", False), ("miss", False), ("hit", True), ("miss", True)} <= kinds


def test_blocked_windows():
    assert not entries_allowed(pd.Timestamp("2026-12-25 17:00", tz="UTC"))     # Friday scan at 18:00
    assert entries_allowed(pd.Timestamp("2026-12-25 16:00", tz="UTC"))
    assert not entries_allowed(pd.Timestamp("2026-12-27 23:00", tz="UTC"))     # Monday scan at 00:00
    assert entries_allowed(pd.Timestamp("2026-12-28 01:00", tz="UTC"))
