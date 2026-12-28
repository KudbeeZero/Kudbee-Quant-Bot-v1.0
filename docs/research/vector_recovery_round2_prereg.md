# Vector Recovery Lab, Round 2 preregistration (V06 to V17)

Owner directive, 2026-12-28. Committed before any Round 2 code was run. Research only; nothing trades from it.
The owner's V06-V17 list replaces the Round 2-3 numbering in the research plan. Deferred, not dropped:
vector-to-vector travel, rule of three, EMA confluence, M/W, floor-pivot M-levels.

## Data
Ten coins (`universe.TOP_10_CRYPTO`), from listing (not before 2019-01-01) to 2026-12-25, Binance spot.
1h downloaded; 4h and 1d from complete 1h candles; 5m downloaded; 15m from complete 5m candles.
A manifest (rows, first, last, SHA-256 per file) is committed; the candles are not.

## Zones and controls
Zone = a vector candle's body, as in Round 1 (`signals/vector_recovery.py`, body >= 0.1 ATR).
**Placebo zones:** for each cell, ordinary candles drawn at random, as many as there are vectors, three
independent draws (seeds 1, 2, 3). Every condition below is computed **identically** on vector zones and on
each placebo set. The difference is each vector case minus the mean placebo case in its cell.
Cell = coin, timeframe, direction, body-size quintile, volatility tercile, and calendar period
(quarter for 5m, 15m, 1h; half-year for 4h; year, with body terciles, for 1d).
A cell needs at least 5 placebo cases. A test covering under 70% of its vector cases is INCONCLUSIVE.

## Timing (no hindsight)
A zone exists from its candle's close. A condition is judged at a candle's close using candles up to it; a
market entry is at the **next** candle's open. A limit rests from the candle after the zone is created. A stop in
the fill candle counts, a target in the fill candle does not, and the stop is taken first when both are touched.
Standard trade: stop 1 ATR, target 1 ATR (ATR of the zone candle), 48-candle time exit.
"Toward the close" means in the vector's direction.

## Experiments (T = the five timeframes)
| Id | Condition | Trade or measure | Tests |
|---|---|---|---|
| V06 stacked | another same-direction zone, not fully recovered and at most 480 candles old, has its body within 1 ATR of the new one | limit at 50% of the new zone | 5 |
| V07 failed p=25,50,75,100 | level p reached; within 12 candles, without reaching p+25, a candle closes back beyond level p-25 | market, toward the close | 20 |
| V08 speed | 50% first reached in 1 candle (fast), after more than 6 (slow), or with 25-to-50 taking fewer candles than 0-to-25 (accelerating) | chance of 75% in the next 48 candles; cases where the same candle already reached 75% are left out | 15 |
| V09 age | 25% first reached at age 1-6, 7-48, 49-480 candles | limit at 25% | 15 |
| V10 direction | bullish; bearish | limit at 50% | 10 |
| V11 continuation | after 50% is reached, a close beyond the vector's close within 24 candles | market, toward the close | 5 |
| V12 reversal | after 100% is reached, a close at least 0.5 ATR beyond the vector's open within 12 candles | market, against the vector | 5 |
| V13 alignment | at the first 50% touch, a higher-timeframe zone of the same direction, closed by then and not fully recovered, overlaps the body (5m-1h, 15m-4h, 1h-1d, 4h-1d) | limit at 50% | 4 |
| V14a fresh FVG with vector | a same-direction 3-candle gap not yet traded through overlaps the zone at the first 50% touch | limit at 50% | 5 |
| V14b fresh against used gap (no vectors) | first touch of a gap, against a touch after it was fully traded through; difference within coin-direction-quarter cells | limit at the gap's near edge, gap direction | 5 |
| V15 volume | vector volume >= 3x its average: against placebo; and against vectors of 1.5-2x | limit at 50% | 10 |
| V16 sweep | the candle first reaching 50% also takes the prior 20 candles' extreme and closes back inside it | market, toward the close | 5 |
| V17 regime at creation | with or against the 200-candle EMA; ATR/price in the top or bottom third of the prior 500 candles | limit at 50% | 20 |

124 tests. **Holm correction across all 124.**

## Statistics
- Primary: difference in mean gross R (in percentage points for V08), week-block bootstrap, 20,000 draws.
- Minimum sample: 200 vector cases over 52 distinct weeks; otherwise INCONCLUSIVE.
- Periods: development 2019-2022, validation 2023-2024, out of sample 2025-2026. Earlier work, Round 1
  included, has seen these candles, so out of sample is not untouched. Nothing is fitted to any period.
- Walk-forward stability: the difference is above zero in at least 75% of calendar years with 30+ cases.
- Costs per round trip: 0.09% fee (base); 0.14% (fee + 0.02% spread + 0.03% slippage); 0.25% (severe).
- Drawdown and consecutive losses: trades in time order, one open trade per coin, base cost.
- Reported by coin, direction and regime (description only, never a verdict).

## Verdicts, fixed now
- **CANDIDATE for forward paper testing:** enough sample; difference above zero in all three periods; Holm
  p < 0.05; out-of-sample 95% interval above zero; stable by year; and out-of-sample net R above zero at 0.14%.
  For V08 and V14b (no tradable claim) the last condition is dropped and the label is INFORMATIVE, not candidate.
- **REJECTED:** enough sample and the whole 95% interval is below +0.05R (V08: below +2 points).
- **INCONCLUSIVE:** everything else. Every test is listed in the report whatever its verdict.

## Clarifications, added before the first run
- A limit order rests 48 candles (V09 and V14b: 480). Level p is reached within 48 candles of the zone's creation
  wherever a row says "is reached" (V09: 480).
- A confirmation candle (V07, V11, V12) may be the reaching candle itself. "Beyond level p-25" means on the
  close's side of it.
- Thin cells: if a cell has fewer than 5 placebo cases, the coarser cell (coin, timeframe, direction, body
  quintile, year) is used instead; a case with fewer than 5 there is left out and counts against coverage.
- V06 "within 1 ATR": the gap between the two bodies. V13: the higher-timeframe candle must have closed.
- V14: gaps under 0.1 ATR ignored. A "used" touch needs a full trade-through, then a close back beyond the near
  edge, then a return to it.
- V15 against placebo uses all placebo zones in the cell (ordinary candles have no comparable volume).
