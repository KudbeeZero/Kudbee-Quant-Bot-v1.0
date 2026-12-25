import pandas as pd

from kudbee_quant.signals.vector_zones import zone_ahead


class _Client:
    def __init__(self, last_close):
        quiet = [(100.0, 100.2, 99.8, 100.0, 10.0 - i * 0.5) for i in range(12)]
        vector = (104.0, 106.0, 104.0, 106.0, 100.0)          # body 104-106, unrecovered
        after = (last_close, last_close + 0.2, last_close - 0.2, last_close, 1.0)
        self.df = pd.DataFrame(quiet + [vector, after],
                               columns=["open", "high", "low", "close", "volume"])

    def klines(self, symbol, interval, limit):
        return self.df


def test_zone_ahead_of_long_and_not_of_short():
    assert zone_ahead(_Client(103.0), "X", "1h", 1.0, atr=1.0) is True
    assert zone_ahead(_Client(103.0), "X", "1h", -1.0, atr=1.0) is False


def test_far_zone_and_unknown_cases():
    assert zone_ahead(_Client(100.0), "X", "1h", 1.0, atr=1.0) is False
    assert zone_ahead(_Client(103.0), "X", "15m", 1.0, atr=1.0) is None
    assert zone_ahead(None, "X", "1h", 1.0, atr=1.0) is None
