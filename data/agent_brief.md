# Kudbee paper bot: current picture

Written by the bot at 2026-12-27T03:03:09+00:00. All times UTC.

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
| Last 24 hours | 3 | 1 (33%) | -0.6R | -0.214R | -0.4R |
| Last 7 days | 36 | 13 (36%) | +1.6R | +0.044R | +4.0R |
| Last 30 days | 148 | 39 (26%) | -23.6R | -0.160R | -15.3R |
| Current rules (since 2026-07-01) | 1175 | 379 (32%) | -42.2R | -0.036R | +59.4R |
| All time | 1848 | 545 (30%) | -272.8R | -0.148R | -80.2R |
| Side test: let winners run | 5 | 0 (0%) | -5.4R | -1.073R | -5.0R |
| Side test: no zone ahead | 0 | - | - | - | - |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 762 | 246 (32%) | -43.1R | -0.057R | +23.7R |
| trend(_cts) | 413 | 133 (32%) | +0.9R | +0.002R | +35.7R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 120 | 42 (35%) | +17.8R | +0.148R | +24.7R |
| AVAXUSDT | 131 | 33 (25%) | -32.8R | -0.250R | -23.7R |
| BNBUSDT | 113 | 29 (26%) | -22.6R | -0.200R | -9.9R |
| BTCUSDT | 125 | 36 (29%) | -16.6R | -0.133R | +1.5R |
| DOGEUSDT | 111 | 41 (37%) | +17.0R | +0.153R | +25.7R |
| DOTUSDT | 97 | 38 (39%) | +12.2R | +0.126R | +18.1R |
| ETHUSDT | 131 | 41 (31%) | -15.8R | -0.121R | -3.1R |
| LINKUSDT | 117 | 39 (33%) | -13.4R | -0.114R | -5.2R |
| SOLUSDT | 114 | 39 (34%) | -5.7R | -0.050R | +4.1R |
| XRPUSDT | 116 | 41 (35%) | +17.6R | +0.152R | +27.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 573 | 193 (34%) | +0.6R | +0.001R | +51.4R |
| short | 602 | 186 (31%) | -42.8R | -0.071R | +8.0R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 717 | 257 (36%) | +61.6R | +0.086R | +123.6R |
| 60 | 391 | 108 (28%) | -75.5R | -0.193R | -43.5R |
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
| 2026-12 | 125 | 37 (30%) | -6.5R | -0.052R | -0.3R |

## Active trades (15)

- `5c3d976e` XRPUSDT short (core), entry 0.805668, stop 0.816275, target 0.773846, limit order not filled yet
- `dff27431` DOGEUSDT short (core), entry 0.0494534, stop 0.0501337, target 0.0474123, limit order not filled yet
- `4d74d533` SOLUSDT short (core), entry 60.0457, stop 60.74, target 57.9629, limit order not filled yet
- `f381eb47` LINKUSDT short (core), entry 7.833, stop 7.923, target 7.563, limit order not filled yet
- `af65ca08` DOTUSDT short (trend(_cts)), entry 0.541446, stop 0.550125, target 0.515411, limit order not filled yet
- `de665304` ADAUSDT short (trend(_cts)), entry 0.127096, stop 0.128875, target 0.121761, limit order not filled yet
- `a49910d5` DOGEUSDT short (trend(_cts)), entry 0.0492052, stop 0.0497763, target 0.047492, limit order not filled yet
- `17dca0f4` AVAXUSDT short (trend(_cts)), entry 5.72907, stop 5.7955, target 5.52979, limit order not filled yet
- `48064957` DOTUSDT short (core), entry 0.541393, stop 0.54975, target 0.516321, limit order not filled yet
- `d382813b` SOLUSDT short (trend(_cts)), entry 60.2168, stop 60.8575, target 58.2946, limit order not filled yet
- `b247100a` ADAUSDT short (core), entry 0.127573, stop 0.129212, target 0.122655, limit order not filled yet
- `78886e17` AVAXUSDT short (core), entry 5.71734, stop 5.77937, target 5.53123, limit order not filled yet
- `f692b4a4` LINKUSDT short (trend(_cts)), entry 7.81837, stop 7.89863, target 7.57762, limit order not filled yet
- `628092c3` ETHUSDT long (core), entry 1578.83, stop 1567.02, target 1614.27, limit order not filled yet
- `8a877124` ETHUSDT long (trend(_cts)), entry 1578.83, stop 1567.02, target 1614.27, limit order not filled yet

## Last 20 closed

- `2b74d191` BTCUSDT short (core), entry 49098.9, -1.08R after fees, closed 2026-12-26T19:02
- `2b4686d4` ADAUSDT short (core), entry 0.130321, +1.51R after fees, closed 2026-12-26T15:02
- `f61c628a` ETHUSDT long (core), entry 1587.26, -1.07R after fees, closed 2026-12-26T05:02
- `24082a01` ETHUSDT long (trend(_cts)), entry 1589.97, -1.07R after fees, closed 2026-12-25T16:03
- `215595e9` XRPUSDT long (core), entry 0.818779, -1.07R after fees, closed 2026-12-25T16:03
- `1472cfb5` ETHUSDT long (core), entry 1589.97, -1.07R after fees, closed 2026-12-25T16:03
- `0bce0105` LINKUSDT long (core), entry 8.01327, -1.08R after fees, closed 2026-12-25T14:03
- `8cc7ad11` BTCUSDT long (core), entry 50266, -1.07R after fees, closed 2026-12-25T14:03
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

## Scans

Last scan: 2026-12-27T03:03:08.972832+00:00. The bot scanned in 24 of the last 24 hours and 48 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
