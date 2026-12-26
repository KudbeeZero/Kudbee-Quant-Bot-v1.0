# Measure the bot better before adding indicators

More price-based indicators are unlikely to make this bot trade better, and nothing in the research or in the project's own tests supports using "as many as possible". The best gains on offer are practical ones: make sure every hourly signal gets traded, check that the backtest's assumed fills are realistic, and limit how much money rides on ten coins moving together. The one promising new kind of information is **how traders are positioned** (who is long and who is short on Binance), and its published effect is small and not peer-reviewed. This matters because the edge is thin: **+0.095R per trade after fees** in a 2019 to 2024 backtest, but only about +0.015R in 2023-24 ([MEMORY §99](../docs/MEMORY.md)) and +0.042R on ten coins the bot had never seen ([§107](../docs/MEMORY.md)). (R is the amount risked on one trade, so +0.095R means earning 9.5 cents on average per dollar risked.) Live paper trades under the current rules averaged -0.019R at the last full count, too noisy to tell apart from either zero or the backtest.

## More indicators have mostly made this bot worse

The project has run this experiment many times. Extra votes for order blocks, the wider economy, market structure, funding rate and RSI divergence **all weakened results**, and combining 1-hour with 4-hour signals did too ([MEMORY §2](../docs/MEMORY.md)). A later order-flow filter (whether buyers or sellers were more aggressive) looked good on the data used to build it and failed on fresh data ([§39](../docs/MEMORY.md)). Eight less conventional ideas, including strength relative to other coins and market breadth, produced **no adoptions** ([§106](../docs/MEMORY.md)). Changing how the existing "vector candle" vote is read made no measurable difference ([§104](../docs/MEMORY.md)).

Outside evidence points the same way. A walk-forward study of about 70,000 hourly Bitcoin bars found technical indicators helped only in selected cases, and that deciding when a forecast was worth its trading cost mattered more ([Bysik and Ślepaczuk, working paper](https://arxiv.org/html/2606.00060v1)). A large test of classic trading rules found them profitable on past data, but the Bitcoin edge disappeared on later data, though it held for three other coins ([Hudson and Urquhart](https://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf)). A second study of Bitcoin rules disagrees and reports gains on later data ([Finance study](https://www.sciencedirect.com/science/article/abs/pii/S1059056024003010)). Neither settles the question for hourly trades held up to a day.

The reason is simple. RSI, MACD, Bollinger Bands and moving averages are all arithmetic on the same price history, so a new one mostly repeats what the ten votes already say. Each extra idea tried is also another lottery ticket: test enough of them and one will look good by luck. Researchers who study this recommend a higher bar as the number of attempts grows ([Harvey, Liu and Zhu](https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF)). "As many indicators that work" is the right goal only if "work" means passing a test on data that played no part in choosing the indicator.

## The plan, in order

The first three items do not add indicators. They come first because every later result depends on them.

| Rank | What to do | Is it new? | How to test it | Keep it if |
|---|---|---|---|---|
| 1 | Confirm the new hourly scheduler really scans every hour | Fix shipped 25 December, result not yet checked | Count scanned hours against signals for two weeks | Nearly every hour is scanned |
| 2 | Make backtest fills and costs stricter | Partly new | Require price to pass 1, 3 and 5 hundredths of a percent beyond each limit order; add funding charges | The edge stays above zero |
| 3 | Limit total same-direction risk | Code exists, no multi-year result recorded | Replay several years with a cap of 3, a cap of 5 and a shrinking size per added trade | Better than simply trading smaller |
| 4 | Test trader positioning as a veto or size adjustment | New | Compare the same trades with and without it | Gain after fees holds in both halves and on held-back 2025-26 |
| 5 | Test the perpetual-versus-spot price gap, and extreme negative funding | New form; plain funding vote already failed | Same as rank 4 | Same as rank 4 |
| 6 | Re-run old near-misses on the current signal | Already tried, unproven | Fixed rules, then a separate paper book | Passes the significance test |

**Missed scans are the largest gap anyone has measured here.** From September, the bot logged 365 trades where 699 were available, worth about +83R against +211R in the backtest ([MEMORY §99](../docs/MEMORY.md)). That comparison assumes every touched order would have filled. A new hourly clock was added to fix this ([§100](../docs/MEMORY.md)); its effect still needs checking.

That assumption is rank 2. The backtest counts a limit order as filled when price merely touches it. Real orders that rest in the market tend to fill just as price is about to move against them, as a live experiment on Binance Bitcoin futures found ([Albers and others](https://arxiv.org/abs/2502.18625)). That study covers much shorter time spans, so it gives the direction of the risk and not its size. Costs are large next to this edge: the assumed 0.09% round trip equals 0.09R when the stop is 1% away and 0.06R when it is 1.5% away.

Rank 3 is about survival. Large coins tend to fall together, so ten open longs behave much more like one big bet than ten small ones (in a test of about 40 coins they moved closely enough to count as little more than one, [MEMORY §60](../docs/MEMORY.md); the ten live coins have not been measured). Taking every signal, the backtest suffered a **214R worst fall and 46 losses in a row** ([MEMORY §107](../docs/MEMORY.md)). By rough compounding, that is about a 19% account drop when risking 0.1% per trade and 41% at 0.25%. A cap will not improve the average trade. The built-in correlation guard is off by default and compares only 20 raw prices ([code](../kudbee_quant/risk/correlation_guard.py)), so test a plain risk cap instead of switching it on as it stands.

**Tested on 26 December 2026** (ten live coins, 2019 to 2026, `scripts/fill_through_study.py`). Requiring price to pass the limit before counting a fill lowers the average trade a lot:

| Price must pass the limit by | Average per trade after fees, all years | From 2024 |
|---|---|---|
| Nothing (current assumption) | +0.085R | +0.065R |
| 0.01% | +0.080R | +0.057R |
| 0.03% | +0.071R | +0.045R |
| 0.05% | +0.062R | +0.034R |
| 0.10% | +0.033R | +0.001R |

## Positioning data is the one new thing worth testing

Binance publishes free files showing open interest (the number of outstanding futures contracts) and the ratio of long to short accounts every five minutes. For the bot's altcoins, including DOT, they start in December 2021 ([Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/metrics/)). One public study of 409 contracts found that the long/short ratio among top traders had a **small 24-hour predictive signal that changed slowly**, adding about 0.042% a day in a portfolio that bought the highest-ranked tenth and sold the lowest ([funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)). It is one unreviewed study across hundreds of coins, and the result may not carry over to ten large ones.

That is why it belongs as a veto or size adjustment on trades the bot already takes, and not as an eleventh vote or a trade trigger. A sensible version compares large traders with the crowd. The files have gaps in the top-trader columns during 2022 and some duplicated rows, so missing values must stay missing rather than become zero. The same study found that changes in open interest mostly restate the ordinary tendency of recent moves to partly reverse, so open interest alone is a poor bet.

The price gap between perpetual futures and the ordinary spot market is the second candidate. In that study funding by itself also says little about price direction a day ahead, which agrees with the project's rejection of a funding vote. A rare trigger on extreme readings is a different idea, but it produces few events and will be hard to prove.

Older leads come last. Entering only where several price levels stack together stayed positive across many settings but was **not statistically significant** (about an 18% chance of a result that good from luck), and a Bollinger "squeeze" filter looked mildly helpful ([MEMORY §62-63](../docs/MEMORY.md)). Both were measured while the bot was using a reversed VWAP vote that was later withdrawn ([§74-76](../docs/MEMORY.md)), so their numbers cannot be trusted until re-run. A machine-learning model that screens trades showed a lift near the noise level ([§19 and §39](../docs/MEMORY.md)), and a data-leak flaw in the testing code was fixed afterwards ([§87](../docs/MEMORY.md)).

## What to leave alone

Several popular upgrades have already been tested and should not return as new ideas. Trailing stops failed ([§72](../docs/MEMORY.md)), tighter targets and stops lost badly ([§81](../docs/MEMORY.md)), a 4R target did not pass ([§107](../docs/MEMORY.md)), widening to about 40 coins was rejected ([§60](../docs/MEMORY.md)), and per-trade volatility sizing did not improve return for the risk taken ([§23](../docs/MEMORY.md)). Entering at market price instead of waiting for a small pullback also lost ([§42](../docs/MEMORY.md)). A slow trend filter is already switched on, so adding another multi-week trend or momentum rule is a variation on existing work, not a fresh source of information. Letting winners run without the 3R cap is an **unproven lead already being paper tested** ([§99-100](../docs/MEMORY.md)); leave the live 3R and 24-hour rules alone while that record builds.

Order-book data and options data are poor fits for now because of short histories or a time scale of seconds rather than a day. Free liquidation and exchange-flow histories long enough to test were not found. A preprint on order flow in the first seconds of each quarter hour claims a 4 to 12 hour effect ([arXiv](https://arxiv.org/html/2607.09426v2)), but its figures were not checked and it needs heavy data work.

## Conclusion

The useful question is no longer which indicator to add but what information the bot does not already have, and whether the measuring process can detect its value. Run ranks 1 to 3 first, then test positioning. Write down each rule and its pass mark before looking at results, count every variation tried, and compare the same trades with and without the change. Treat trades from the same day as linked, because the coins move together. A change that survives goes into a separate paper book before it touches the main one.

Expect small results. A failed positioning test on ten coins would not prove the effect is absent, only that it is too small to see or use here. One limit on this report: the outside research was read mostly as search summaries and abstracts, not full papers, so check any outside number against its source before building on it. Dollar risk, coin selection and any move to real money remain the owner's decisions.
