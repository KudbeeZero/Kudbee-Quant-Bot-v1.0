# Vector Candle Recovery Intelligence Lab

Owner directive, 2026-12-28. Research only, paper only. No existing strategy behaviour changes without owner approval.
Mission: find what works, what does not, and why, after fees.

## 1. What exists (audit, 2026-12-28)

| Where | What it does | "Recovered" means |
|---|---|---|
| `signals/pvsra.py` | Classifies the four vector types (10-candle volume average) | n/a |
| `signals/vector_zones.py` | "Zone nearby / ahead" flags for a signal (§102) | price reached the body top AND bottom at any time |
| `intelligence/vector_tracker.py` | Writes zones to D1 (off: no D1 keys) | both body edges, later candles |
| `intelligence/local_store.py` | `/vectors` snapshot, newest 50 | both body edges, later candles |
| `events/recovery.py` | Survival curve against a shifted random zone | price leaves the **wick** box and comes back |
| `scenarios/btmm.py` | Retest-rejection and sweep setups | last climax candle's **wick** box |
| `confluence/stack.py` | Live `v_vector` vote: climax candles only | not used |
| `pinescript/pvsra_vector_candles.pine` | Colours candles | not tracked |

Three definitions of one word, and the pine average includes the current candle while Python uses the previous ten
(Python is the reference here). Missing everywhere: partial recovery (25/50/75), recovery timing, a matched
ordinary-candle control, and persistent history.

Already tested (MEMORY): binary recovery is no more likely than for a random zone; a zone ahead or behind adds
nothing that confirmed (§102); the vector vote adds nothing measurable (§104). Those levels came from a backtester
that read too high (§124).

## 2. Definitions

- Zone: the vector candle's **body**. Wick zones are a separate variant.
- Recovery runs from the close back towards the open. Bullish: from body top down. Bearish: from body bottom up.
  Level p = close − p × (close − open).
- A zone starts on the candle after the vector. A candle that crosses several milestones reaches all of them.
- Bodies under 0.1 ATR are left out (no meaningful zone). Closed candles only.
- A zone's ID is `SYMBOL:timeframe:open time`, so recomputing after a restart cannot count it twice.

## 3. Round 1 preregistration (V01 to V05), fixed before any result

**Data:** ten coins from `universe.TOP_10_CRYPTO`; 1h, 4h, 1d (4h and 1d built from complete 1h candles).
5m and 15m follow once the 1h result is known. **Periods:** development 2019-01 to 2022-12, validation 2023-01 to
2024-12, out of sample 2025-01 to 2026-12-25. Earlier project studies have seen this data, not these measures.

**Control:** ordinary (non-vector) candles with the same coin, direction, body size in ATR (quintile), volatility
(ATR/price tercile) and calendar quarter, measured identically. Each vector is compared with the average control in
its own cell.

**V05 progression (primary):** P(next milestone within 48 candles | this milestone was first reached within 48
candles), for 25→50, 50→75, 75→100. Difference = vector minus matched control. Nine tests (three steps × three
timeframes), Holm correction.

**V01 to V04 rejection:** a limit at the 25/50/75/100% level in the vector's direction, target and stop 1 ATR
(symmetric, so this measures the signal, not the exit), 48-candle limit, 0.09% round-trip fee. A stop in the fill
candle is a loss; a target in the fill candle is not counted; stop before target within a candle. Twelve tests,
Holm correction, difference against the same trade on control candles.

**Intervals:** bootstrap resampling whole weeks (one week across all coins is one block).

**Verdicts**
- *Candidate for forward paper testing:* difference above zero in all three periods, Holm p < 0.05, out-of-sample
  interval above zero, and (V01 to V04) positive out-of-sample net expectancy.
- *Rejected:* the whole 95% interval of the difference is below +2 percentage points (V05) or +0.05R (V01 to V04).
- *Inconclusive:* anything else.

**Also reported:** sample size, weeks, hit rates, median candles to each milestone, win rate, net expectancy, profit
factor, max drawdown, favourable and adverse excursion, fee sensitivity (0%, 0.09%, 0.20%). All coins pooled;
per-coin tables are descriptive only.

**Not modelled in Round 1:** spread, slippage, portfolio exposure. They matter only for a candidate.

## 4. Later rounds (each gets its own preregistration before its first run)

| Round | Experiments |
|---|---|
| 2 | V06 vector-to-vector, V07 stacked, V08 rule of three, V09 speed, V10 failed recovery, V11 age, V12 colour |
| 3 | V13 EMA, V14 M/W, V15 liquidity sweep, V16 session, V17 multi-timeframe, V18 FVG, V19 M-level |
| 4 | V20 recovery-based exits, then forward paper testing of candidates only |

The more that is tested, the more will pass by luck: corrections are applied within a round, and a candidate from
any round must then hold up in forward paper trading.

## Status 2026-12-28
Round 1 and Round 2 (owner's V06-V17 list, which replaces the numbering above) are done: no candidates (MEMORY
§126, §128). A results page exists (`vector-lab.html`). Open: the deferred ideas in the Round 2 preregistration,
V20 recovery exits (no candidate to test them on), a stored zone history, and zone charts.

## 5. Deliverables and order

1. This plan. 2. `signals/vector_recovery.py` and tests. 3. Round 1 script and report. 4. Persistent store
(written by the hourly scan, off by default). 5. Rounds 2 to 4. 6. Command Center vector page, built only from
engine output, after measurement is settled.
