"""Paper-trading scan (see package docstring)."""
from __future__ import annotations

import logging

import pandas as pd

from ..confluence.stack import KILLZONE_GATE_FLAGS, confluence_score, factor_votes
from ..ingest import RouterClient
from ..ingest.router import parse_spec
from ..intelligence.event_calendar import (
    get_blocking_event,
    hours_until_event,
    is_friday_close_window,
    is_monday_open_window,
)
from ..journal import (
    RUNNER_TAG, TEST_TAGS, ZONE_TAG, Prediction, TradeJournal, main_book)
from ..levels import build_levels
from ..signals.dxy_regime import dxy_regime, RISK_ON, RISK_OFF, NEUTRAL
from ..signals.signal_fingerprint import SignalFingerprintDB, make_fingerprint
from ..signals.adr_filter import adr_gate, adr_consumed_pct
from ..signals.vector_zones import zone_ahead
from ..risk.drawdown_guard import DrawdownGuard
from ..risk.session_sizer import sized_risk
from ..risk.correlation_guard import CorrelationGuard
from ..control import is_paused as _manual_paused

logger = logging.getLogger(__name__)

# Bar duration in minutes for each supported interval — lets the trade horizon
# scale with the timeframe (a 5m scalp resolves in hours; a 4h swing in days).
_INTERVAL_MIN = {"1m": 1, "3m": 3, "5m": 5, "15m": 15, "30m": 30,
                 "1h": 60, "2h": 120, "3h": 180, "4h": 240, "6h": 360,
                 "8h": 480, "12h": 720, "1d": 1440}
# Horizon in BARS (calibrated to the validated 1h: 24 bars = 1 day deadline,
# 12 bars = 0.5 day fill window). Applied uniformly so every timeframe gets a
# proportional, bar-count-equivalent window. (Deadline shortened 72->24 bars on
# 2026-06-24: align the live 1h resolve window with the validated max_bars=24.)
_DEADLINE_BARS = 24
_FILL_BARS = 12

# "Let winners run" test book (§99/§100): same entry and stop, no practical profit cap,
# closed after 72 bars. 99R is what the backtest used; its best trade reached 38R.
RUNNER_TARGET_R = 99.0
RUNNER_DEADLINE_BARS = 72


def _bars_to_days(interval: str, bars: int) -> float:
    return bars * _INTERVAL_MIN.get(interval, 60) / 1440.0


def _book_of(setup: str) -> str:
    """Experiment 'book' identity = the flag/venue suffix after the '...pct' token
    (e.g. 'confluence_r_50pct_tf_cts' -> '_tf_cts'; baseline -> ''). Lets a
    separately-tagged experiment (§C '_cts', §A '_lo') hold its OWN open trade per
    symbol+timeframe alongside the baseline book, instead of colliding on
    (symbol, timeframe). The net-exposure guard still caps COMBINED per-coin risk."""
    i = setup.find("pct")
    return setup[i + 3:] if i != -1 else setup


def _session_label_for(ts) -> str | None:
    """Coarse session name from a bar timestamp (UTC hour) for the signal card."""
    try:
        import pandas as pd
        h = int(pd.to_datetime(ts, utc=True).hour)
    except Exception:  # noqa: BLE001
        return None
    if 7 <= h < 13:
        return "London"
    if 13 <= h < 21:
        return "NY"
    return "Asia"


def _maybe_send_card(p, last, f, pct, direction, sd, dxy_state, fp_db, adr_threshold) -> None:
    """Build a :class:`SignalEvent` from the live scan context and send the rich card.
    No-op unless ``TELEGRAM_SIGNAL_CARDS_ENABLED``; fail-open (never affects the scan)."""
    try:
        from ..notifications.card_builder import (
            SignalEvent,
            notify_signal_card,
            signal_cards_enabled,
        )
        if not signal_cards_enabled():
            return
        wr = n = None
        if fp_db is not None:
            from ..signals.signal_fingerprint import make_fingerprint
            fp = make_fingerprint(confluence_pct=pct, direction=direction,
                                  timestamp=last.get("timestamp"))
            wr, n = fp_db.win_rate(fp), fp_db.sample_size(fp)
        try:
            from ..signals.adr_filter import adr_consumed_pct
            adr_pct = adr_consumed_pct(f)
        except Exception:  # noqa: BLE001
            adr_pct = None
        regime = ({1: "RISK_ON", -1: "RISK_OFF", 0: "NEUTRAL"}.get(dxy_state)
                  if dxy_state is not None else None)
        ev = SignalEvent(
            symbol=p.symbol, direction=direction, entry=p.entry, stop=p.stop, target=p.target,
            tp1=p.tp1,
            tp1_r=(abs(p.tp1 - p.entry) / sd if (p.tp1 is not None and sd) else 1.0),
            tp2_r=(p.target_r if p.target_r is not None else 3.0),
            session_name=_session_label_for(last.get("timestamp")),
            dxy_regime=regime, adr_pct=adr_pct, adr_threshold=adr_threshold,
            fp_winrate=wr, fp_trades=n, setup=p.setup,
        )
        notify_signal_card(ev)
    except Exception:  # noqa: BLE001
        pass


def _report_skip_if_on(sym, direction, gate, ctx_fn, last, stop_atr) -> None:
    """Record a gate skip (F5) — default-off (TELEGRAM_SKIP_REPORTER_ENABLED), fail-open.
    ``ctx_fn`` is a thunk so the (possibly expensive) gate context is built ONLY when the
    reporter is on. The bracket is provisional (close ± ATR), since the real one isn't
    built until after all gates pass."""
    try:
        from ..notifications.skip_reporter import record_skip, skip_reporter_enabled
        if not skip_reporter_enabled():
            return
        ctx = ctx_fn() if callable(ctx_fn) else ctx_fn
        close = float(last.get("close"))
        sd = float(last.get("atr")) * stop_atr
        bracket = {"entry": round(close, 6), "stop": round(close - direction * sd, 6)}
        record_skip(sym, direction, gate, ctx, bracket=bracket)
    except Exception:  # noqa: BLE001
        pass


def paper_scan(
    symbols: list[str],
    min_pct: float = 0.5,
    target_r: float = 3.0,   # 3R validated to beat 2R with the limit-retrace entry
    stop_atr: float = 1.5,  # validated: wider stop avoids noise stop-outs (keep ~3:1)
    retrace_atr: float = 0.25,  # limit entry pullback (validated execution)
    interval: str = "1h",
    intervals: list[str] | None = None,  # multi-timeframe scan (1h core; 5m/15m/2h/4h also)
    deadline_days: float | None = None,   # None = scale with the timeframe (recommended)
    fill_deadline_days: float | None = None,
    journal: TradeJournal | None = None,
    client: RouterClient | None = None,
    biases=None,
    require_bias: bool = False,
    tp1_r: float | None = None,    # optional TARGET ONE (partial bank); None = full target only
    tp1_frac: float = 0.5,         # fraction banked at TP1 (0.0 = breakeven-only: bank nothing, ride full size)
    be_after_tp1: bool = True,     # move stop to breakeven once TP1 is reached
    risk_per_trade: float = 0.01,      # each defined-risk trade ~= 1% of the account
    max_symbol_risk: float = 0.02,     # cap COMBINED long+short risk per coin (two-sided guard)
    trend_filter: bool = False,        # tested: skip signals fighting the 800-EMA HTF trend
    long_only: bool = False,           # skip SHORT signals (5m excursion_audit: longs 32% vs shorts 14%, n=48)
    killzone_gate: bool = False,       # skip signals outside London/NY/Brinks windows (NOT validated for 5m)
    trailing_atr: float | None = None, # chandelier trail at trailing_atr*ATR behind the extreme (None = off)
    clean_trend_stack: bool = False,   # §C: only trade when 13/50/800-EMA cleanly stacked 10 bars + gap widening
    dxy_gate: bool = False,            # block longs in DXY RISK_OFF / shorts in RISK_ON (macro inverse-correlation gate)
    fingerprint_gate: bool = False,    # skip signals whose 5-dim fingerprint bucket has a sampled losing record ('_fp')
    fingerprint_min_expectancy: float = 0.0,   # skip a sampled bucket below this mean-R expectancy
    fingerprint_min_win_rate: float = 0.0,     # skip a sampled bucket below this win rate
    drawdown_circuit_breaker: bool = False,    # pause ALL new entries after a rolling losing streak ('_dcb')
    dcb_window: int = 10,              # rolling window (closed trades) for the breaker
    dcb_pause_r: float = -3.0,         # trip (pause) when rolling R < this
    dcb_resume_r: float = -1.0,        # resume when paused and rolling R >= this (hysteresis)
    session_sizing: bool = False,      # scale per-trade risk by the active UTC session ('_ss')
    correlation_guard: bool = False,   # skip a new entry correlated with a same-direction open position ('_cg')
    corr_threshold: float = 0.80,      # Pearson correlation above which to block
    corr_lookback: int = 20,           # bars used for the correlation
    adr_filter: bool = False,          # skip entries once today has consumed most of its ADR ('_adr')
    adr_threshold: float = 0.75,       # block when consumed ADR fraction >= this
    let_run: bool = False,             # '_run' test book: no 3R cap, 72-bar exit, own risk count (§100)
    zone_clear: bool = False,          # '_zc' test book: skip a trade with a vector zone ahead (§114)
    dry_run: bool = False,             # compute brackets WITHOUT persisting (read-only preview)
    report: dict | None = None,        # filled in with what happened to each coin (§123)
) -> list[Prediction]:
    """Log a bracket paper trade for each symbol currently signalling.

    Threshold is a confluence PERCENTAGE (``min_pct``). DIRECTION is gated by
    the human bias layer: if a bias is set for a symbol, only signals that AGREE
    with it are taken (scalp WITH the read, never against). If ``require_bias``
    is True, symbols without an active bias are skipped entirely (pure
    human-directed mode). One open trade per symbol+timeframe.

    NET-EXPOSURE GUARD: a new trade is skipped if it would push a coin's COMBINED
    (long+short, all timeframes) gross risk over ``max_symbol_risk`` — so running
    both sides at once (1h long + 5m short) can't silently over-expose one coin.

    DRY RUN: when ``dry_run`` is True the same signals + brackets are computed but
    NOTHING is written to the journal (no ``j.add``). This is the read-only seam
    the dashboard's curated runner uses, so a web preview can never poison the
    bot-owned ``data/journal.json`` (the data-poisoning vector api_security.py
    was written to close).
    """
    if let_run and zone_clear:
        raise ValueError("let_run and zone_clear are separate test books")
    test_tag = RUNNER_TAG if let_run else ZONE_TAG if zone_clear else ""
    if let_run:
        target_r = RUNNER_TARGET_R
    report = {} if report is None else report
    report.update(requested=len(symbols), ok=[], failed=[], stale=[], in_trade=[], paused=None)
    # --- Manual pause kill-switch (Telegram /pause) ---------------------------
    # A phone-set flag in data/control.json halts ALL new entries. Default-off
    # (no file / flag false -> byte-identical scan); read-only here.
    if _manual_paused():
        logger.info("SCAN HALTED: manual pause active (Telegram /pause).")
        report["paused"] = "paused from Telegram"
        return []
    # --- Binary-event gate (read-only, checked BEFORE any signal evaluation) ---
    # Tino's rule: do not open NEW positions near a known high-impact scheduled
    # event (earnings, PCE, NFP, FOMC) — binary moves invalidate technical setups.
    # This blocks NEW entries only; existing open/pending trades are untouched.
    # The gate mirrors live behaviour in dry_run so the read-only dashboard preview
    # stays faithful, but the Telegram ping is suppressed on dry_run (a preview
    # must have no side effects — same invariant as never writing to the journal).
    block_event, block_hours, block_reason = None, 0.0, None
    blocking = get_blocking_event(hours_before=4.0)
    if blocking:
        block_event = blocking["name"]
        block_hours = hours_until_event(blocking)
        block_reason = f"{block_event} in {block_hours:.1f}h"
    elif is_friday_close_window():
        block_event, block_reason = "Friday close", "Friday close window"
    elif is_monday_open_window():
        block_event, block_reason = "Monday open gap risk", "Monday open gap risk"
    if block_reason:
        logger.info("SCAN BLOCKED: %s — no new entries", block_reason)
        report["paused"] = block_reason
        # The hourly job runs one scan per book; only the baseline's scan announces it.
        if not dry_run and not (clean_trend_stack or test_tag):
            from ..notifications import notify_scan_blocked
            notify_scan_blocked(block_event, block_hours)
        return []

    from ..exposure import symbol_exposure
    j = journal or TradeJournal()
    client = client or RouterClient()
    # DXY regime computed ONCE per scan (fail-open NEUTRAL when off or unavailable).
    dxy_state = dxy_regime(client) if dxy_gate else NEUTRAL
    # DRAWDOWN CIRCUIT BREAKER (experiment '_dcb', default OFF): if the rolling R over
    # the last dcb_window closed trades has tripped the breaker, pause ALL new entries
    # for this scan. State persists to data/drawdown_state.json (NOT the journal).
    if drawdown_circuit_breaker:
        guard = DrawdownGuard(window=dcb_window, pause_threshold_r=dcb_pause_r,
                              resume_threshold_r=dcb_resume_r)
        guard.update(main_book(j.predictions), persist=not dry_run)
        if guard.is_paused:
            logger.info("SCAN PAUSED: %s", guard.status_message())
            report["paused"] = "drawdown limit"
            return []
    # Signal-fingerprint expectancy DB + correlation guard, each built ONCE per scan.
    fp_db = SignalFingerprintDB.from_predictions(main_book(j.predictions)) if fingerprint_gate else None
    corr_guard = (CorrelationGuard(threshold=corr_threshold, lookback=corr_lookback)
                  if correlation_guard else None)
    if biases is None:
        from ..bias import BiasBook
        biases = BiasBook()
    # One open trade per (symbol, timeframe, BOOK) — the book = the experiment's
    # flag/venue suffix (§C '_cts', §A '_lo', baseline '') — so separately-tagged
    # paper experiments coexist with the validated book on the same symbol+timeframe.
    open_keys = {(p.symbol, p.timeframe, _book_of(p.setup or "")) for p in j.predictions
                 if p.status in ("open", "pending") and p.kind == "bracket"}
    tf_list = intervals or [interval]

    logged = []
    errors = []
    for interval in tf_list:
      # Trade horizon scales with the timeframe unless explicitly overridden.
      tf_deadline = deadline_days if deadline_days is not None else _bars_to_days(
          interval, RUNNER_DEADLINE_BARS if let_run else _DEADLINE_BARS)
      tf_fill = fill_deadline_days if fill_deadline_days is not None else _bars_to_days(interval, _FILL_BARS)
      for sym in symbols:
        sym = sym.upper()
        # Venue: bare/binance: crypto vs yahoo: TradFi (gold/S&P/oil/FX). TradFi
        # rides the exchange's 0-fee promo (MEMORY §26) and is tagged so its
        # forward record scores SEPARATELY from the fee-paying crypto book.
        source, _ = parse_spec(sym)
        is_tradfi = source != "binance"
        venue_tag = "_tradfi" if is_tradfi else ""
        # This scan's book = its flag/venue suffix (must match the setup built below).
        book = (("_tf" if trend_filter else "") + ("_lo" if long_only else "")
                + ("_kz" if killzone_gate else "") + ("_cts" if clean_trend_stack else "")
                + ("_dxy" if dxy_gate else "") + ("_fp" if fingerprint_gate else "")
                + ("_dcb" if drawdown_circuit_breaker else "")
                + ("_ss" if session_sizing else "") + ("_cg" if correlation_guard else "")
                + ("_adr" if adr_filter else "") + venue_tag + test_tag)
        if (sym, interval, book) in open_keys:
            report["in_trade"].append(sym)
            continue  # already in a paper trade on this symbol+timeframe+book
        try:
            f = build_levels(client.klines(sym, interval=interval, limit=600))
        except Exception as e:  # noqa: BLE001 — one coin's bad feed must not stop the others
            logger.warning("scan: no data for %s %s, skipped: %s", sym, interval, e)
            report["failed"].append(sym)
            errors.append(e)
            continue
        report["ok"].append(sym)
        # Every candle is a closed one, so the newest should have closed within the last bar.
        # Noted only: what the scan does with the data is unchanged.
        bar = pd.Timedelta(interval)
        if not is_tradfi and "timestamp" in f and pd.Timestamp.now("UTC") - (pd.to_datetime(f["timestamp"].iloc[-1], utc=True) + bar) > 1.5 * bar:
            report["stale"].append(sym)
        # Persist the engine's own level grid + unrecovered vectors to the LOCAL
        # store (data/levels_snapshot.json / data/vectors_snapshot.json) so the
        # owner's Telegram /levels /history /vectors commands have real data even
        # though Cloudflare D1 is still unprovisioned (CROSSROADS X2). Defensive:
        # never let a persistence hiccup affect the trading scan. Off the validated
        # core — read-only snapshot written AFTER build_levels computes the frame.
        try:
            from ..intelligence import local_store
            local_store.persist_levels(f, sym, timeframe=interval)
            local_store.persist_vectors(f, sym, timeframe=interval)
        except Exception as e:  # noqa: BLE001
            logger.warning("local_store persist skipped for %s %s: %s", sym, interval, e)
        last = confluence_score(f).iloc[-1]
        pct, direction = float(last["confluence_pct"]), float(last["direction"])
        strength = float(last["strength"])
        # NaN guard: `pct < min_pct` / `direction == 0` are both False for NaN
        # (any comparison except `!=` is False against NaN), so a NaN confluence
        # read would otherwise fall through and could reach the bracket build
        # below with a NaN entry/stop/target. `x != x` is True only for NaN.
        if pct != pct or direction != direction or pct < min_pct or direction == 0:
            continue
        # HTF TREND FILTER (tested, robust): don't fight the 800-EMA trend.
        if trend_filter and "ema_800" in last and last["ema_800"] == last["ema_800"]:
            if direction != (1.0 if last["close"] > last["ema_800"] else -1.0):
                continue
        # LONG-ONLY (experiment §A): skip shorts. 5m excursion_audit (n=48): longs
        # 32% (11/34) win vs shorts 14% (2/14). Tagged "_lo" for separate scoring.
        if long_only and direction < 0:
            continue
        # KILLZONE GATE (experimental, default OFF — NOT validated for 5m): keep
        # only signals inside the active London/NY/Brinks windows. No-op when the
        # frame lacks those flag columns (so it never silently blocks every trade).
        if killzone_gate:
            present = [c for c in KILLZONE_GATE_FLAGS if c in last.index]
            if present and not any(bool(last[c]) for c in present):
                continue
        # CLEAN TREND STACK gate (§C experiment, default OFF; UNVERIFIED): only trade
        # when 13/50/800-EMA are cleanly stacked one direction for 10 bars AND the
        # 13/50 gap is WIDENING (a separating trend, not a braided one). Runs on the
        # feature frame `f` and checks the latest bar; no-op if columns are missing.
        if clean_trend_stack and {"ema_13", "ema_50", "ema_800", "atr"} <= set(f.columns):
            up = (f["ema_13"] > f["ema_50"]) & (f["ema_50"] > f["ema_800"])
            dn = (f["ema_13"] < f["ema_50"]) & (f["ema_50"] < f["ema_800"])
            stacked = (up.rolling(10, min_periods=10).min().fillna(0).astype(bool)
                       | dn.rolling(10, min_periods=10).min().fillna(0).astype(bool))
            gap = (f["ema_13"] - f["ema_50"]).abs() / f["atr"]
            widening = gap > gap.shift(10)
            if not bool((stacked & widening).iloc[-1]):
                continue   # not a clean, separating trend -> skip this signal
        # DXY REGIME GATE (experiment '_dxy', default OFF): the dollar is structurally
        # inverse to crypto — block LONGs in RISK_OFF (dollar up-trend) and SHORTs in
        # RISK_ON. NEUTRAL or unavailable DXY data passes through (fail-open).
        if dxy_gate:
            if ((dxy_state == RISK_OFF and direction > 0)
                    or (dxy_state == RISK_ON and direction < 0)):
                _report_skip_if_on(sym, direction, "_dxy",
                                   lambda direction=direction: {"direction": direction},
                                   last, stop_atr)
                continue
        # SIGNAL FINGERPRINT GATE (experiment '_fp', default OFF): skip a signal whose
        # 5-dim fingerprint bucket has a SAMPLED (>=MIN_SAMPLE) losing record. Buckets
        # below the sample floor are never blocked (forward-looking, not overfit).
        if fingerprint_gate and fp_db is not None:
            fp = make_fingerprint(confluence_pct=pct, direction=direction,
                                  timestamp=last.get("timestamp"))
            if fp_db.should_skip(fp, fingerprint_min_expectancy, fingerprint_min_win_rate):
                _report_skip_if_on(
                    sym, direction, "_fp",
                    lambda fp=fp, fp_db=fp_db: {
                        "bucket": str(fp.key()), "value": fp_db.win_rate(fp) or 0.0,
                        "n": fp_db.sample_size(fp)}, last, stop_atr)
                continue
        # ADR EXHAUSTION FILTER (experiment '_adr', default OFF): don't chase a move
        # that has already spent most of its average daily range. Reuses the frame's
        # pct_adr_used column when present; fail-open (allow) on missing ADR data.
        if adr_filter and not adr_gate(f, direction, adr_threshold):
            _report_skip_if_on(sym, direction, "_adr",
                               lambda f=f: {"value": adr_consumed_pct(f), "threshold": adr_threshold},
                               last, stop_atr)
            continue
        # Direction gate: scalp only WITH the human read (bias), never against.
        bias = biases.get(sym)
        if bias is not None:
            if direction != bias.direction:
                continue            # signal opposes the read -> skip
        elif require_bias:
            continue                # human-directed mode: no read -> no trade
        # SESSION RISK SIZER (experiment '_ss', default OFF): scale the per-trade risk
        # by the active UTC session (London/NY get more, Asia less). Off => unchanged.
        effective_risk = (sized_risk(risk_per_trade, last.get("timestamp"))
                          if session_sizing else risk_per_trade)
        # NET-EXPOSURE GUARD: would this new trade push the coin's COMBINED
        # (long+short, all timeframes) gross risk over the ceiling? If so, skip.
        # Each test book and the real books are counted apart: a test trade must not
        # block the books it is being compared with (or the reverse).
        peers = [q for q in j.predictions
                 if (q.setup or "").endswith(test_tag if test_tag else TEST_TAGS) == bool(test_tag)]
        ex = symbol_exposure(peers, sym, effective_risk)
        if ex.gross_risk + effective_risk > max_symbol_risk + 1e-9:
            continue
        # CORRELATION GUARD (experiment '_cg', default OFF): skip a new entry that is
        # highly correlated with an already-open SAME-direction position (it would be
        # one bet at double size). Opposite-direction overlap is allowed; fail-open.
        if correlation_guard and corr_guard is not None:
            corr_hit, _corr_peer = corr_guard.is_correlated(
                sym, direction, peers, client, interval=interval)
            if corr_hit:
                _report_skip_if_on(sym, direction, "_cg",
                                   lambda peer=_corr_peer: {"peer": peer, "value": corr_threshold},
                                   last, stop_atr)
                continue
        signal_price = float(last["close"])
        atr = float(last["atr"])
        sd = atr * stop_atr
        # `sd <= 0` is False for a NaN ATR, which would otherwise let a NaN
        # stop-distance through to build an unresolvable bracket. Flipping the
        # comparison closes that: `sd > 0` is also False for NaN, so `not` catches it.
        if not (sd > 0):
            continue
        # Validated execution: LIMIT entry at a retrace pullback (maker), stop/
        # target measured from the limit. The order is PENDING until filled.
        limit = signal_price - direction * retrace_atr * atr
        stop = limit - direction * sd
        target = limit + direction * sd * target_r
        tp1 = (limit + direction * sd * tp1_r) if tp1_r is not None else None
        side = "long" if direction > 0 else "short"
        zone = None if is_tradfi else zone_ahead(client, sym, interval, direction, atr)
        if zone_clear and zone is not False:
            continue                # a zone is in the way, or we could not tell
        factors = {k: int(v) for k, v in factor_votes(f).iloc[-1].items()}
        pred = Prediction(
            symbol=sym, kind="bracket", level=limit, entry=limit, stop=stop,
            zone_ahead=zone, factors=factors,
            target=target, direction=direction, target_r=target_r,
            tp1=tp1, tp1_frac=tp1_frac, be_after_tp1=be_after_tp1,
            trailing_atr=trailing_atr,
            atr_at_entry=(atr if trailing_atr is not None else None),
            deadline_days=tf_deadline, timeframe=interval,
            pending_limit=True, first_hour_fill=not is_tradfi, strict_exits=not is_tradfi, strict_fill=not is_tradfi,
            signal_price=signal_price, fill_deadline_days=tf_fill,
            setup=("bias_scalp" if bias is not None else "confluence_r") + f"_{int(round(pct*100))}pct"
                  + ("_tf" if trend_filter else "")
                  + ("_lo" if long_only else "")
                  + ("_kz" if killzone_gate else "")
                  + ("_cts" if clean_trend_stack else "")
                  + ("_dxy" if dxy_gate else "") + ("_fp" if fingerprint_gate else "")
                  + ("_dcb" if drawdown_circuit_breaker else "")
                  + ("_ss" if session_sizing else "") + ("_cg" if correlation_guard else "")
                  + ("_adr" if adr_filter else "") + venue_tag + test_tag,
            note=(f"{'BIAS-aligned' if bias is not None else 'Auto'} confluence-R {side} scalp: "
                  f"{pct:.0%} confluence (strength {int(strength)})." +
                  (" [TradFi 0-fee venue]" if is_tradfi else "") +
                  (f" [session-sized risk {effective_risk:.3%}]" if session_sizing else "") +
                  (f" Read: {bias.note}" if bias is not None and bias.note else "") +
                  f" LIMIT {limit:.4g} (retrace {retrace_atr} ATR from {signal_price:.4g}), "
                  f"stop {stop:.4g}, " +
                  ("no target, exit after 72 bars (maker)." if let_run
                   else f"target {target:.4g} ({target_r}R, maker).") +
                  (f" TP1 {tp1:.4g} ({tp1_r}R, bank {tp1_frac:.0%})." if tp1 is not None else "")),
        )
        # DRY RUN never touches the journal — preview-only (see docstring).
        p = pred if dry_run else j.add(pred)
        logged.append(p)
        # Signal Intelligence Card (F1) — default-off, fail-open; no-op unless
        # TELEGRAM_SIGNAL_CARDS_ENABLED. Built from the in-scope scan context.
        if not dry_run and not test_tag:
            _maybe_send_card(p, last, f, pct, direction, sd,
                             dxy_state if dxy_gate else None,
                             fp_db if fingerprint_gate else None, adr_threshold)
    if errors and not report["ok"]:
        raise RuntimeError(f"no market data for any coin ({len(errors)} tried)") from errors[0]
    return logged
