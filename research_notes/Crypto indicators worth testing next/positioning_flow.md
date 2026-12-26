# Derivatives-positioning and flow indicators: what predicts 1h to 2-day returns of large-cap crypto?

Research date: 2026-12-26. Constraints: 1h signals, about 24h holds, ten large caps, about 9 bps round trip. Already rejected on 1h data (not to be re-proposed as built): funding rate as a vote, taker-buy delta / CVD filter.

Reading caveats that apply to everything below:
- arxiv.org could not be fetched from this session (network allow-list). Items marked "(search summary)" were read only as search-result summaries, not in full text. Verify numbers before quoting them as fact.
- "Verified in archive" means I listed or downloaded the files myself from the S3 bucket behind data.binance.vision: `https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/...` (same paths as `https://data.binance.vision/...`).

## Which free data since 2021 actually exists?

### Takeaway
The Binance public archive's USD-M `metrics` files (5-minute open interest and long/short ratios) are the one rich, free, long positioning dataset, covering all ten coins from at least 2021-12-01 (BTC from 2020-09-01). Liquidations, order-book depth, options and exchange flows do not have a verified free history back to 2021.

### Cited Findings
- `data/futures/um/daily/metrics/{SYMBOL}/{SYMBOL}-metrics-YYYY-MM-DD.zip`: BTCUSDT from 2020-09-01 (2306 files to 2026-12-24); ETH, SOL, BNB, XRP, DOGE, ADA, AVAX, LINK, LTC USDT each from 2021-12-01 (1850 files to 2026-12-24). Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/metrics/)
- Columns: `create_time, symbol, sum_open_interest, sum_open_interest_value, count_toptrader_long_short_ratio, sum_toptrader_long_short_ratio, count_long_short_ratio, sum_taker_long_short_vol_ratio`, one row per 5 minutes. Verified in archive. — [sample file](https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-2022-06-15.zip)
- Data-quality traps found by sampling (not a full audit): (a) several 2021 BTC files have every row duplicated (576 rows, 288 unique in the 2021-01-05 file); (b) the 2026-12-01 file is not in time order; (c) both top-trader columns are empty in all four 2022 sample days (Feb/May/Aug/Nov 15) for BTC and SOL (count column checked for both; ETH 2022-03-01 shows both empty), while 2022-01-15 and 2022-12-15 are filled for BTC, so there is a multi-month hole inside 2022; (d) the taker ratio is empty on 2022-02-15. The all-accounts ratio `count_long_short_ratio` and OI were filled in every sample. Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/metrics/)
- Premium index (perp minus index) 1h klines: `data/futures/um/monthly/premiumIndexKlines/{SYMBOL}/1h/` from 2020-01 to 2026-11 (checked BTCUSDT). Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/monthly/premiumIndexKlines/BTCUSDT/1h/)
- Funding: `data/futures/um/monthly/fundingRate/{SYMBOL}/` from 2020-01 (checked BTCUSDT). Perp 1h klines: `data/futures/um/monthly/klines/{SYMBOL}/1h/` from 2020-01. Spot 1h klines: `data/spot/monthly/klines/{SYMBOL}/1h/` from 2017-08. Verified in archive (BTC only). — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/monthly/)
- Order-book depth: `data/futures/um/daily/bookDepth/{SYMBOL}/` starts 2023-01-01. Rows are cumulative depth and notional at plus/minus 1% to 5% from mid (recent files add plus/minus 0.2%), roughly every 30 seconds in the sample. Verified in archive (BTC). — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/bookDepth/BTCUSDT/)
- Best bid/ask `bookTicker` for BTCUSDT covers only 2023-05-16 to 2024-03-30. Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/bookTicker/BTCUSDT/)
- Liquidations: the USD-M `liquidationSnapshot/BTCUSDT/` listing is empty; the coin-margined `data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/` exists only 2023-06-25 to 2024-10-14. Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/)
- Options: `data/option/daily/EOHSummary/BTCUSDT/` exists only 2023-05-18 to 2023-10-23. Verified in archive. — [Binance archive](https://data.binance.vision/?prefix=data/option/daily/EOHSummary/BTCUSDT/)
- The archive's GitHub README documents only klines, trades and aggTrades; `metrics`, `bookDepth` etc. are not documented there, so column definitions are not officially specified in that source. — [binance-public-data](https://github.com/binance/binance-public-data)
- Vendor liquidation history found: liquidations.dev says since November 2023; CryptoHFTData says Binance liquidations since June 2025. Neither reaches 2021 (search summary, vendor claims). — [liquidations.dev](https://liquidations.dev/en), [CryptoHFTData](https://www.cryptohftdata.com/datasets/binance-liquidation-data)

### Inferences
- A test window of 2021-12 to 2026-12 (about 5 years) is available for all ten coins for OI and the all-accounts long/short ratio. A "since January 2021" window exists only for BTC.
- Loader requirements: deduplicate, sort by `create_time`, treat empty strings as missing (never zero), and lag by at least one bar because publication latency of a row is not documented in anything I read.

### Gaps
- Deribit (DVOL index, option chains), Coin Metrics community API (exchange flows), DefiLlama stablecoin endpoints and Binance's live REST `openInterestHist` were all blocked by this session's network settings, so I could not verify their free history depth. Do not treat any of them as confirmed.
- I did not check funding, premium index or bookDepth coverage for the nine non-BTC coins.
- Whether Coinalyze or CoinGlass offer free liquidation history back to 2021 was not established.

## Open-interest change and long/short account ratios

### Takeaway
The best large-sample evidence found is a public GitHub study (not peer-reviewed): OI change has little power once short-term reversal is controlled for, while the top-trader long/short ratio has a small but low-turnover 24h signal (IC about +0.013). Nothing peer-reviewed was found for either.

### Cited Findings
- Study: Binance USDT perps 2020 to mid-2026, 409 contracts with positioning data, survivorship-free design; reference taker fee 4 bps one way; slippage, spread, impact and liquidation not modelled. — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- OI change: univariate 24h IC -0.022 (t = -7.0); controlling for trailing reversal cuts the slope from -0.024 (t = -8.3) to -0.005 (t = -1.9); author concludes it is largely short-horizon reversal. — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- OI build vs unwind among high-funding contracts: +34.1 vs +5.9 bps/day pooled, but +7.0 bps/day (t = 0.35) after within-day differencing, sign unstable by year. — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- Composite of OI change + reversal + funding z-score: IC -0.026 (t = -7.9) but loses 3.4 bps/day at taker fees with about 76% churn. — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- Top-trader long/short ratio: IC +0.013 (t = 4.7), +0.013 (t = 4.4) after controlling for OI change and trailing return; continuation sign. Decile long-short nets +4.2 bps/day (Sharpe 0.82), with 19% turnover per leg per day. — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- A practitioner measurement shows account-count and position-size ratios can diverge sharply (example: 77% of accounts long while position money was close to even) (search summary). — [DEV Community](https://dev.to/ninefoldnotes/a-77-long-account-ratio-can-be-48-long-money-binances-three-longshort-feeds-measured-on-30-4d83)

### Inferences
- The +4.2 bps/day figure is a cross-sectional decile spread over hundreds of contracts. It will not transfer directly to single-coin directional trades on ten large caps; with ten names the cross-section is thin and breadth is low.
- Rough sizing: IC 0.013 times a daily volatility of 300 to 500 bps is about 4 to 7 bps of expected return per one-standard-deviation signal, below the 9 bps round trip if each signal is a fresh trade. It is more plausible as a slow tilt, veto or position-size input than as an entry trigger.
- Constructions materially different from anything rejected: (1) `sum_toptrader_long_short_ratio` minus `count_long_short_ratio` (large vs crowd divergence), z-scored per coin; (2) 24h change in the ratio rather than its level; (3) OI change interacted with the sign of the 24h return, used only if it adds over a plain reversal baseline.

### Gaps
- The study's README summary did not tell me which ratio column (account count or position sum) it calls "top trader"; check its code before replicating.
- No peer-reviewed or SSRN paper testing OI change or Binance long/short ratios as intraday-to-2-day return predictors was found.
- No large-cap-only result for either signal.

## Taker buy/sell ratio and order flow

### Takeaway
Academic support for order flow is mainly daily and cross-sectional; the one intraday result with a 4 to 12h horizon is a 2026 preprint using order imbalance in the first 10 seconds of each quarter hour, which is materially different from the rejected hourly taker delta.

### Cited Findings
- Anastasopoulos and Gradojevic (published version on ScienceDirect): order flow tends to dominate fundamentals for out-of-sample prediction, especially with non-linear ML; the out-of-sample ML forecasting is daily only (search summary). — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1386418126000029)
- An SSRN listing reports ML order-flow long-short portfolios with up to 0.86% daily alpha and annual Sharpe 3.97; authorship was inconsistent in the search result and costs/universe were not verified (search summary). — [SSRN 7055779](https://papers.ssrn.com/sol3/Delivery.cfm/7055779.pdf?abstractid=7055779&mirid=1&type=2)
- "The Quarter-Hour Effect" (preprint, six liquid crypto futures): imbalance in the first 10 seconds of quarter-hour openings predicts returns over 4 to 12 hours; baseline imbalance shows little association; the paper claims breakeven costs well above typical crypto costs (search summary, figures not seen). — [arXiv 2607.09426](https://arxiv.org/html/2607.09426v2)
- A review of Bitcoin prediction evidence reports that at hourly frequency no model significantly beat a random walk (search summary). — [arXiv 2606.00071](https://arxiv.org/pdf/2606.00071)

### Inferences
- The quarter-hour construction is the only candidate here that justifies revisiting order flow. It needs `aggTrades` (archive, free, large files) to compute 10-second imbalance at :00/:15/:30/:45, aggregated to hourly.
- `sum_taker_long_short_vol_ratio` in the metrics file is the same information as the rejected taker delta and should not be re-tested as a filter.

### Gaps
- Coefficients, t-statistics, sample period and breakeven bps of the quarter-hour paper were not verified (arXiv blocked here).

## Funding rate and perpetual-spot basis

### Takeaway
Funding and basis mostly pay as carry; directional prediction is small and concentrated in the first hour or in extremes. As an ordinary vote it is already rejected, and the evidence does not contradict that rejection.

### Cited Findings
- Pooled raw funding IC: 1.89% at 1h (t = 6.26), 1.04% at 8h, 0.23% at 24h (t = 0.79); z-scored funding predicts nothing at any horizon. 2020-2023 shows no effect except a negative one at 24h; 2024-2026 is much stronger. 1h decile spread 3.66 bps vs 8 bps round trip (8.6 bps in 2024-26). — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- BIS "Crypto carry" (Schmeling, Schrimpf, Todorov; working paper, listed as forthcoming in Management Science): high carry predicts liquidations, and specifically sell liquidations; this is a crash-risk result, not an intraday return signal (search summary). — [BIS WP 1087](https://www.bis.org/publications/working-paper-1087-crypto-carry.pdf)
- A working paper by Chi et al. finds cross-sectional basis and basis-momentum long-short returns that survive costs, mainly from the long side, with profitability vanishing as holding length goes from one day to one month (search summary). — [AUT working paper](https://acfr.aut.ac.nz/__data/assets/pdf_file/0010/686755/6b-Yeguang-Chi.pdf)
- He, Manela, Ross, von Wachter, "Fundamentals of Perpetual Futures": large perp no-arbitrage deviations; the profitable strategy is convergence arbitrage, not directional (search summary). — [arXiv 2212.06888](https://arxiv.org/pdf/2212.06888)
- A listing of an intraday Binance study 2019-2026 reports mean 24h BTC return of +0.506% after extreme negative funding and nothing comparable after extreme positive funding; venue, author and review status unverified, and the page was not opened (search summary). — [ScholarBro listing](https://mail.scholarbro.com/p/241808-extreme-perpetual-futures-funding-and-subsequent-bitcoin-returns-intr)

### Inferences
- Two materially different constructions are defensible: (1) premium index (1h, continuous) level or change, used cross-sectionally across the ten coins; (2) a rare-event long trigger on extreme negative funding/premium, not a standing vote. (2) will have few, clustered events, so statistical power is low.
- The high-carry crash result suggests basis as a risk/size throttle for longs, not an entry signal. This is my extrapolation from monthly-horizon evidence.

### Gaps
- No credible study of hourly premium-index signals at a 24h horizon on large caps was found.

## Liquidations

### Takeaway
No peer-reviewed evidence that liquidation volume predicts return direction was found, and there is no free history back to 2021.

### Cited Findings
- A July 2026 single-author preprint of seven BTCUSDT cascades (May 2022 to October 2025) found no single precursor (price, leverage, order flow) flagged all seven (search summary; secondary news write-up). — [CryptoRank summary](https://cryptorank.io/news/feed/fada7-new-bitcoin-study-shows-the-strongest-recurring-liquidation-warning-signs-cannot-warn-of-an-individual-crash)
- Archive coverage: see the data section (coin-margined only, 2023-06 to 2024-10). — [Binance archive](https://data.binance.vision/?prefix=data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/)

### Inferences
- A free proxy for forced deleveraging is a sharp OI drop together with a large price move in the same hour, computable from `metrics` plus klines. It is a proxy, untested in any source I found.

### Gaps
- No effect size, horizon or cost evidence for post-liquidation reversal or continuation.

## Order-book imbalance

### Takeaway
Order-book imbalance is a seconds-to-minutes effect in the evidence found; it does not suit 24h holds.

### Cited Findings
- On Coinbase data, mid-price predictability persists often up to about a minute (search summary). — [arXiv 2010.01241](https://arxiv.org/pdf/2010.01241)
- A 2025 thesis on BTC/USDT perpetuals reports statistically real short-horizon predictability from book and trade-flow imbalance (search summary; thesis). — [Charles University](https://dspace.cuni.cz/bitstream/handle/20.500.11956/213492/130479083.pdf?sequence=1&isAllowed=y)
- Free depth history starts 2023-01-01 at percentage bands, not level-by-level. — [Binance archive](https://data.binance.vision/?prefix=data/futures/um/daily/bookDepth/BTCUSDT/)

### Inferences
- Low priority: wrong horizon, short history, coarse bands. At most an execution-timing aid.

### Gaps
- No study testing 1% to 5% depth-band imbalance at hourly-to-daily horizons was found.

## Exchange flows and stablecoin flows

### Takeaway
One working paper finds USDT net inflows to exchanges predict BTC/ETH returns at 1 to 6h, while BTC's own net inflows mostly do not; I found no verified free hourly flow history, so it is not testable now.

### Cited Findings
- Chi, Chu, Hao (arXiv 2411.06327): USDT exchange net inflows positively predict BTC and ETH returns at several intraday intervals (strongest at 1h per one summary); BTC net inflows generally lack power except at 4h; ETH net inflows negatively predict ETH returns (search summary). — [arXiv 2411.06327](https://arxiv.org/abs/2411.06327), [RePEc](https://ideas.repec.org/p/arx/papers/2411.06327.html)
- Ante, Fiedler, Strehle (Finance Research Letters, 2021): 565 stablecoin issuance events, April 2019 to March 2020; positive abnormal returns in the 24h around issuance after a prior-week downturn; issuance size not significant (search summary). — [Blockchain Research Lab](https://www.blockchainresearchlab.org/research/stablecoins/)
- Causality is disputed: Griffin and Shams find Tether flows predict positive BTC returns after downturns; Kristoufek (2021) finds issuance mostly reacts to price (both as summarised in a later article; search summary). — [Quantitative Finance article](https://www.tandfonline.com/doi/full/10.1080/14697688.2026.2671176)
- Spot bitcoin ETF flows: a 2026 study finds results are very sensitive to timestamp alignment, lagged returns predict flows, and lagged flows predict returns only marginally (search summary). — [Finance Research Letters / ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1544612326016685)

### Inferences
- Vendor-labelled exchange addresses get revised over time, so backtests on flow data risk look-ahead bias. Treat any result with that caution.
- Stablecoin supply (daily, not exchange inflow) is a different and weaker variable than the one in the Chi et al. result.

### Gaps
- Effect sizes, sample period and cost treatment of the Chi et al. paper were not verified.
- Free hourly exchange-flow data since 2021: none confirmed.

## Options skew

### Takeaway
Evidence conflicts, covers BTC (not the other nine coins), and no free skew history was verified.

### Cited Findings
- An SMU dissertation using daily Deribit data, April 2021 to December 2025, reports the BTC risk-reversal spread predicts daily returns at the 1% level (search summary; student thesis). — [SMU](https://ink.library.smu.edu.sg/cgi/viewcontent.cgi?article=1885&context=etd_coll)
- A study of hourly Deribit chains, 2020 to 2026, finds no signal robustly predicts return direction and that 25-delta skew adds little (search summary). — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1544612326013814)

### Inferences
- Deprioritise: at most a BTC market-state feature.

### Gaps
- Free historical Deribit skew surfaces since 2021: not verified.

## Ranked shortlist: what is worth testing next?

### Takeaway
Test three things, in this order, and expect small effects: (1) long/short positioning ratios (large-vs-crowd divergence), (2) premium-index / extreme-negative-funding constructions, (3) quarter-hour-opening order imbalance. Skip order book, options skew, liquidations and exchange flows for now.

### Cited Findings
- Positioning is the only signal above with a reported low-turnover, net-of-fee, 24h-scale result (+4.2 bps/day, Sharpe 0.82, cross-sectional, non-peer-reviewed). — [funding-rate-alpha](https://github.com/OctopusTakopi/funding-rate-alpha)
- Quarter-hour imbalance has the best horizon match (4 to 12h) among order-flow results. — [arXiv 2607.09426](https://arxiv.org/html/2607.09426v2)

### Inferences
- Priority 1: long/short ratios. Cheap (small daily zips), ten coins from 2021-12. Mind the 2022 hole in top-trader columns; the all-accounts ratio is complete in samples.
- Priority 2: premium index, cross-sectional or as an extreme-negative event. Cheap, full history.
- Priority 3: quarter-hour imbalance from aggTrades. Higher engineering cost, preprint-only evidence.
- Control only: OI change should be tested against a plain 24h reversal baseline; on its own it is likely a disguised reversal signal.
- Testing discipline: pre-register a handful of variants, judge incremental value over existing signals and short-term reversal, net of 9 bps, with the repo's significance-gated harness and a held-out 2025-2026 period. With t-statistics near 4 on 400+ contracts, ten coins may well lack the power to detect an IC of 0.013; a null would not disprove the effect.

### Gaps
- None of these has peer-reviewed evidence at exactly 1h signal / 24h hold on large caps net of costs.
