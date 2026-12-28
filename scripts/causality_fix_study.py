#!/usr/bin/env python3
"""Before/after for the §125 fixes. (read-only)  usage: causality_fix_study.py <dir holding the old kudbee_quant>

Old code is read from a copy of the previous commit:  git archive 601e480 kudbee_quant | tar -x -C <dir>
"""
import importlib
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

NEW = str(Path(__file__).resolve().parent.parent)
COINS = "BTC ETH BNB ADA XRP LINK DOGE SOL AVAX DOT".split()
SCENARIOS = ["confluence (live votes)", "brinks_breakout", "brinks_orb", "fvg_fill"]


def package(root):
    for m in [m for m in sys.modules if m.split(".")[0] == "kudbee_quant"]:
        del sys.modules[m]
    sys.path.insert(0, root)
    mods = {n: importlib.import_module("kudbee_quant." + n) for n in
            ("levels", "confluence.stack", "backtest.bracket", "scenarios", "ingest.binance",
             "config.validated_defaults")}
    sys.path.remove(root)
    return mods


def one(args):
    sym, old_dir = args
    warnings.filterwarnings("ignore")
    out, frames = [], {}
    for label, root in (("old", old_dir), ("new", NEW)):
        m = package(root)
        cfg = m["config.validated_defaults"]
        raw = m["ingest.binance"].BinanceClient(bases=("https://data-api.binance.vision",)).klines_range(
            sym + "USDT", "1h", "2024-06-01", "2026-12-25")
        df = m["levels"].build_levels(raw).reset_index(drop=True)
        scored = m["confluence.stack"].factor_votes(df)
        sig = m["confluence.stack"].confluence_position(df, min_pct=cfg.MIN_PCT, trend_align=True).fillna(0)
        frames[label] = (df, scored, sig)
        for name in SCENARIOS:
            s = sig if name.startswith("confluence") else m["scenarios"].SCENARIOS[name](df)
            r = m["backtest.bracket"].bracket_backtest(df, s, stop_atr=cfg.STOP_ATR, target_r=cfg.TARGET_R,
                                                      max_bars=cfg.MAX_BARS, fee_pct=cfg.TAKER_FEE_PCT,
                                                      limit_retrace_atr=cfg.RETRACE_ATR, entry_window=cfg.ENTRY_WINDOW)
            out.append((label, name, r.n_trades, float(r.total_r)))
    (df0, s0, sig0), (df, s1, sig1) = frames["old"], frames["new"]
    changed = {c: int((~((df0[c] == df[c]) | (df0[c].isna() & df[c].isna()))).sum()) for c in df.columns}
    votes = int((sig0 != sig1).sum()) + int((s0.filter(like="v_") != s1.filter(like="v_")).to_numpy().sum())
    # Fair value gap vote: how often does it come from a gap that price had already traded through?
    stale = [0, 0]
    v = s1["v_fvg"].to_numpy()
    for side, edge, price, beyond in ((1.0, "bull_fvg_bottom", "low", np.less), (-1.0, "bear_fvg_top", "high", np.greater)):
        zone = df[edge].to_numpy()
        new_zone = np.r_[True, zone[1:] != zone[:-1]]
        through = pd.Series(beyond(df[price].to_numpy(), zone)).groupby(new_zone.cumsum()).cummax()
        before = through.groupby(new_zone.cumsum()).shift(1, fill_value=False).to_numpy(bool)
        stale[0] += int(((v == side) & before).sum())
        stale[1] += int((v == side).sum())
    return out, {k: n for k, n in changed.items() if n}, votes, stale, len(df)


def main():
    with ProcessPoolExecutor(5) as ex:
        res = list(ex.map(one, [(s, sys.argv[1]) for s in COINS]))
    bars = sum(r[4] for r in res)
    print(f"{bars} hourly bars. Live vote and signal values that changed: {sum(r[2] for r in res)}")
    cols = {}
    for r in res:
        for k, n in r[1].items():
            cols[k] = cols.get(k, 0) + n
    print("level columns that changed (share of bars):", ", ".join(f"{k} {n / bars:.1%}" for k, n in sorted(cols.items())))
    a, b = map(sum, zip(*(r[3] for r in res)))
    print(f"fair value gap vote taken from a gap already traded through: {a} of {b} ({a / b:.0%})")
    t = pd.DataFrame([x for r in res for x in r[0]], columns=["v", "signal", "trades", "r"])
    t = t.groupby(["signal", "v"])[["trades", "r"]].sum()
    print("\nbracket backtest, 2024-06 to 2026-12, ten coins        trades   total R   avg R")
    for name in SCENARIOS:
        for v in ("old", "new"):
            n, r = t.loc[(name, v)]
            print(f"  {name:26} {v}{int(n):15}{r:+10.0f}{r / n:+8.4f}")


if __name__ == "__main__":
    main()
