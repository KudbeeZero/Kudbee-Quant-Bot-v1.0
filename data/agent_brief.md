# Kudbee paper bot: current picture

Written by the bot at 2026-12-27T12:03:04+00:00. All times UTC.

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
| Last 24 hours | 11 | 5 (46%) | -2.9R | -0.262R | -2.0R |
| Last 7 days | 44 | 17 (39%) | -0.6R | -0.014R | +2.3R |
| Last 30 days | 157 | 43 (27%) | -27.0R | -0.172R | -17.9R |
| Current rules (since 2026-07-01) | 1184 | 383 (32%) | -45.5R | -0.038R | +56.8R |
| All time | 1857 | 549 (30%) | -276.1R | -0.149R | -82.8R |
| Side test: let winners run | 6 | 0 (0%) | -6.5R | -1.075R | -6.0R |
| Side test: no zone ahead | 4 | 0 (0%) | -4.4R | -1.097R | -4.0R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 768 | 250 (33%) | -43.8R | -0.057R | +23.4R |
| trend(_cts) | 416 | 133 (32%) | -1.7R | -0.004R | +33.3R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 120 | 42 (35%) | +17.8R | +0.148R | +24.7R |
| AVAXUSDT | 133 | 33 (25%) | -34.9R | -0.263R | -25.7R |
| BNBUSDT | 113 | 29 (26%) | -22.6R | -0.200R | -9.9R |
| BTCUSDT | 125 | 36 (29%) | -16.6R | -0.133R | +1.5R |
| DOGEUSDT | 113 | 42 (37%) | +17.3R | +0.153R | +26.2R |
| DOTUSDT | 98 | 38 (39%) | +11.8R | +0.120R | +17.7R |
| ETHUSDT | 131 | 41 (31%) | -15.8R | -0.121R | -3.1R |
| LINKUSDT | 119 | 40 (34%) | -14.6R | -0.122R | -6.1R |
| SOLUSDT | 115 | 40 (35%) | -5.7R | -0.049R | +4.2R |
| XRPUSDT | 117 | 42 (36%) | +17.8R | +0.152R | +27.4R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 573 | 193 (34%) | +0.6R | +0.001R | +51.4R |
| short | 611 | 190 (31%) | -46.1R | -0.075R | +5.3R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 724 | 259 (36%) | +58.2R | +0.080R | +120.7R |
| 60 | 393 | 110 (28%) | -75.3R | -0.192R | -43.1R |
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
| 2026-12 | 134 | 41 (31%) | -9.8R | -0.074R | -2.9R |

## Active trades (8)

- `de665304` ADAUSDT short (trend(_cts)), entry 0.127096, stop 0.128875, target 0.121761, limit order not filled yet
- `a49910d5` DOGEUSDT short (trend(_cts)), entry 0.0492052, stop 0.0497763, target 0.047492, limit order not filled yet
- `48064957` DOTUSDT short (core), entry 0.541393, stop 0.54975, target 0.516321, limit order not filled yet
- `d382813b` SOLUSDT short (trend(_cts)), entry 60.2168, stop 60.8575, target 58.2946, limit order not filled yet
- `b247100a` ADAUSDT short (core), entry 0.127573, stop 0.129212, target 0.122655, limit order not filled yet
- `628092c3` ETHUSDT long (core), entry 1578.83, stop 1567.02, target 1614.27, limit order not filled yet
- `8a877124` ETHUSDT long (trend(_cts)), entry 1578.83, stop 1567.02, target 1614.27, limit order not filled yet
- `c13c0f98` XRPUSDT short (core), entry 0.803489, stop 0.810625, target 0.782082, limit order not filled yet

## Last 20 closed

- `bec2f511` DOGEUSDT short (core), entry 0.0485273, -1.09R after fees, closed 2026-12-27T09:02
- `f692b4a4` LINKUSDT short (trend(_cts)), entry 7.81837, -1.09R after fees, closed 2026-12-27T09:02
- `78886e17` AVAXUSDT short (core), entry 5.71734, -1.08R after fees, closed 2026-12-27T09:02
- `17dca0f4` AVAXUSDT short (trend(_cts)), entry 5.72907, -1.08R after fees, closed 2026-12-27T09:02
- `af65ca08` DOTUSDT short (trend(_cts)), entry 0.541446, -0.47R after fees, closed 2026-12-27T09:02
- `f381eb47` LINKUSDT short (core), entry 7.833, -0.07R after fees, closed 2026-12-27T08:02
- `4d74d533` SOLUSDT short (core), entry 60.0457, +0.03R after fees, closed 2026-12-27T06:02
- `dff27431` DOGEUSDT short (core), entry 0.0494534, +1.38R after fees, closed 2026-12-27T04:03
- `5c3d976e` XRPUSDT short (core), entry 0.805668, +0.15R after fees, closed 2026-12-27T04:03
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

## Scans

Last scan: 2026-12-27T12:03:04.383304+00:00. The bot scanned in 24 of the last 24 hours and 55 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
