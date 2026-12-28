#!/usr/bin/env python3
"""Vector Lab dataset: fixed window, saved locally, with a committed manifest so a rerun can be checked."""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from scripts.vector_recovery_round1 import LISTED  # noqa: E402

END = "2026-12-25"
MANIFEST = ROOT / "docs/research/vector_lab/data_manifest.json"


def fetch(job):
    sym, tf, out = job
    path = Path(out) / f"{sym}_{tf}.pkl"
    if not path.exists():
        client = BinanceClient(bases=("https://data-api.binance.vision",))
        df = client.klines_range(sym, tf, LISTED[sym], END)
        df = df.assign(timestamp=pd.to_datetime(df.timestamp, utc=True))
        df[["timestamp", "open", "high", "low", "close", "volume"]].reset_index(drop=True).to_pickle(path)
    df = pd.read_pickle(path)
    csv = df.to_csv(index=False, float_format="%.10g").encode()
    return f"{sym}_{tf}", {"rows": len(df), "first": str(df.timestamp.iloc[0]), "last": str(df.timestamp.iloc[-1]),
                           "sha256": hashlib.sha256(csv).hexdigest()}


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        files = dict(ex.map(fetch, [(s, tf, str(out)) for tf in ("1h", "5m") for s in LISTED]))
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({"source": "data-api.binance.vision spot klines", "end": END, "files": files},
                                   indent=1, sort_keys=True))
    print("done", sum(f["rows"] for f in files.values()), "rows")
