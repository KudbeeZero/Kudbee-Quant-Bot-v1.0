# Kudbee paper bot: current picture

Written by the bot at 2027-01-02T09:02:56+00:00. All times UTC.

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
| Last 24 hours | 16 | 0 (0%) | -17.1R | -1.070R | -16.0R |
| Last 7 days | 78 | 17 (22%) | -46.3R | -0.594R | -40.9R |
| Last 30 days | 200 | 53 (26%) | -52.2R | -0.261R | -40.7R |
| Current rules (since 2026-07-01) | 1251 | 395 (32%) | -89.0R | -0.071R | +18.0R |
| All time | 1924 | 561 (29%) | -319.5R | -0.166R | -121.6R |
| Side test: let winners run | 47 | 4 (8%) | -36.5R | -0.776R | -33.2R |
| Side test: no zone ahead | 25 | 3 (12%) | -17.9R | -0.715R | -16.1R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 810 | 260 (32%) | -65.0R | -0.080R | +5.1R |
| trend(_cts) | 441 | 135 (31%) | -23.9R | -0.054R | +12.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 129 | 45 (35%) | +14.6R | +0.113R | +22.0R |
| AVAXUSDT | 140 | 34 (24%) | -41.2R | -0.294R | -31.5R |
| BNBUSDT | 117 | 30 (26%) | -24.7R | -0.211R | -11.7R |
| BTCUSDT | 128 | 36 (28%) | -19.5R | -0.152R | -1.2R |
| DOGEUSDT | 122 | 45 (37%) | +16.2R | +0.133R | +25.7R |
| DOTUSDT | 103 | 40 (39%) | +9.2R | +0.089R | +15.4R |
| ETHUSDT | 141 | 41 (29%) | -26.7R | -0.189R | -13.1R |
| LINKUSDT | 126 | 40 (32%) | -21.1R | -0.167R | -12.2R |
| SOLUSDT | 122 | 40 (33%) | -13.0R | -0.107R | -2.7R |
| XRPUSDT | 123 | 44 (36%) | +17.1R | +0.139R | +27.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 596 | 193 (32%) | -24.1R | -0.040R | +28.4R |
| short | 655 | 202 (31%) | -64.8R | -0.099R | -10.5R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 764 | 269 (35%) | +39.9R | +0.052R | +105.1R |
| 60 | 418 | 112 (27%) | -98.3R | -0.235R | -64.3R |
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
| 2026-12 | 185 | 53 (29%) | -36.2R | -0.196R | -25.7R |
| 2027-01 | 16 | 0 (0%) | -17.1R | -1.070R | -16.0R |

## Active trades (15)

- `5bff9cf7` XRPUSDT short (core), entry 0.731407, stop 0.74105, target 0.702479, limit order not filled yet
- `9da1f5f3` DOGEUSDT short (core), entry 0.044148, stop 0.0449762, target 0.0416634, limit order not filled yet
- `0160e77f` AVAXUSDT short (core), entry 5.43046, stop 5.52325, target 5.15211, limit order not filled yet
- `58e103fb` LINKUSDT short (core), entry 7.23745, stop 7.37212, target 6.83341, limit order not filled yet
- `6f76c3de` DOTUSDT short (core), entry 0.513875, stop 0.525125, target 0.480125, limit order not filled yet
- `54b889a5` DOGEUSDT short (trend(_cts)), entry 0.044148, stop 0.0449762, target 0.0416634, limit order not filled yet
- `2ab8ff8e` BTCUSDT short (core), entry 46955.1, stop 47718, target 44666.3, in the trade
- `0066eabb` BNBUSDT short (core), entry 445.982, stop 451.875, target 428.304, in the trade
- `4d286ddb` SOLUSDT short (core), entry 57.7048, stop 58.7538, target 54.558, in the trade
- `f60dfe69` ADAUSDT short (core), entry 0.120786, stop 0.1237, target 0.112043, in the trade
- `532201cd` XRPUSDT short (trend(_cts)), entry 0.72017, stop 0.730788, target 0.688316, in the trade
- `df3ecebf` LINKUSDT short (trend(_cts)), entry 7.14105, stop 7.28538, target 6.70809, in the trade
- `515c4f1b` AVAXUSDT short (trend(_cts)), entry 5.33741, stop 5.43588, target 5.04202, in the trade
- `11aac811` DOTUSDT short (trend(_cts)), entry 0.494893, stop 0.50625, target 0.460821, in the trade
- `ab32cc64` ADAUSDT short (trend(_cts)), entry 0.118327, stop 0.120887, target 0.110645, limit order not filled yet

## Last 20 closed

- `6602e8bb` ETHUSDT long (trend(_cts)), entry 1614.48, -1.09R after fees, closed 2027-01-01T22:02
- `b64e5288` SOLUSDT long (core), entry 60.4709, -1.08R after fees, closed 2027-01-01T22:02
- `600fd57d` ETHUSDT long (core), entry 1600.39, -1.09R after fees, closed 2027-01-01T22:02
- `bf210ec4` LINKUSDT long (core), entry 7.5743, -1.08R after fees, closed 2027-01-01T15:03
- `ef8f8287` ADAUSDT long (core), entry 0.130275, -1.06R after fees, closed 2027-01-01T15:03
- `975378c2` ETHUSDT long (trend(_cts)), entry 1617.21, -1.10R after fees, closed 2027-01-01T15:03
- `eb9e7544` SOLUSDT long (core), entry 60.8537, -1.09R after fees, closed 2027-01-01T15:03
- `73ef9f1a` DOGEUSDT short (core), entry 0.0460862, -1.06R after fees, closed 2027-01-01T14:03
- `6dc560a5` LINKUSDT short (trend(_cts)), entry 7.40957, -1.05R after fees, closed 2027-01-01T11:03
- `b8e779aa` XRPUSDT short (trend(_cts)), entry 0.740962, -1.07R after fees, closed 2027-01-01T11:03
- `9d157a62` ADAUSDT short (core), entry 0.124293, -1.05R after fees, closed 2027-01-01T11:03
- `9ef9fe3e` DOTUSDT short (core), entry 0.525696, -1.05R after fees, closed 2027-01-01T11:03
- `08954b64` AVAXUSDT short (core), entry 5.50893, -1.05R after fees, closed 2027-01-01T11:03
- `d6890a5b` AVAXUSDT short (trend(_cts)), entry 5.49161, -1.07R after fees, closed 2027-01-01T10:02
- `e50db877` DOGEUSDT short (trend(_cts)), entry 0.0460686, -1.07R after fees, closed 2027-01-01T10:02
- `f1bdc062` LINKUSDT short (core), entry 7.39139, -1.05R after fees, closed 2027-01-01T10:02
- `9fb22486` ETHUSDT long (trend(_cts)), entry 1631.67, -1.05R after fees, closed 2026-12-31T17:02
- `e16d2e83` SOLUSDT long (core), entry 62.3284, -1.05R after fees, closed 2026-12-31T16:02
- `e1e06e68` SOLUSDT long (trend(_cts)), entry 61.253, -1.05R after fees, closed 2026-12-31T16:02
- `adb59f66` ETHUSDT long (core), entry 1637.91, -1.06R after fees, closed 2026-12-31T16:02

## Scans

Last scan: 2027-01-02T09:02:55.422792+00:00. The bot scanned in 24 of the last 24 hours and 64 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
