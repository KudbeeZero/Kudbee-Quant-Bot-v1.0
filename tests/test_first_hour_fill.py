"""A fill in the rest of the hour an order is placed in must count (§120)."""
from datetime import datetime, timedelta, timezone

import pandas as pd

from kudbee_quant.journal import Prediction, TradeJournal
from kudbee_quant.journal.excursion import compute_excursion

HOUR = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=3)


def _frame(start, freq, bars):
    ts = pd.date_range(start, periods=len(bars), freq=freq)
    return pd.DataFrame({"timestamp": ts, "open": [b[2] for b in bars], "high": [b[0] for b in bars],
                         "low": [b[1] for b in bars], "close": [b[2] for b in bars], "volume": 1.0})


class _Client:
    """Hourly bars that never come back to the limit, plus scripted minutes."""
    def __init__(self, minutes, hourly):
        self.m, self.h = minutes, hourly

    def klines(self, symbol, interval="1h", limit=1000):
        return _frame(HOUR, "h", self.h)

    def minutes(self, symbol, start, end):
        if self.m is None:
            raise OSError("no data")
        return _frame(HOUR, "min", self.m)


FLAT = (99.5, 99.0, 99.2)
AWAY = [(101, 98, 99), (98.5, 98, 98.2), (98.2, 97.5, 98)]


def _run(tmp_path, minutes, hourly=AWAY, flag=True, **kw):
    # Short: limit 100, stop 101, target 97.
    p = Prediction(symbol="X", kind="bracket", level=100, entry=100, stop=101, target=97, direction=-1.0,
                   target_r=3.0, deadline_days=1.0, pending_limit=True, first_hour_fill=flag, setup="c",
                   created_at=(HOUR + timedelta(minutes=2, seconds=20)).isoformat(), **kw)
    j = TradeJournal(path=tmp_path / "j.json", client=_Client(minutes, hourly))
    j.add(p)
    j.check_open()
    return TradeJournal(path=tmp_path / "j.json", client=j.client)


def test_fill_in_first_hour_opens_the_trade_and_stays_open(tmp_path):
    j = _run(tmp_path, [FLAT] * 20 + [(100.1, 99.5, 99.8)] + [FLAT] * 39)
    p = j.predictions[0]
    assert p.status == "open" and p.filled_at == (HOUR + timedelta(minutes=20)).isoformat()
    j.check_open()
    assert j.predictions[0].status == "open"


def test_first_hour_fill_then_target_in_a_later_hour(tmp_path):
    p = _run(tmp_path, [FLAT] * 20 + [(100.1, 99.5, 99.8)] + [FLAT] * 39,
             AWAY[:2] + [(98, 96.9, 97)]).predictions[0]
    assert p.status == "hit" and p.outcome_r == 3.0


def test_stop_or_target_inside_the_first_hour(tmp_path):
    fill = [FLAT] * 20 + [(100.1, 99.5, 99.8)]
    p = _run(tmp_path, fill + [(101.2, 99.5, 101)] + [FLAT] * 38).predictions[0]
    assert (p.status, p.outcome_r) == ("miss", -1.0)
    (tmp_path / "j.json").unlink()
    p = _run(tmp_path, fill + [(99, 96.8, 97)] + [FLAT] * 38).predictions[0]
    assert (p.status, p.outcome_r) == ("hit", 3.0)
    (tmp_path / "j.json").unlink()
    p = _run(tmp_path, [FLAT] * 20 + [(101.3, 99.5, 99.8)] + [FLAT] * 39).predictions[0]
    assert (p.status, p.outcome_r) == ("miss", -1.0)      # stop inside the fill minute


def test_minutes_before_the_order_do_not_fill_it(tmp_path):
    p = _run(tmp_path, [(100.5, 99, 99.2)] * 3 + [FLAT] * 57).predictions[0]
    assert p.status == "pending" and p.filled_at is None


def test_orders_saved_before_the_change_keep_the_old_rule(tmp_path):
    p = _run(tmp_path, [(100.5, 99, 99.2)] * 60, flag=False).predictions[0]
    assert p.status == "pending" and p.filled_at is None


def test_missing_minute_data_waits_then_falls_back(tmp_path):
    assert _run(tmp_path, None).predictions[0].status == "pending"
    (tmp_path / "j.json").unlink()
    assert _run(tmp_path, None, fill_deadline_days=0.05).predictions[0].status == "cancelled"


def test_fresh_first_hour_fill_is_marked_at_the_latest_close(tmp_path):
    j = _run(tmp_path, [FLAT] * 20 + [(100.1, 99.5, 99.8)] + [FLAT] * 39, AWAY[:1])
    assert j.predictions[0].status == "open"
    assert compute_excursion(j.predictions[0], client=j.client).unrealized_r == 1.0


def test_a_filled_order_is_still_open_after_reloading_the_journal(tmp_path):
    p = Prediction(symbol="X", kind="bracket", level=1, deadline_days=1, pending_limit=True,
                   status="open", filled_at=HOUR.isoformat())
    assert p.status == "open"
