# Strategy component audit: preregistration (2026-12-28)

Committed before any audit experiment was run. Rules are not changed after results are seen; anything added later
is labelled as added later. No strategy, coin list, risk setting or gap-vote logic changes from this audit.

## Already known when this was written
Live-order-rule studies (§124-§127): the fixed ten coins show no demonstrated edge since late 2022. While preparing
this plan we looked at vote activity rates and vote correlations on one coin (BTC, last 20,000 hours) and at the
journal's 65 orders with recorded votes. No vote, filter or gap variant had been backtested under this engine.

## Inventory of the core book (what the running code does)
| Component | What it does | Tested in |
|---|---|---|
| v_emastack | close vs 50-EMA vs 800-EMA | A07 |
| v_emafast | 13-EMA vs 50-EMA | A07 |
| v_cloud | close above or below the 13/50 ribbon | A07 |
| v_vwap | close vs the UTC-day VWAP | A07 |
| v_dopen | close vs the 00:00 UTC open | A07 |
| v_pivot | close vs the prior day's floor pivot | A07 |
| v_pd | mean reversion: long below the prior 48-candle midpoint | A07 |
| v_sweep | candle wicks through a prior day, week or Asian level and closes back | A07 |
| v_vector | the candle is a climax vector | A06 |
| v_fvg | candle overlaps the latest bull (else bear) 3-candle gap, however old or used | A02-A05 |
| Signal | at least 5 of the 10 net votes one way (abs(sum)/10 >= 0.5) | A07 (thresholds) |
| Trend filter | price on the trade's side of the 800-EMA | A08 |
| Friday pause | no new order Friday 18:00 UTC to midnight | A08 |
| Monday pause | no new order Monday before 02:00 UTC | A08 |
| News pause | listed events only; none fall in the studied years | untestable |
| Owner pause | manual | untestable |
| One order per coin | a pending or open order blocks the coin | kept in all runs |
| Per-coin risk cap | 2%; cannot bind for the core book (one order per coin) | inactive |
| Human bias file | empty | inactive |
| Entry | limit 0.25 ATR back from the signal close; 12 hours to fill; first partial hour counts | A14 |
| Exit | stop 1.5 ATR, target 3R, out at 24 hours from the order; stop first, fill-candle stop counts | not varied |
| Vetoes | none: the AI review only comments; zone_ahead is recorded only | inactive |
The other paper books (clean trend, let winners run, zone clear) are out of scope.

## Engine and data
- `backtest/live_rules.run_order` (the live order rules) on hourly candles, ten coins from listing (at earliest
  2019-01-01) to 2026-12-25, the files in `vector_lab/data_manifest.json`.
- Indicators as the live scan sees them: the 800-EMA is computed over the latest **599 closed candles**. The vectorised
  signals must match the real 600-candle pipeline on 2,000 random coin-hours before results are accepted.
- Cost 0.09% round trip (base), 0.14% and 0.25% as stress. R = 1.5 ATR.
- Periods: development 2019-2022, validation 2023-2024, later 2025-2026. None is untouched: all have been seen.

## Prospective period (untouched)
Candles from **2026-12-29 00:00 UTC**. Nothing in this audit reads them. It is evaluated once, not before
2027-06-29, with these same rules; no component classified REMOVE CANDIDATE may be changed before that, and only with
the owner's sign-off. Forward paper trading continues unchanged and records each order's votes.

## Experiments
- **A01** baseline.
- **A02** remove v_fvg. **A06** remove v_vector. **A07** remove each of the other eight votes in turn.
  Each at two thresholds: *fixed* (5 net votes, which is also 50% of nine rounded up) and *normalised* (4 net votes,
  50% of nine rounded down).
- **A03** gap vote counts only for a *fresh* gap: no candle between its third candle and the current one entered it.
  **A04** only for a *partially used* gap: entered, never traded through the far edge. **A05** excludes *fully used*
  gaps (fresh or partial count). Each side is judged on its own latest gap, then bull takes precedence as live.
- **A08** remove the trend filter; remove the Friday pause; remove the Monday pause.
- **A09** descriptive: correlation and agreement between votes, effective number of independent votes, and the share
  of baseline signals each vote changes.
- **A10** baseline longs minus shorts. **A11** trending minus ranging: efficiency ratio over 72 candles
  (net move / summed moves), top third against bottom third of the coin's previous 2,000 values. **A12** high minus
  low volatility: ATR/price, top against bottom third of the previous 2,000 values. **A13** each session against the
  rest, by signal-candle close: London 07-12, overlap 12-15, New York 15-20, Asia 20-07 UTC.
- **A14** 5-minute execution: the order goes live 0, 15, 30 or 55 minutes after the candle close, each against 5
  minutes (the baseline for this experiment). The actual delay of recorded core orders is reported.
- **A15** open positions at once, correlation of results among overlapping same-direction trades, and one test: orders
  created with 3 or more same-direction orders already open, minus the rest.

## Reported for every variant
Orders and filled trades per week, orders dropped and added against the baseline with their net R, net R per trade
(three costs), total R per week, profit factor, maximum drawdown and longest losing run (all coins in exit order),
results by period, year and coin, and 95% intervals.

## Statistics
- Primary: change in **net R per filled trade at 0.09%** (variant minus baseline; for A10-A15 segment minus its
  comparison). Week-block bootstrap, 10,000 draws, resampling the same weeks for both sides; two-sided p.
- Holm correction across all **38** tests (A02/A06/A07: 20; A03-A05: 3; A08: 3; A10-A12: 3; A13: 4; A14: 4; A15: 1).
- Minimum 500 filled trades on each side, else INCONCLUSIVE.

## Classification of each vote and filter (rules fixed now)
- **REMOVE CANDIDATE**: at the fixed threshold, removing it improves net R per trade in all three periods, Holm
  p < 0.05, still improves at 0.14%, in at least 7 of 10 coins and 75% of years; and the normalised threshold does not
  point the other way.
- **KEEP**: the same conditions with removal making it worse. KEEP means it helps relative to removing it, not that
  the strategy is profitable.
- **REDUNDANT**: not KEEP, and removing it changes under 5% of baseline orders, or the 95% interval of the change lies
  inside -0.02R to +0.02R while it is correlated 0.6 or more with another vote.
- **INCONCLUSIVE**: everything else.
For A03-A05 the same conditions label the *variant* "better", "worse" or inconclusive. A10-A13 and A15 are
descriptions: no component is classified from them, and no filter is added because of them without a new test.
