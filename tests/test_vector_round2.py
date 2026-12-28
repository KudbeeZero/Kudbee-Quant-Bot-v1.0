"""The whole round 2 pipeline on made-up candles: no experiment may change a past case when candles are added."""
import numpy as np
import pandas as pd

from scripts import vector_recovery_round2 as r2


def _write(folder, n):
    rng = np.random.default_rng(3)
    close = 100 * np.exp(rng.normal(0, 0.006, 6000).cumsum())
    open_ = np.r_[100, close[:-1]]
    spread = np.abs(rng.normal(0, 0.004, 6000)) * close
    df = pd.DataFrame({"timestamp": pd.date_range("2024-01-01", periods=6000, freq="h", tz="UTC"), "open": open_,
                       "high": np.maximum(open_, close) + spread, "low": np.minimum(open_, close) - spread,
                       "close": close, "volume": rng.lognormal(3, 0.8, 6000)})
    folder.mkdir()
    df.iloc[:n].to_pickle(folder / "X_1h.pkl")


def _cases(folder):
    m = r2.Market(folder, "X", "1h")
    high = r2.Market(folder, "X", "1d")
    gaps = r2.ve.gaps(m.b, m.atr)
    z = m.sets[0]                                # the vector zones; placebo draws depend on the sample by design
    out = r2.experiments(m, z, gaps, high, high.sets[0])
    out["gap fresh"], out["gap used"] = r2.used_gaps(m, gaps)
    return out


def test_past_cases_do_not_change_when_candles_are_added(tmp_path):
    _write(tmp_path / "full", 6000)
    _write(tmp_path / "cut", 4800)
    full, cut = _cases(tmp_path / "full"), _cases(tmp_path / "cut")
    seen = 0
    for name, a in full.items():
        a = a[a.exit < 4300]
        b = cut[name][cut[name].exit < 4300]
        cols = ["v", "d", "entry", "exit", "cost"]
        pd.testing.assert_frame_equal(a[cols].reset_index(drop=True), b[cols].reset_index(drop=True), obj=name)
        seen += len(a) > 0
    assert seen >= 20                            # the made-up series really does exercise the experiments
