"""Run heartbeat + scheduler-gap detector.

The problem this solves: GitHub Actions' `schedule:` cron is best-effort and
silently DROPS a large fraction of scheduled runs (observed ~70% on this repo).
When a run is dropped no scan happens and no Telegram message is sent — so the
owner can't tell the difference between "nothing to report" and "the platform
skipped us." This module gives an HONEST answer: every owner-scan stamps a
heartbeat, and the summary reports how many of the last 24 hours actually had a
run vs. were blind, plus how long since the last one.

It does NOT change trading. It's pure observability: ``record_run`` is called
once per hourly scan (writes ``data/heartbeat.json``); ``load_health`` is a
read-only computation the Telegram summary uses to append one status line.

Only a scan that worked is stamped. How each run went (healthy, degraded, failed) is judged in
``scan_health`` and kept beside the stamps under ``scan``.

``data/heartbeat.json`` is bot-written (like the journal) — never hand-edit it.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

HEARTBEAT_PATH = Path("data/heartbeat.json")
UNSAVED = "heartbeat.unsaved"      # git-ignored marker beside the file: this run's result was not saved
UNSAVED_REASON = "the health record could not be saved"
_KEEP = 300                 # ~12 days of hourly stamps; trims unbounded growth
# Was 12h while GitHub's cron dropped most runs (§96/§98). The clock job has kept scans hourly since
# late December 2026, so three missed hours now means something is wrong (§123).
_STALE_AFTER_MIN = 3 * 60.0
EXPECTED_PER_DAY = 24       # the scan is hourly; 24 hours should each have a run


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def load_history(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    hist = data.get("history") if isinstance(data, dict) else None
    return [str(x) for x in hist] if isinstance(hist, list) else []


def _parse(ts: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(ts)
    except (TypeError, ValueError):
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def health_from_history(history: list[str], *, now: datetime | None = None) -> dict:
    """Compute run-health from a list of ISO timestamps (no IO).

    ``runs_24h`` counts DISTINCT clock-hours in the last 24h that had >=1 run —
    i.e. "hours we had eyes on the market" — so denser within-hour retries don't
    inflate it. ``drop_pct`` is the fraction of those 24 hours that were blind.
    """
    now = now or _utcnow()
    stamps = sorted(d for d in (_parse(t) for t in history) if d is not None)
    if not stamps:
        return {"last_run": None, "gap_min": None, "runs_24h": 0,
                "expected_24h": EXPECTED_PER_DAY, "drop_pct": None, "stale": True}
    last = stamps[-1]
    gap_min = max(0.0, (now - last).total_seconds() / 60.0)
    cutoff = now - timedelta(hours=24)
    hours_covered = {s.replace(minute=0, second=0, microsecond=0)
                     for s in stamps if s >= cutoff}
    runs_24h = len(hours_covered)
    drop_pct = max(0.0, 1.0 - runs_24h / EXPECTED_PER_DAY)
    return {"last_run": last.isoformat(), "gap_min": gap_min, "runs_24h": runs_24h,
            "expected_24h": EXPECTED_PER_DAY, "drop_pct": drop_pct,
            "stale": gap_min > _STALE_AFTER_MIN}


def _load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def system_state(health: dict) -> tuple[str, list[str]]:
    """(healthy | degraded | failed | stale, reasons). Trouble in the latest run outranks stale."""
    scan = health.get("scan") or {}
    if scan.get("state") == "failed":
        return "failed", scan.get("reasons") or []
    if health.get("stale"):
        return "stale", [f"no scan for {_fmt_gap(health.get('gap_min'))}"]
    return scan.get("state") or "healthy", scan.get("reasons") or []


def _marker(path: Path) -> Path:
    return path.with_name(UNSAVED)


def load_health(*, path: Path | None = None, now: datetime | None = None) -> dict:
    """Read-only run-health from the heartbeat file (safe if it doesn't exist)."""
    path = path or HEARTBEAT_PATH
    health = {**health_from_history(load_history(path), now=now), "scan": _load(path).get("scan")}
    health["state"], health["reasons"] = system_state(health)
    if _marker(path).exists():      # the file still holds an older, possibly healthy, result
        health["scan"] = {"state": "failed", "reasons": [UNSAVED_REASON]}
        health["state"], health["reasons"] = "failed", [UNSAVED_REASON]
    return health


def record_run(*, path: Path | None = None, now: datetime | None = None, scan: dict | None = None,
               alert: dict | None = None) -> dict:
    """Append `now` to the heartbeat history, trim, save, and return the health
    computed BEFORE this run was recorded (so 'gap since last run' reflects the
    real elapsed drop). A write failure RAISES ``OSError``: the file then still holds the last
    run's result, so the caller must say so. A marker makes this run's readers see "failed".
    ``scan`` is ``scan_health.judge``'s verdict: a failed run is written down but not stamped, so
    coverage drops and the hour's backup run tries again. ``alert`` is what was last told to the owner."""
    path = path or HEARTBEAT_PATH
    now = now or _utcnow()
    history = load_history(path)
    health = health_from_history(history, now=now)   # gap vs the PREVIOUS run
    if scan is None or scan["state"] != "failed":
        history.append(now.isoformat())
    health["scan"] = scan
    health["state"], health["reasons"] = system_state(health)
    extra = {"scan": scan, "alert": alert or {}} if scan else {}
    history = history[-_KEEP:]
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps({"history": history, **extra}, indent=0))
        os.replace(tmp, path)          # never leave half a file behind
    except OSError:
        for step in (lambda: tmp.unlink(missing_ok=True), lambda: _marker(path).touch()):
            try:
                step()
            except OSError:
                pass
        raise
    _marker(path).unlink(missing_ok=True)
    return health


def _fmt_gap(mins: float | None) -> str:
    if mins is None:
        return "—"
    if mins < 90:
        return f"{mins:.0f}m"
    h, m = divmod(int(round(mins)), 60)
    return f"{h}h{m:02d}m"


def health_line(health: dict | None) -> str | None:
    """One Telegram line summarizing scheduler health, or None on a cold start.

    Normal:  ``⏱ Last scan 8m ago • scanned in 5 of the last 24 hours``
    Stalled: ``⚠️ No scan for 14h05m • scanned in 1 of the last 24 hours``

    Failed:   ``⚠️ Latest scan failed: core stopped (RuntimeError) • last good scan 2h05m ago • ...``
    Degraded: the normal line, then ``⚠️ core: no data for SOLUSDT``

    Coverage is always stated, but low coverage alone is not a warning (§98).
    """
    if not health:
        return None
    state, reasons = system_state(health)
    why = "; ".join(reasons)
    if health.get("last_run") is None:
        return f"⚠️ Latest scan failed: {why}" if state == "failed" else None
    covered = health.get("runs_24h", 0)
    exp = health.get("expected_24h", EXPECTED_PER_DAY)
    gap = _fmt_gap(health.get("gap_min"))
    coverage = f"scanned in {covered} of the last {exp} hours"
    if state == "failed":
        return f"⚠️ Latest scan failed: {why} • last good scan {gap} ago • {coverage}"
    if state == "stale":
        return f"⚠️ No scan for {gap} • {coverage}"
    return f"⏱ Last scan {gap} ago • {coverage}" + (f"\n⚠️ {why}" if why else "")
