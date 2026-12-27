#!/usr/bin/env python3
"""Try to break the 8R lock from basket_exit_study.py. Read-only, run after that test passed."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import basket_exit_study as b

JOBS = [(None, False)] + [(k, False) for k in (6, 7, 8, 9, 10)] + [(8, True)]


def sim(job):
    c, px, lock, late = job
    return b.simulate(c, px, lock, late)


def main():
    live = list(b.f.LISTED)
    sets = [("live 2019", live, *b.f.WINDOWS[0]), ("live 2022", live, *b.f.WINDOWS[1]),
            ("live holdout", live, *b.HOLDOUT), ("unseen", b.UNSEEN, "2019-01-01", "2026-12-25")]
    rng = np.random.default_rng(0)
    with ProcessPoolExecutor(4) as ex:
        for name, coins, a, z in sets:
            res = list(ex.map(b.work, [(s, a, z) for s in coins]))
            c = pd.concat([r[0] for r in res]).sort_values(["t", "pct"], ascending=[True, False], kind="stable")
            px = pd.concat([r[3] for r in res], axis=1).sort_index().ffill()
            out = dict(zip(JOBS, ex.map(sim, [(c, px, *j) for j in JOBS])))
            print(name)
            for (lock, late), o in out.items():
                yr = pd.Series(o[0], index=o[3]).groupby(lambda t: t.year).sum().round().astype(int).to_dict()
                print(f"  lock {str(lock):4} late={late!s:5} n {len(o[0]):6} total {o[0].sum():+6.0f} dd {o[1]:4.0f} ratio {b.ratio(o):5.2f} {yr}")
            wk = [pd.Series(out[j][0], index=out[j][3]).resample("W").sum() for j in ((8, False), (None, False))]
            diff = wk[0].sub(wk[1], fill_value=0).to_numpy()
            m = len(diff) // 4 + 1                      # resample 4-week blocks
            st = rng.integers(0, len(diff) - 3, (5000, m))
            tot = diff[st[..., None] + np.arange(4)].sum((1, 2))
            print(f"  total R, lock 8 minus none: {diff.sum():+.0f}, 95% {np.percentile(tot, 2.5):+.0f} to {np.percentile(tot, 97.5):+.0f}, p={np.mean(tot <= 0):.3f}")
            # an extra price cost on every trade, in R
            for bp in (3, 5, 10):
                cost = float((bp / 1e4 * c.lim / c.sd).mean())
                print(f"  extra {bp}bp: lock 8 {out[(8, False)][0].sum() - cost * len(out[(8, False)][0]):+.0f} vs none {out[(None, False)][0].sum() - cost * len(out[(None, False)][0]):+.0f}")


if __name__ == "__main__":
    sys.exit(main())
