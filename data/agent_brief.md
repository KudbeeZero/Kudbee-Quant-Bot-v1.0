# Kudbee paper bot: current picture

Written by the bot at 2026-12-31T08:03:16+00:00. All times UTC.

## How to read this

- Paper trading only. No real money is traded.
- R = the amount risked on one trade. +3R is a full target, -1R is a full stop.
- Quote after-fee results. Before-fee results look better than the bot really does.
- Win rate alone misleads: with a 3R target, break-even is about 25% before fees.
- Core and trend often log the same signal, so their trades are not independent. 'unique_signals' counts each signal once.
- 7- and 30-day results are mostly luck at this sample size. Do not call a trend from them.
- All-time totals mix in old setups that were dropped. Use 'current_rules' to judge the bot today.
- 'runner(_run)' (let winners run) and 'zone-clear(_zc)' (skips trades with a vector zone ahead) are side tests. They are left out of every total here except their own rows.
- The breakdowns describe the past; they are not advice. '50% confluence beats 60%+' was tested on 2019-2024 prices and did not hold, so do not suggest dropping the 60%+ trades (MEMORY §99).
- Cancelled = a limit order that never filled. It is not a loss.

## Strategy

⬡ KUDBEE QUANT — What we do and why (paper only)

RULES
▸ 10 factors vote long or short; we act at 50% net agreement or more
▸ Never against the 800 EMA (the big trend)
▸ Limit entry on a 0.25 ATR pullback, so we don't chase
▸ Stop 1.5 ATR (= 1R), target 3R, time exit after 24 bars

WHY
▸ No single setup has proved itself here; stacking them is what we test
▸ Most trades lose. At 3R, break-even is about a 25% win rate before fees
▸ Fees matter: judge results after fees

WHAT THE TESTS SAY (after fees, 10 coins, 1h)
▸ 2019–2024: about +0.10R per trade
▸ 2024-06 to 2026-12: about +0.07R, and could be zero (95% range -0.01 to +0.15)
▸ Vector zones: no filter proven

TINO / TRADERS REALITY
We borrow his vector candles and EMAs. This is not his system and he does not endorse it.
“When you see a green vector candle appearing at the highs, understand that it's the market maker running retail shorts — price is coming back down. The vector candle is not your signal to buy.”
— Tino, Lesson 1 (2022-08-02), as quoted in a third-party transcript digest; not checked against the video.
We tested letting vector candles vote his way: no measurable difference, so the bot's vote is unchanged.

## Results

| Period | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| Last 24 hours | 10 | 3 (30%) | -4.2R | -0.423R | -3.5R |
| Last 7 days | 59 | 18 (30%) | -21.7R | -0.368R | -17.5R |
| Last 30 days | 174 | 53 (30%) | -24.6R | -0.141R | -14.7R |
| Current rules (since 2026-07-01) | 1224 | 395 (32%) | -60.2R | -0.049R | +45.0R |
| All time | 1897 | 561 (30%) | -290.8R | -0.153R | -94.6R |
| Side test: let winners run | 29 | 4 (14%) | -17.4R | -0.598R | -15.2R |
| Side test: no zone ahead | 19 | 2 (10%) | -15.5R | -0.818R | -14.1R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 793 | 260 (33%) | -47.0R | -0.059R | +22.1R |
| trend(_cts) | 431 | 135 (31%) | -13.3R | -0.031R | +22.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 126 | 45 (36%) | +17.8R | +0.141R | +25.0R |
| AVAXUSDT | 137 | 34 (25%) | -38.0R | -0.277R | -28.5R |
| BNBUSDT | 115 | 30 (26%) | -22.6R | -0.196R | -9.7R |
| BTCUSDT | 126 | 36 (29%) | -17.4R | -0.138R | +0.8R |
| DOGEUSDT | 120 | 45 (38%) | +18.4R | +0.153R | +27.7R |
| DOTUSDT | 101 | 40 (40%) | +11.3R | +0.112R | +17.4R |
| ETHUSDT | 136 | 41 (30%) | -21.3R | -0.157R | -8.1R |
| LINKUSDT | 123 | 40 (32%) | -17.9R | -0.145R | -9.2R |
| SOLUSDT | 118 | 40 (34%) | -8.8R | -0.074R | +1.3R |
| XRPUSDT | 122 | 44 (36%) | +18.2R | +0.149R | +28.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 578 | 193 (33%) | -4.9R | -0.008R | +46.4R |
| short | 646 | 202 (31%) | -55.3R | -0.086R | -1.5R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 751 | 269 (36%) | +53.6R | +0.071R | +118.1R |
| 60 | 404 | 112 (28%) | -83.3R | -0.206R | -50.3R |
| 70 | 55 | 10 (18%) | -29.3R | -0.533R | -22.8R |
| 80 | 13 | 4 (31%) | -0.2R | -0.014R | +1.1R |
| 90 | 1 | 0 (0%) | -1.1R | -1.104R | -1.0R |

## Current rules by month closed

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 2026-07 | 352 | 92 (26%) | -115.8R | -0.329R | -83.2R |
| 2026-08 | 339 | 114 (34%) | -5.1R | -0.015R | +34.4R |
| 2026-09 | 158 | 63 (40%) | +40.9R | +0.259R | +51.4R |
| 2026-11 | 201 | 73 (36%) | +44.2R | +0.220R | +57.0R |
| 2026-12 | 174 | 53 (30%) | -24.6R | -0.141R | -14.7R |

## Active trades (10)

- `b67cccee` BTCUSDT long (core), entry 48776.7, stop 48206.5, target 50487.4, limit order not filled yet
- `96ecf6ca` ETHUSDT long (core), entry 1565.41, stop 1543.68, target 1630.6, limit order not filled yet
- `68ca2fef` SOLUSDT long (core), entry 59.7111, stop 58.8175, target 62.3918, limit order not filled yet
- `0fccb00a` LINKUSDT long (core), entry 7.50995, stop 7.38362, target 7.88891, limit order not filled yet
- `ad424ce6` DOTUSDT long (core), entry 0.538125, stop 0.526875, target 0.571875, in the trade
- `5dc5d27f` BNBUSDT long (core), entry 470.702, stop 465.312, target 486.87, in the trade
- `777e2731` ADAUSDT long (core), entry 0.129689, stop 0.127225, target 0.137082, in the trade
- `161ddda5` AVAXUSDT long (core), entry 5.76952, stop 5.67062, target 6.0662, in the trade
- `9fb22486` ETHUSDT long (trend(_cts)), entry 1631.67, stop 1602.83, target 1718.2, limit order not filled yet
- `995e7fef` BTCUSDT long (trend(_cts)), entry 50844, stop 49991.1, target 53402.8, limit order not filled yet

## Last 20 closed

- `a061e758` DOGEUSDT short (trend(_cts)), entry 0.0457321, -1.07R after fees, closed 2026-12-30T23:03
- `23f67bdf` AVAXUSDT short (core), entry 5.50229, -1.07R after fees, closed 2026-12-30T23:03
- `0700a451` DOGEUSDT short (core), entry 0.0457321, -1.07R after fees, closed 2026-12-30T23:03
- `d65853cf` XRPUSDT short (core), entry 0.744218, -1.08R after fees, closed 2026-12-30T23:03
- `84756d64` XRPUSDT short (trend(_cts)), entry 0.741891, -1.09R after fees, closed 2026-12-30T22:03
- `c34b33a1` LINKUSDT short (core), entry 7.55532, -0.14R after fees, closed 2026-12-30T12:25
- `d3e27815` AVAXUSDT short (core), entry 5.59616, +0.17R after fees, closed 2026-12-30T12:25
- `adfea259` DOGEUSDT short (core), entry 0.0470123, +0.54R after fees, closed 2026-12-30T12:25
- `cb5c24bb` ADAUSDT short (core), entry 0.123495, -0.52R after fees, closed 2026-12-30T12:25
- `c35d8979` BNBUSDT short (core), entry 461.989, +1.11R after fees, closed 2026-12-30T12:25
- `9fc156d3` DOTUSDT short (core), entry 0.518607, +0.12R after fees, closed 2026-12-29T13:04
- `60c86209` ETHUSDT long (core), entry 1574.78, -1.08R after fees, closed 2026-12-29T08:03
- `2be0622f` DOGEUSDT short (trend(_cts)), entry 0.0476639, -0.08R after fees, closed 2026-12-29T05:03
- `18a13828` LINKUSDT short (core), entry 7.52846, -1.06R after fees, closed 2026-12-29T04:02
- `752f4a70` DOGEUSDT short (core), entry 0.0472975, -1.07R after fees, closed 2026-12-29T04:02
- `1529feba` DOTUSDT short (trend(_cts)), entry 0.518429, -1.05R after fees, closed 2026-12-29T04:02
- `e31f12c6` AVAXUSDT short (core), entry 5.58798, -1.07R after fees, closed 2026-12-29T04:02
- `ca932b7e` AVAXUSDT short (trend(_cts)), entry 5.59788, -1.07R after fees, closed 2026-12-29T04:02
- `bf96162a` ADAUSDT short (trend(_cts)), entry 0.123302, -1.06R after fees, closed 2026-12-29T04:02
- `390fc91c` XRPUSDT short (core), entry 0.781938, +0.78R after fees, closed 2026-12-29T04:02

## Scans

Last scan: 2026-12-31T08:03:16.296675+00:00. The bot scanned in 15 of the last 24 hours and 45 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
