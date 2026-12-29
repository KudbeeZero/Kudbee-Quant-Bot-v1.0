# Kudbee paper bot: current picture

Written by the bot at 2026-12-29T11:03:12+00:00. All times UTC.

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
| Last 24 hours | 19 | 3 (16%) | -10.4R | -0.550R | -9.2R |
| Last 7 days | 66 | 25 (38%) | -3.7R | -0.057R | +0.9R |
| Last 30 days | 184 | 51 (28%) | -35.3R | -0.192R | -24.4R |
| Current rules (since 2026-07-01) | 1213 | 391 (32%) | -56.1R | -0.046R | +48.3R |
| All time | 1886 | 557 (30%) | -286.7R | -0.152R | -91.3R |
| Side test: let winners run | 20 | 3 (15%) | -8.9R | -0.444R | -7.4R |
| Side test: no zone ahead | 13 | 0 (0%) | -13.1R | -1.007R | -12.1R |

## Current rules by book

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| core | 784 | 256 (33%) | -45.0R | -0.057R | +23.4R |
| trend(_cts) | 429 | 135 (32%) | -11.1R | -0.026R | +24.9R |

## Current rules by coin

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| ADAUSDT | 125 | 45 (36%) | +18.3R | +0.146R | +25.5R |
| AVAXUSDT | 135 | 33 (24%) | -37.1R | -0.275R | -27.7R |
| BNBUSDT | 114 | 29 (25%) | -23.7R | -0.208R | -10.9R |
| BTCUSDT | 126 | 36 (29%) | -17.4R | -0.138R | +0.8R |
| DOGEUSDT | 117 | 44 (38%) | +20.0R | +0.171R | +29.1R |
| DOTUSDT | 100 | 39 (39%) | +11.2R | +0.112R | +17.2R |
| ETHUSDT | 136 | 41 (30%) | -21.3R | -0.157R | -8.1R |
| LINKUSDT | 122 | 40 (33%) | -17.7R | -0.145R | -9.1R |
| SOLUSDT | 118 | 40 (34%) | -8.8R | -0.074R | +1.3R |
| XRPUSDT | 120 | 44 (37%) | +20.4R | +0.170R | +30.2R |

## Current rules by side

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| long | 578 | 193 (33%) | -4.9R | -0.008R | +46.4R |
| short | 635 | 198 (31%) | -51.2R | -0.081R | +1.9R |

## Current rules by confluence pct

| Group | Closed | Wins | Total after fees | Average after fees | Total before fees |
|---|---|---|---|---|---|
| 50 | 743 | 267 (36%) | +58.2R | +0.078R | +122.1R |
| 60 | 401 | 110 (27%) | -83.8R | -0.209R | -51.0R |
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
| 2026-12 | 163 | 49 (30%) | -20.4R | -0.125R | -11.4R |

## Active trades (7)

- `9fc156d3` DOTUSDT short (core), entry 0.518607, stop 0.52825, target 0.489679, in the trade
- `c35d8979` BNBUSDT short (core), entry 461.989, stop 466.125, target 449.582, in the trade
- `90edd00a` XRPUSDT short (core), entry 0.768934, stop 0.776937, target 0.744923, limit order not filled yet
- `cb5c24bb` ADAUSDT short (core), entry 0.123495, stop 0.125262, target 0.118191, in the trade
- `adfea259` DOGEUSDT short (core), entry 0.0470123, stop 0.0476263, target 0.0451705, in the trade
- `d3e27815` AVAXUSDT short (core), entry 5.59616, stop 5.66312, target 5.39527, in the trade
- `c34b33a1` LINKUSDT short (core), entry 7.55532, stop 7.68925, target 7.15354, limit order not filled yet

## Last 20 closed

- `60c86209` ETHUSDT long (core), entry 1574.78, -1.08R after fees, closed 2026-12-29T08:03
- `2be0622f` DOGEUSDT short (trend(_cts)), entry 0.0476639, -0.08R after fees, closed 2026-12-29T05:03
- `18a13828` LINKUSDT short (core), entry 7.52846, -1.06R after fees, closed 2026-12-29T04:02
- `752f4a70` DOGEUSDT short (core), entry 0.0472975, -1.07R after fees, closed 2026-12-29T04:02
- `1529feba` DOTUSDT short (trend(_cts)), entry 0.518429, -1.05R after fees, closed 2026-12-29T04:02
- `e31f12c6` AVAXUSDT short (core), entry 5.58798, -1.07R after fees, closed 2026-12-29T04:02
- `ca932b7e` AVAXUSDT short (trend(_cts)), entry 5.59788, -1.07R after fees, closed 2026-12-29T04:02
- `bf96162a` ADAUSDT short (trend(_cts)), entry 0.123302, -1.06R after fees, closed 2026-12-29T04:02
- `390fc91c` XRPUSDT short (core), entry 0.781938, +0.78R after fees, closed 2026-12-29T04:02
- `4b29d5a6` BTCUSDT short (core), entry 48633.2, -0.81R after fees, closed 2026-12-29T04:02
- `5a37a129` ADAUSDT short (core), entry 0.122784, -1.06R after fees, closed 2026-12-29T03:02
- `0e26177d` XRPUSDT short (trend(_cts)), entry 0.763786, -1.08R after fees, closed 2026-12-29T00:03
- `8c9a9199` LINKUSDT short (trend(_cts)), entry 7.47564, -1.07R after fees, closed 2026-12-29T00:03
- `00c653e3` BNBUSDT short (trend(_cts)), entry 457.339, -1.08R after fees, closed 2026-12-29T00:03
- `5d50d0e1` LINKUSDT short (core), entry 7.48132, -1.06R after fees, closed 2026-12-29T00:03
- `6a8a1994` SOLUSDT short (core), entry 59.2645, -1.06R after fees, closed 2026-12-29T00:03
- `8164c24b` DOGEUSDT short (core), entry 0.0486509, +2.52R after fees, closed 2026-12-28T22:03
- `1491f1a0` SOLUSDT short (trend(_cts)), entry 58.6891, -1.06R after fees, closed 2026-12-28T21:02
- `6d03fc09` ADAUSDT short (core), entry 0.126177, +2.08R after fees, closed 2026-12-28T17:03
- `c13c0f98` XRPUSDT short (core), entry 0.803489, +2.90R after fees, closed 2026-12-28T02:02

## Scans

Last scan: 2026-12-29T11:03:11.739260+00:00. The bot scanned in 25 of the last 24 hours and 72 of the last 72. The goal is every hour.

## Where to look for more

- start here (all sources): `AGENTS.md`
- every trade: `data/trades.csv`
- raw journal: `data/journal.json`
- what has been tested and learned: `docs/MEMORY.md (newest sections last)`
- open decisions: `docs/CROSSROADS.md`
