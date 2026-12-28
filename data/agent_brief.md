# Kudbee paper bot: current picture

Written by the bot at 2026-12-28T13:03:31+00:00. All times UTC.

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
| Last 24 hours | 9 | 4 (44%) | -0.1R | -0.015R | +0.7R |
| Last 7 days | 53 | 22 (42%) | +0.3R | +0.006R | +4.1R |
| Last 30 days | 167 | 48 (29%) | -27.1R | -0.162R | -17.2R |
| Current rules (since 2026-07-01) | 1194 | 388 (32%) | -45.7R | -0.038R | +57.5R |
| All time | 1867 | 554 (30%) | -276.2R | -0.148R | -82.1R |
| Side test: let winners run | 10 | 0 (0%) | -10.8R | -1.081R | -10.0R |
| Side test: no zone ahead | 6 | 0 (0%) | -6.5R | -1.088R | -6.0R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 773 | 253 (33%) | -42.1R | -0.054R | +25.6R |
| trend(_cts) | 421 | 135 (32%) | -3.6R | -0.008R | +31.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 122 | 44 (36%) | +18.3R | +0.150R | +25.3R |
| AVAXUSDT | 133 | 33 (25%) | -34.9R | -0.263R | -25.7R |
| BNBUSDT | 113 | 29 (26%) | -22.6R | -0.200R | -9.9R |
| BTCUSDT | 125 | 36 (29%) | -16.6R | -0.133R | +1.5R |
| DOGEUSDT | 114 | 43 (38%) | +18.6R | +0.163R | +27.6R |
| DOTUSDT | 99 | 39 (39%) | +12.2R | +0.124R | +18.2R |
| ETHUSDT | 135 | 41 (30%) | -20.2R | -0.150R | -7.1R |
| LINKUSDT | 119 | 40 (34%) | -14.6R | -0.122R | -6.1R |
| SOLUSDT | 116 | 40 (34%) | -6.6R | -0.057R | +3.3R |
| XRPUSDT | 118 | 43 (36%) | +20.7R | +0.175R | +30.4R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 577 | 193 (33%) | -3.8R | -0.007R | +47.4R |
| short | 617 | 195 (32%) | -41.8R | -0.068R | +10.1R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 729 | 264 (36%) | +63.4R | +0.087R | +126.3R |
| 60 | 396 | 110 (28%) | -78.5R | -0.198R | -46.0R |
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
| 2026-12 | 144 | 46 (32%) | -10.0R | -0.069R | -2.2R |

## Active trades (17)

- `6d03fc09` ADAUSDT short (core), entry 0.126177, stop 0.127838, target 0.121195, in the trade
- `8164c24b` DOGEUSDT short (core), entry 0.0486509, stop 0.0493162, target 0.0466548, in the trade
- `05f6d507` AVAXUSDT short (core), entry 5.68305, stop 5.76737, target 5.43009, limit order not filled yet
- `0885ecb3` AVAXUSDT short (trend(_cts)), entry 5.68305, stop 5.76737, target 5.43009, limit order not filled yet
- `4b29d5a6` BTCUSDT short (core), entry 48633.2, stop 49314.9, target 46588.2, limit order not filled yet
- `be3971f9` BNBUSDT short (core), entry 461.245, stop 466.312, target 446.041, limit order not filled yet
- `6a8a1994` SOLUSDT short (core), entry 59.2645, stop 60.1912, target 56.4841, in the trade
- `390fc91c` XRPUSDT short (core), entry 0.781938, stop 0.793563, target 0.747062, in the trade
- `ee02d363` DOTUSDT short (trend(_cts)), entry 0.5315, stop 0.5405, target 0.5045, limit order not filled yet
- `2be0622f` DOGEUSDT short (trend(_cts)), entry 0.0476639, stop 0.0484075, target 0.0454332, in the trade
- `a8043bb6` XRPUSDT short (trend(_cts)), entry 0.781805, stop 0.792038, target 0.751109, limit order not filled yet
- `5d50d0e1` LINKUSDT short (core), entry 7.48132, stop 7.59125, target 7.15154, in the trade
- `9fc156d3` DOTUSDT short (core), entry 0.518607, stop 0.52825, target 0.489679, in the trade
- `1491f1a0` SOLUSDT short (trend(_cts)), entry 58.6891, stop 59.5237, target 56.1852, in the trade
- `00c653e3` BNBUSDT short (trend(_cts)), entry 457.339, stop 462.375, target 442.232, limit order not filled yet
- `bf96162a` ADAUSDT short (trend(_cts)), entry 0.123302, stop 0.125112, target 0.11787, limit order not filled yet
- `8c9a9199` LINKUSDT short (trend(_cts)), entry 7.47564, stop 7.5755, target 7.17607, limit order not filled yet

## Last 20 closed

- `c13c0f98` XRPUSDT short (core), entry 0.803489, +2.90R after fees, closed 2026-12-28T02:02
- `538ec845` ETHUSDT long (trend(_cts)), entry 1591.4, -1.08R after fees, closed 2026-12-28T00:02
- `f3da81c4` ETHUSDT long (core), entry 1591.4, -1.08R after fees, closed 2026-12-28T00:02
- `b247100a` ADAUSDT short (core), entry 0.127573, +0.52R after fees, closed 2026-12-27T16:02
- `d382813b` SOLUSDT short (trend(_cts)), entry 60.2168, -0.95R after fees, closed 2026-12-27T16:02
- `48064957` DOTUSDT short (core), entry 0.541393, +0.47R after fees, closed 2026-12-27T14:03
- `8a877124` ETHUSDT long (trend(_cts)), entry 1578.83, -1.12R after fees, closed 2026-12-27T14:03
- `628092c3` ETHUSDT long (core), entry 1578.83, -1.12R after fees, closed 2026-12-27T14:03
- `a49910d5` DOGEUSDT short (trend(_cts)), entry 0.0492052, +1.33R after fees, closed 2026-12-27T14:03
- `de665304` ADAUSDT short (trend(_cts)), entry 0.127096, -0.01R after fees, closed 2026-12-27T13:02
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

## Scans

Last scan: 2026-12-28T13:03:31.372725+00:00. The bot scanned in 24 of the last 24 hours and 72 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
