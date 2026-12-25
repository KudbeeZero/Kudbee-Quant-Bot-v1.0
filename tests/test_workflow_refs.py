"""Guard: every workflow file the code/Worker dispatches by NAME must exist.

Regression for 2026-12-02: the 2026-11-03 rename paper-trade.yml ->
paper-trade-confluence.yml left Telegram /scan dispatching a deleted file (404,
silently "Dispatch failed"). A future rename now fails CI instead.
"""
from __future__ import annotations

import re
from pathlib import Path

from kudbee_quant import telegram_commands as tc

ROOT = Path(__file__).resolve().parent.parent
WF = ROOT / ".github" / "workflows"


def test_scan_workflow_exists():
    assert (WF / tc.SCAN_WORKFLOW).is_file()


def test_worker_dispatch_targets_exist():
    toml = (ROOT / "cloudflare" / "trade-bot-cron" / "wrangler.toml").read_text()
    m = re.search(r'^WORKFLOW_FILES\s*=\s*"([^"]+)"', toml, re.M)
    assert m, "WORKFLOW_FILES missing from wrangler.toml"
    for name in m.group(1).split(","):
        assert (WF / name.strip()).is_file(), f"Worker dispatches missing workflow {name}"
    js = (ROOT / "cloudflare" / "trade-bot-cron" / "src" / "worker.js").read_text()
    fallback = re.search(r'env\.WORKFLOW_FILE \|\| "([^"]+)"', js)
    assert fallback and (WF / fallback.group(1)).is_file()


def test_worker_toml_has_no_active_placeholder_d1_binding():
    """A D1 binding with the placeholder id makes `wrangler deploy` fail (§97) —
    that blocked every Worker redeploy. Only allow it commented out."""
    toml = (ROOT / "cloudflare" / "trade-bot-cron" / "wrangler.toml").read_text()
    for line in toml.splitlines():
        if line.lstrip().startswith("#"):
            continue
        assert "REPLACE_WITH_DATABASE_ID" not in line


def test_worker_cron_is_retired():
    """§98: the Worker's token is dead, so any schedule means hourly 401 alerts in
    Telegram. The list must be explicitly empty; omitting it keeps the live schedule."""
    toml = (ROOT / "cloudflare" / "trade-bot-cron" / "wrangler.toml").read_text()
    assert re.search(r"^crons\s*=\s*\[\s*\]", toml, re.M)
