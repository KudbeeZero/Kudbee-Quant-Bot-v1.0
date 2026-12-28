"""Stops in the fill candle count, and time exits do not depend on when the scan ran (§121)."""
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from kudbee_quant.journal import Prediction, TradeJournal

NOW = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)


class _Client:
    def __init__(self, start, bars):
        self.start, self.bars = start, bars

    def klines(self, symbol, interval="1h", limit=1000):
        ts = pd.date_range(self.start, periods=len(self.bars), freq="h")
        hi, lo, cl = zip(*self.bars)
        return pd.DataFrame({"timestamp": ts, "open": cl, "high": hi, "low": lo, "close": cl, "volume": 1.0})


def _run(tmp_path, hours_ago, bars, strict):
    # Short: limit 100, stop 101, target 97, 24 hours. First bar is the hour after the order.
    made = NOW - timedelta(hours=hours_ago) + timedelta(minutes=2)
    p = Prediction(symbol="X", kind="bracket", level=100, entry=100, stop=101, target=97, direction=-1.0,
                   target_r=3.0, deadline_days=1.0, pending_limit=True, strict_exits=strict, setup="c",
                   created_at=made.isoformat())
    j = TradeJournal(path=tmp_path / f"{strict}{hours_ago}{len(bars)}.json",
                     client=_Client(made.replace(minute=0) + timedelta(hours=1), bars))
    j.add(p)
    j.check_open()
    return j.predictions[0]


@pytest.mark.parametrize("strict,status", [(True, "miss"), (False, "open")])
def test_stop_in_the_fill_candle(tmp_path, strict, status):
    p = _run(tmp_path, 5, [(101.5, 99, 99.5), (99.6, 99, 99.2)], strict)
    assert p.status == status and p.outcome_r == (-1.0 if strict else None)


def test_late_scan_records_the_same_time_exit(tmp_path):
    day = [(100.2, 99.5, 99.8)] + [(99.9, 99, 99.5)] * 22      # closes by the 24h deadline at 99.5
    on_time = _run(tmp_path, 24, day, True)
    # Nobody scanned for ten more hours, and price then ran to the target.
    late = _run(tmp_path, 34, day + [(99, 96, 96.5)] * 10, True)
    assert (late.status, late.outcome_r) == ("hit", 0.5)
    assert on_time.status == "open" or on_time.outcome_r == 0.5
    assert _run(tmp_path, 34, day + [(99, 96, 96.5)] * 10, False).outcome_r == 3.0


def test_fill_window_does_not_depend_on_the_second_of_the_scan(tmp_path):
    """12 hours from 10:02 ends at 22:02. The 22:00 candle only touches it for two minutes."""
    late_fill = [(99.5, 99, 99.2)] * 11 + [(100.5, 99, 99.5), (99.6, 99, 99.2)]
    for strict, status in ((True, "cancelled"), (False, "open")):
        made = NOW - timedelta(hours=14) + timedelta(minutes=2)
        p = Prediction(symbol="X", kind="bracket", level=100, entry=100, stop=101, target=97, direction=-1.0,
                       target_r=3.0, deadline_days=1.0, fill_deadline_days=0.5, pending_limit=True, strict_exits=True,
                       strict_fill=strict, setup="c", created_at=made.isoformat())
        j = TradeJournal(path=tmp_path / f"{strict}.json",
                         client=_Client(made.replace(minute=0) + timedelta(hours=1), late_fill))
        j.add(p)
        j.check_open()
        assert j.predictions[0].status == status
