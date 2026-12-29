# Kudbee paper bot: current picture

Written by the bot at 2026-12-29T02:03:10+00:00. All times UTC.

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
| Last 24 hours | 8 | 2 (25%) | -1.8R | -0.225R | -1.3R |
| Last 7 days | 61 | 24 (39%) | -1.5R | -0.025R | +2.8R |
| Last 30 days | 173 | 50 (29%) | -26.7R | -0.154R | -16.4R |
| Current rules (since 2026-07-01) | 1202 | 390 (32%) | -47.5R | -0.039R | +56.2R |
| All time | 1875 | 556 (30%) | -278.0R | -0.148R | -83.3R |
| Side test: let winners run | 14 | 1 (7%) | -10.2R | -0.727R | -9.1R |
| Side test: no zone ahead | 8 | 0 (0%) | -8.7R | -1.084R | -8.0R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 777 | 255 (33%) | -39.6R | -0.051R | +28.3R |
| trend(_cts) | 425 | 135 (32%) | -7.8R | -0.018R | +27.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 123 | 45 (37%) | +20.4R | +0.166R | +27.5R |
| AVAXUSDT | 133 | 33 (25%) | -34.9R | -0.263R | -25.7R |
| BNBUSDT | 114 | 29 (25%) | -23.7R | -0.208R | -10.9R |
| BTCUSDT | 125 | 36 (29%) | -16.6R | -0.133R | +1.5R |
| DOGEUSDT | 115 | 44 (38%) | +21.1R | +0.184R | +30.2R |
| DOTUSDT | 99 | 39 (39%) | +12.2R | +0.124R | +18.2R |
| ETHUSDT | 135 | 41 (30%) | -20.2R | -0.150R | -7.1R |
| LINKUSDT | 121 | 40 (33%) | -16.7R | -0.138R | -8.1R |
| SOLUSDT | 118 | 40 (34%) | -8.8R | -0.074R | +1.3R |
| XRPUSDT | 119 | 43 (36%) | +19.6R | +0.165R | +29.4R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 577 | 193 (33%) | -3.8R | -0.007R | +47.4R |
| short | 625 | 197 (32%) | -43.6R | -0.070R | +8.8R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 736 | 266 (36%) | +62.6R | +0.085R | +126.0R |
| 60 | 397 | 110 (28%) | -79.5R | -0.200R | -47.0R |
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
| 2026-12 | 152 | 48 (32%) | -11.8R | -0.078R | -3.4R |

## Active trades (12)

- `4b29d5a6` BTCUSDT short (core), entry 48633.2, stop 49314.9, target 46588.2, in the trade
- `390fc91c` XRPUSDT short (core), entry 0.781938, stop 0.793563, target 0.747062, in the trade
- `2be0622f` DOGEUSDT short (trend(_cts)), entry 0.0476639, stop 0.0484075, target 0.0454332, in the trade
- `9fc156d3` DOTUSDT short (core), entry 0.518607, stop 0.52825, target 0.489679, in the trade
- `bf96162a` ADAUSDT short (trend(_cts)), entry 0.123302, stop 0.125112, target 0.11787, in the trade
- `ca932b7e` AVAXUSDT short (trend(_cts)), entry 5.59788, stop 5.66913, target 5.38413, in the trade
- `e31f12c6` AVAXUSDT short (core), entry 5.58798, stop 5.65987, target 5.3723, in the trade
- `1529feba` DOTUSDT short (trend(_cts)), entry 0.518429, stop 0.527, target 0.492714, in the trade
- `5a37a129` ADAUSDT short (core), entry 0.122784, stop 0.124488, target 0.117673, in the trade
- `752f4a70` DOGEUSDT short (core), entry 0.0472975, stop 0.0478825, target 0.0455425, in the trade
- `18a13828` LINKUSDT short (core), entry 7.52846, stop 7.63325, target 7.21411, in the trade
- `c35d8979` BNBUSDT short (core), entry 461.989, stop 466.125, target 449.582, limit order not filled yet

## Last 20 closed

- `0e26177d` XRPUSDT short (trend(_cts)), entry 0.763786, -1.08R after fees, closed 2026-12-29T00:03
- `8c9a9199` LINKUSDT short (trend(_cts)), entry 7.47564, -1.07R after fees, closed 2026-12-29T00:03
- `00c653e3` BNBUSDT short (trend(_cts)), entry 457.339, -1.08R after fees, closed 2026-12-29T00:03
- `5d50d0e1` LINKUSDT short (core), entry 7.48132, -1.06R after fees, closed 2026-12-29T00:03
- `6a8a1994` SOLUSDT short (core), entry 59.2645, -1.06R after fees, closed 2026-12-29T00:03
- `8164c24b` DOGEUSDT short (core), entry 0.0486509, +2.52R after fees, closed 2026-12-28T22:03
- `1491f1a0` SOLUSDT short (trend(_cts)), entry 58.6891, -1.06R after fees, closed 2026-12-28T21:02
- `6d03fc09` ADAUSDT short (core), entry 0.126177, +2.08R after fees, closed 2026-12-28T17:03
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

## Scans

Last scan: 2026-12-29T02:03:10.382535+00:00. The bot scanned in 25 of the last 24 hours and 72 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
