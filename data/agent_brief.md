# Kudbee paper bot: current picture

Written by the bot at 2027-01-01T14:03:27+00:00. All times UTC.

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
| Last 24 hours | 19 | 0 (0%) | -20.1R | -1.057R | -19.0R |
| Last 7 days | 75 | 17 (23%) | -43.0R | -0.573R | -37.9R |
| Last 30 days | 193 | 53 (28%) | -44.6R | -0.231R | -33.7R |
| Current rules (since 2026-07-01) | 1244 | 395 (32%) | -81.4R | -0.065R | +25.0R |
| All time | 1917 | 561 (29%) | -311.9R | -0.163R | -114.6R |
| Side test: let winners run | 42 | 4 (10%) | -31.1R | -0.739R | -28.2R |
| Side test: no zone ahead | 24 | 2 (8%) | -20.8R | -0.868R | -19.1R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 805 | 260 (32%) | -59.6R | -0.074R | +10.1R |
| trend(_cts) | 439 | 135 (31%) | -21.8R | -0.050R | +14.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 128 | 45 (35%) | +15.7R | +0.122R | +23.0R |
| AVAXUSDT | 140 | 34 (24%) | -41.2R | -0.294R | -31.5R |
| BNBUSDT | 117 | 30 (26%) | -24.7R | -0.211R | -11.7R |
| BTCUSDT | 128 | 36 (28%) | -19.5R | -0.152R | -1.2R |
| DOGEUSDT | 122 | 45 (37%) | +16.2R | +0.133R | +25.7R |
| DOTUSDT | 103 | 40 (39%) | +9.2R | +0.089R | +15.4R |
| ETHUSDT | 138 | 41 (30%) | -23.4R | -0.170R | -10.1R |
| LINKUSDT | 125 | 40 (32%) | -20.0R | -0.160R | -11.2R |
| SOLUSDT | 120 | 40 (33%) | -10.9R | -0.091R | -0.7R |
| XRPUSDT | 123 | 44 (36%) | +17.1R | +0.139R | +27.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 589 | 193 (33%) | -16.5R | -0.028R | +35.4R |
| short | 655 | 202 (31%) | -64.8R | -0.099R | -10.5R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 761 | 269 (35%) | +43.1R | +0.057R | +108.1R |
| 60 | 414 | 112 (27%) | -93.9R | -0.227R | -60.3R |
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
| 2027-01 | 9 | 0 (0%) | -9.5R | -1.058R | -9.0R |

## Active trades (5)

- `600fd57d` ETHUSDT long (core), entry 1600.39, stop 1585.17, target 1646.07, in the trade
- `eb9e7544` SOLUSDT long (core), entry 60.8537, stop 60.2162, target 62.7662, in the trade
- `975378c2` ETHUSDT long (trend(_cts)), entry 1617.21, stop 1602.33, target 1661.85, in the trade
- `ef8f8287` ADAUSDT long (core), entry 0.130275, stop 0.128325, target 0.136125, limit order not filled yet
- `bf210ec4` LINKUSDT long (core), entry 7.5743, stop 7.49212, target 7.82084, limit order not filled yet

## Last 20 closed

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
- `3596d0f5` BTCUSDT long (core), entry 50929.1, -1.05R after fees, closed 2026-12-31T16:02
- `3b98d073` BNBUSDT long (trend(_cts)), entry 472.498, -1.06R after fees, closed 2026-12-31T16:02
- `995e7fef` BTCUSDT long (trend(_cts)), entry 50844, -1.05R after fees, closed 2026-12-31T16:02
- `777e2731` ADAUSDT long (core), entry 0.129689, -1.05R after fees, closed 2026-12-31T16:02
- `5dc5d27f` BNBUSDT long (core), entry 470.702, -1.08R after fees, closed 2026-12-31T16:02
- `ad424ce6` DOTUSDT long (core), entry 0.538125, -1.04R after fees, closed 2026-12-31T16:02
- `161ddda5` AVAXUSDT long (core), entry 5.76952, -1.05R after fees, closed 2026-12-31T10:02

## Scans

Last scan: 2027-01-01T14:03:27.254475+00:00. The bot scanned in 24 of the last 24 hours and 45 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
