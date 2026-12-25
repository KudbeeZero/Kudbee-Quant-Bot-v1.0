# Kudbee paper bot: current picture

Written by the bot at 2026-12-25T12:02:55+00:00. All times UTC.

## How to read this

- Paper trading only. No real money is traded.
- R = the amount risked on one trade. +3R is a full target, -1R is a full stop.
- Quote after-fee results. Before-fee results look better than the bot really does.
- Win rate alone misleads: with a 3R target, break-even is about 25% before fees.
- Core and trend often log the same signal, so their trades are not independent. 'unique_signals' counts each signal once.
- 7- and 30-day results are mostly luck at this sample size. Do not call a trend from them.
- All-time totals mix in old setups that were dropped. Use 'current_rules' to judge the bot today.
- The 'runner(_run)' book is a side test. It is left out of every total here except its own row.
- The breakdowns describe the past; they are not advice. '50% confluence beats 60%+' was tested on 2019-2024 prices and did not hold, so do not suggest dropping the 60%+ trades (MEMORY §99).
- Cancelled = a limit order that never filled. It is not a loss.

## Results

| Period | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| Last 24 hours | 1 | 1 (100%) | +2.9R | +2.937R | +3.0R |
| Last 7 days | 32 | 12 (38%) | +3.4R | +0.106R | +5.4R |
| Last 30 days | 154 | 38 (25%) | -31.9R | -0.207R | -23.2R |
| Current rules (since 2026-07-01) | 1167 | 378 (32%) | -36.2R | -0.031R | +64.8R |
| All time | 1840 | 544 (30%) | -266.8R | -0.145R | -74.7R |
| Side test: let winners run | 0 | - | - | - | - |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 755 | 245 (32%) | -38.2R | -0.051R | +28.1R |
| trend(_cts) | 412 | 133 (32%) | +2.0R | +0.005R | +36.7R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 119 | 41 (34%) | +16.3R | +0.137R | +23.1R |
| AVAXUSDT | 131 | 33 (25%) | -32.8R | -0.250R | -23.7R |
| BNBUSDT | 113 | 29 (26%) | -22.6R | -0.200R | -9.9R |
| BTCUSDT | 123 | 36 (29%) | -14.4R | -0.117R | +3.5R |
| DOGEUSDT | 111 | 41 (37%) | +17.0R | +0.153R | +25.7R |
| DOTUSDT | 97 | 38 (39%) | +12.2R | +0.126R | +18.1R |
| ETHUSDT | 128 | 41 (32%) | -12.6R | -0.098R | -0.1R |
| LINKUSDT | 116 | 39 (34%) | -12.3R | -0.106R | -4.2R |
| SOLUSDT | 114 | 39 (34%) | -5.7R | -0.050R | +4.1R |
| XRPUSDT | 115 | 41 (36%) | +18.7R | +0.163R | +28.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 567 | 193 (34%) | +7.0R | +0.012R | +57.4R |
| short | 600 | 185 (31%) | -43.2R | -0.072R | +7.4R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 712 | 256 (36%) | +64.4R | +0.090R | +126.1R |
| 60 | 388 | 108 (28%) | -72.3R | -0.186R | -40.5R |
| 70 | 53 | 10 (19%) | -27.1R | -0.511R | -20.8R |
| 80 | 13 | 4 (31%) | -0.2R | -0.014R | +1.1R |
| 90 | 1 | 0 (0%) | -1.1R | -1.104R | -1.0R |

## Current rules by month closed

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 2026-07 | 352 | 92 (26%) | -115.8R | -0.329R | -83.2R |
| 2026-08 | 339 | 114 (34%) | -5.1R | -0.015R | +34.4R |
| 2026-09 | 158 | 63 (40%) | +40.9R | +0.259R | +51.4R |
| 2026-11 | 201 | 73 (36%) | +44.2R | +0.220R | +57.0R |
| 2026-12 | 117 | 36 (31%) | -0.6R | -0.005R | +5.2R |

## Active trades (5)

- `1472cfb5` ETHUSDT long (core), entry 1589.97, stop 1569.6, target 1651.1, limit order not filled yet
- `215595e9` XRPUSDT long (core), entry 0.818779, stop 0.80785, target 0.851564, limit order not filled yet
- `24082a01` ETHUSDT long (trend(_cts)), entry 1589.97, stop 1569.6, target 1651.1, limit order not filled yet
- `8cc7ad11` BTCUSDT long (core), entry 50266, stop 49611.7, target 52228.6, limit order not filled yet
- `0bce0105` LINKUSDT long (core), entry 8.01327, stop 7.91887, target 8.29645, limit order not filled yet

## Last 20 closed

- `172ca9ee` ETHUSDT long (core), entry 1531.41, +2.94R after fees, closed 2026-12-24T17:59
- `43a83718` ADAUSDT short (core), entry 0.126671, -0.66R after fees, closed 2026-12-24T11:00
- `990cc5e8` AVAXUSDT short (trend(_cts)), entry 5.70139, -1.04R after fees, closed 2026-12-23T23:36
- `3586ae27` DOTUSDT short (core), entry 0.541536, -1.03R after fees, closed 2026-12-23T23:36
- `31857a52` AVAXUSDT short (core), entry 5.70139, -1.03R after fees, closed 2026-12-23T23:36
- `35899a95` DOGEUSDT long (core), entry 0.0510487, -1.04R after fees, closed 2026-12-23T04:58
- `cb03316b` ETHUSDT short (core), entry 1472.16, -1.05R after fees, closed 2026-12-23T00:00
- `4b465c1a` AVAXUSDT short (core), entry 5.75157, +2.91R after fees, closed 2026-12-22T19:43
- `70563d6a` DOTUSDT short (trend(_cts)), entry 0.552411, +2.94R after fees, closed 2026-12-22T19:43
- `3777ca79` LINKUSDT short (trend(_cts)), entry 7.72414, +1.54R after fees, closed 2026-12-22T19:43
- `052a1f1f` AVAXUSDT short (trend(_cts)), entry 5.77455, +2.92R after fees, closed 2026-12-22T19:43
- `6c600674` DOGEUSDT short (trend(_cts)), entry 0.0479075, +0.04R after fees, closed 2026-12-22T19:43
- `3d00f74e` ADAUSDT short (trend(_cts)), entry 0.126668, +2.93R after fees, closed 2026-12-22T19:43
- `b95639cf` DOTUSDT short (core), entry 0.552411, +2.94R after fees, closed 2026-12-22T19:43
- `98978d69` LINKUSDT short (core), entry 7.72414, +1.54R after fees, closed 2026-12-22T19:43
- `2fc3e5e7` DOGEUSDT short (core), entry 0.0479075, +0.04R after fees, closed 2026-12-22T19:43
- `6b065d29` ADAUSDT short (core), entry 0.126668, +2.93R after fees, closed 2026-12-22T19:43
- `667799fb` SOLUSDT short (core), entry 57.9011, +0.52R after fees, closed 2026-12-22T19:43
- `ec395496` XRPUSDT short (trend(_cts)), entry 0.751159, -1.08R after fees, closed 2026-12-22T12:15
- `97dff97e` XRPUSDT short (core), entry 0.751159, -1.08R after fees, closed 2026-12-22T12:15

## Scans

Last scan: 2026-12-25T12:02:55.153116+00:00. The bot scanned in 7 of the last 24 hours and 16 of the last 72. The goal is every hour.

## Where to look for more

- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
