# Price/volume signals in crypto, hourly to daily horizons

Compiled 2026-12-26. Context for relevance: 10 large-cap coins, 1-hour bars, ~24h holds, round-trip cost ~0.09% (9 bp).

**Evidence-quality warning (applies to every finding below).** No full paper was read. Page fetches failed (centaur.reading.ac.uk, acfr.aut.ac.nz, backoffice.biblio.ugent.be did not resolve; the session's network settings would need to allow them), so all findings come from search-result summaries of the linked pages. Verify any number against the paper before using it as a parameter or threshold. Tags used: [PR] = peer-reviewed journal, [WP] = working paper/preprint, [2nd] = secondary or informal source.

## Which technical rules (moving average, breakout/channel) survive data-snooping correction and costs?

### Takeaway
Daily-frequency trend rules (MA, filter, channel/range breakout) have the best published support, but the key data-snooping study found the Bitcoin edge vanished out-of-sample, and the strongest samples mostly end around 2018. I found nothing that validates MA or breakout rules on 1-hour bars with ~24h holds net of costs after data-snooping correction.

### Cited Findings
- [PR] Hudson and Urquhart (Annals of Operations Research) tested almost 15,000 rules in five classes on two Bitcoin markets and three other coins (Litecoin, Ripple, Ethereum), with multiple-hypothesis-testing procedures; each class showed significant predictability and profitability in sample — [Hudson & Urquhart](https://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf)
- [PR] Same study: average break-even costs for Bitcoin were about 50-66 bp for MA, filter and channel-breakout rules; no predictability for Bitcoin out-of-sample, though it remained for the other coins — [Hudson & Urquhart](https://centaur.reading.ac.uk/85715/8/Hudson-Urquhart2019_Article_TechnicalTradingAndCryptocurre.pdf)
- [2nd] Sample reported as July 2010-December 2017 (14,919 rules), with out-of-sample January-June 2018 (a falling market); these dates come from secondary sources and are unconfirmed — [search result listing the paper](https://www.semanticscholar.org/paper/Technical-trading-and-cryptocurrencies-Hudson-Urquhart/f5b07a2ef27fc544fff9ae800f508e7cf0a36941)
- [PR] A later study searched 75,360 rules on Bitcoin, combined the best into portfolios and reported out-of-sample outperformance of buy-and-hold after costs — [Are simple technical trading rules profitable in bitcoin markets?](https://www.sciencedirect.com/science/article/abs/pii/S1059056024003010). This conflicts with Hudson and Urquhart's Bitcoin out-of-sample result.
- [PR] Gerritsen et al. (Finance Research Letters 34, 2020): of seven trend-following indicators on daily Bitcoin, the trading-range breakout in particular had forecasting power and beat buy-and-hold — [Gerritsen et al.](http://dirkgerritsen.nl/uploads/gerritsen_et_al_2020_bitcoin_trading_rules.pdf)
- [PR] Grobys et al.: simple MA rules on the 11 most-traded coins, 2016-2018; excluding Bitcoin, 8.76% per year excess return after controlling for market return — [Technical trading rules in the cryptocurrency market](https://www.researchgate.net/publication/337814783_Technical_trading_rules_in_the_cryptocurrency_market)
- [2nd] Corbet et al.'s high-frequency Bitcoin MA and range-break results are described as beating buy-and-hold before transaction costs — [citing review](https://www.sciencedirect.com/science/article/abs/pii/S1042443122000816)
- [WP] Zarattini, Pagani, Barbon (Swiss Finance Institute RP 25-80): ensemble of Donchian-channel trend models with several lookbacks, volatility-based sizing, rotational long-only portfolio of the top 20 liquid coins, daily signals; net-of-fee Sharpe above 1.5 and 10.8% annualized alpha vs Bitcoin — [RePEc listing](https://ideas.repec.org/p/chf/rpseri/rp2580.html)
- [2nd] Same paper, third-party summary: Jan 2015-mid-March 2025, 25% volatility target, monthly rebalance of the universe, 18% net CAGR, net Sharpe 1.57, max drawdown 11%; turnover control was needed to make it viable after fees — [CXO Advisory](https://www.cxoadvisory.com/technical-trading/crypto-asset-trend-following-strategies/), [Concretum](https://concretumgroup.com/catching-crypto-trends-a-tactical-approach-for-bitcoin-and-altcoins/)

### Inferences
- The best-supported form is slow (daily-signal, multi-day lookback, long-only or long-biased) breakout/trend, not intraday crossovers. It would fit the bot as a regime/direction filter on top of hourly entries; that use is untested in these sources.
- Break-even costs of 50-66 bp apply to daily rules that trade infrequently. They do not imply a 1h rule with daily turnover clears 9 bp.
- An ensemble of several lookbacks is a sensible way to avoid picking the single best in-sample length.

### Gaps
- Exact out-of-sample statistics of the 75,360-rule study and which data-snooping test it used.
- No post-2020 peer-reviewed, data-snooping-corrected test of hourly MA/breakout rules on large caps was found.

## Does time-series momentum, cross-sectional momentum, or reversal work?

### Takeaway
Time-series momentum is the better-supported effect (mainly at roughly one-week to four-week lookbacks); cross-sectional momentum is weak to non-existent under realistic assumptions and fading among large coins. Short-horizon reversal is statistically real but too small to pay costs in liquid pairs.

### Cited Findings
- [PR] Liu and Tsyvinski (Review of Financial Studies, 2021) report strong time-series momentum in crypto — [NBER WP version](https://www.nber.org/system/files/working_papers/w24877/w24877.pdf). Summaries of different versions give differing one-week top-quintile figures (about 11.2% weekly mean, Sharpe 0.45 vs 0.48), so check the published table.
- [PR] Liu, Tsyvinski, Wu (Journal of Finance, 2022): market, size and momentum factors explain the cross-section; 1- to 4-week momentum long-short returns are significant — [NBER w25882](https://www.nber.org/system/files/working_papers/w25882/w25882.pdf)
- [PR/WP] Han, Kang, Ryu: December 2013-August 2023, about 15 bp costs, daily mark-to-market with liquidation checks. Many momentum portfolios are liquidated; many with significant mean returns earn negative profits once daily price moves are considered; time-series momentum evidence is strong, cross-sectional "almost non-existent". A (28-day lookback, 5-day holding) TS portfolio is in the appendix — [paper](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf). A Google Scholar listing indicates publication in Review of Asset Pricing Studies (2026) — [Scholar](https://scholar.google.com/citations?hl=en&user=dToSvVYAAAAJ)
- [PR] Zaremba et al. (2021), 3,600+ coins, 2015-2021: small illiquid coins show 1-day reversal, the few largest and most tradeable coins show 1-day momentum — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1057521921002349)
- [WP] Dobrynskaya, 2,000 largest coins: short-horizon momentum, longer-horizon reversal, and momentum has weakened in recent years — [HSE paper](https://conference.hse.ru/files/download_file_ex?id=3B5EE9A5-0B18-458A-9458-B4ED0F6C6664&hash=FAE0AB2DC7A67656E89A0B1CB27D8C7D)
- [PR] Wen, Bouri, Xu, Zhao (2022, North American Journal of Economics and Finance), Bitcoin intraday data March 2013-May 2020: both intraday momentum and reversal exist, varying with jumps, liquidity and FOMC days — [abstract page](https://www.researchgate.net/publication/361202793_Intraday_return_predictability_in_the_cryptocurrency_markets_momentum_reversal_or_both)
- [PR] Shen, Urquhart, Wang (2022, Financial Review): Bitcoin intraday time-series momentum (first-part-of-day predicts last), attributed to liquidity provision; day boundary defined by volume — [summary](https://law-journals-books.vlex.com/vid/bitcoin-intraday-time-series-1042469240)
- [WP] Matched cross-market study: at 15-minute horizons 90% of 183 Binance pairs show significant reversal (2.7% of US stocks/ETFs), but the gross edge peaks near 1.3 bp per trade vs a 5 bp round trip; reversal concentrates after aggressive taker-flow moves — [arXiv 2608.21888](https://arxiv.org/html/2608.21888v1)
- [PR] BTC/ETH hourly Kraken data 2016-2025, session-based lagged momentum/reversal: daytime reversal contrast about 42.8 bp per session, but the extrapolated one-way break-even cost is about 2.1 bp (BTC) and 5.6 bp (ETH) before spread, slippage and funding — [MDPI JRFM 19(9):692](https://www.mdpi.com/1911-8074/19/9/692)

### Inferences
- With 10 large caps, a cross-sectional long/short ranking has little statistical power and little published support. Time-series (each coin vs its own past) is the better candidate.
- A 9 bp round trip is about 4.5 bp one-way (assuming symmetric legs). That is above the BTC break-even and only slightly below the ETH break-even in the session study, so hourly-scale reversal is unlikely to pay.
- 1- to 4-week trailing return as a direction filter is the most defensible momentum feature to test with 24h holds. The published holding periods are mostly 5 days to weeks, so 24h holding is an extrapolation.

### Gaps
- Net-of-cost Sharpe ratios and any large-cap-only split in Han et al.
- No study found that tests hourly time-series momentum on a large-cap basket with ~24h holds net of ~9 bp.

## Do RSI, MACD, Bollinger Bands or VWAP add anything?

### Takeaway
Evidence is weak and mixed, mostly from low-quality or secondary sources; several studies find them unprofitable after costs, especially on short timeframes. I found no rigorous support for any of them as a standalone hourly signal, and none at all for VWAP.

### Cited Findings
- A Bollinger Band study found the bands consistently unable to beat buy-and-hold after transaction costs (market coverage not confirmed as crypto) — [Popularity versus Profitability](https://www.researchgate.net/publication/318717250_Popularity_versus_Profitability_Evidence_from_Bollinger_Bands)
- [2nd] Bitcoin RSI/Bollinger combinations: most parameter-timeframe combinations had no positive return after costs, with short timeframes the main problem — [Lund University thesis](https://lup.lub.lu.se/luur/download?func=downloadFile&recordOId=8905915&fileOId=8905916)
- [2nd] A blog summary reports RSI/Bollinger/MACD out-of-sample crypto profits lost significance after costs and data-snooping correction; the original paper was not identified — [Apex blog](https://www.apex.exchange/blog/detail/rsi-explained). Treat as unverified.
- Contrary: an Indonesian-language study reports abnormal net returns for RSI, Bollinger and combinations, with noticeable methodological limits — [study](https://www.researchgate.net/publication/373558594_Return_Analisis_Teknikal_Moving_Average_Bollinger_Band_dan_Relative_Strength_Index_pada_Cryptocurrency)
- [WP] A VWAP crossover strategy on Ether lost money; the authors could not say VWAP improves returns, especially very short term — [arXiv 2206.14932](https://arxiv.org/pdf/2206.14932)
- [WP] An order-book study finds order-flow imbalance, spreads and VWAP deviations drive most model predictive power; this is feature importance, not a demonstrated net-of-cost edge — [arXiv 2602.00776](https://arxiv.org/html/2602.00776)
- [WP] The mean-reversion study says a VWAP-to-VWAP return variant scores higher only through mechanical smoothing and is not tradable — [arXiv 2608.21888](https://arxiv.org/html/2608.21888v1)

### Inferences
- These are transforms of the same price series as momentum/reversal, so they are unlikely to be independent information. Any backtest that uses VWAP or typical-price fills must use executable prices, or it will show artificial reversal.
- Hudson and Urquhart's rule universe included oscillator-type classes that showed in-sample significance, so "oscillators never work" would overstate the evidence.

### Gaps
- No peer-reviewed, data-snooping-corrected, net-of-cost test of RSI, MACD, Bollinger or VWAP on hourly large-cap crypto was found.
- MACD-specific crypto evidence of acceptable quality was not found.

## Does volatility-managed position sizing help?

### Takeaway
Crypto studies suggest volatility scaling improves momentum risk-adjusted returns, but they are mostly working papers or secondary summaries, and the rigorous equity literature shows the gain can disappear once estimation error and costs are included. Treat it as a risk control, not a source of alpha.

### Cited Findings
- [2nd] A social-media summary of a recent crypto study: volatility scaling raised Sharpe by about 0.43-0.44 for 1-3 week momentum and survived 25 bp costs; original paper not located, unverified — [Quantitativo note](https://substack.com/@quantitativo/note/c-146936394)
- [PR/WP] "Cryptocurrency momentum has (not) its moments": risk-managed crypto momentum nearly doubled the Sharpe ratio in normal periods with turnover comparable to plain momentum — [paper](https://www.researchgate.net/publication/380467146_Cryptocurrency_momentum_has_not_its_moments)
- [PR] DeMiguel et al. (Journal of Finance, 2024), equities: estimation error and costs largely offset gains from volatility-managing individual factors (five of nine have negative out-of-sample Sharpe); multifactor portfolios fare better — [Wiley](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13395)
- [WP] The Donchian ensemble result above uses volatility-based sizing with a 25% target — [Concretum](https://concretumgroup.com/catching-crypto-trends-a-tactical-approach-for-bitcoin-and-altcoins/)

### Inferences
- Test it as a sizing overlay on an existing signal (inverse recent realized vol, with a leverage cap and a no-trade band), and judge by drawdown and out-of-sample Sharpe, not raw return.

### Gaps
- No peer-reviewed evidence on volatility scaling at hourly rebalancing with 24h holds.

## Is there exploitable intraday or weekend seasonality?

### Takeaway
Volume and volatility cycles by hour and weekend are robust; return seasonality is much less so and has shown instability. The late-UTC-evening BTC effect is worth a test but not trust.

### Cited Findings
- [PR] Study of 15+ million observations from seven exchanges: time-specific return anomalies exist but do not persist over time — [On the Intraday Behavior of Bitcoin](https://ledgerjournal.org/ojs/ledger/article/download/213/212/1232)
- [WP] Vojtko and Javorská (2023): largest significant BTC returns cluster around 21:00-23:00 UTC; proposes holding only in those hours — [The Seasonality of Bitcoin](https://www.researchgate.net/publication/378110832_The_Seasonality_of_Bitcoin)
- [2nd] Padysak and Vojtko (2022), Gemini hourly 2015-2022: the 15:00-21:00 UTC pattern differs on weekends and holidays (blog summary only) — [PapersWithBacktest](https://paperswithbacktest.com/blog/bitcoin-never-sleeps-exploiting-seasonality)
- [PR] "Revisiting seasonality in cryptocurrencies" (Finance Research Letters, 2024): the positive Bitcoin Monday effect does not persist after 2015; weekends show lower activity rather than robust return anomalies — [IDEAS](https://ideas.repec.org/a/eee/finlet/v64y2024ics1544612324004598.html)
- [PR] Hour-of-day activity effects diminish on weekends — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1544612322003269)

### Inferences
- Hour/weekend are more useful as inputs to volatility, liquidity and cost estimates than as direction signals.
- A 2-hour holding window like 21:00-23:00 does not match 24h holds; at most it could inform entry/exit timing.

### Gaps
- No data-snooping-corrected, post-2022 replication of hour-of-day return effects across large-cap altcoins was found.

## What is known about combining many indicators, and how should tests be controlled?

### Takeaway
Adding indicators raises the number of trials, so the bar for significance rises; evidence that more technical features help net of costs is limited and non-uniform. Trade conversion (when to act on a forecast given costs) can matter as much as which features are used.

### Cited Findings
- [WP] Bysik and Ślepaczuk: ~70,000 hourly BTC/USDT bars, 27-fold walk-forward, out-of-sample from 2018, 10 bp costs. Technical indicators improved performance only in selected cases; the main obstacle was converting forecasts into trades, and a cost-aware execution filter improved results; XGBoost's lead over neural nets was not statistically established — [arXiv 2606.00060](https://arxiv.org/html/2606.00060v1)
- [PR] Harvey, Liu, Zhu (2016): a newly proposed factor should clear a t-statistic of about 3.0, not 2.0, given the number of factors tried (equity setting) — [paper](https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF). Disputed: [arXiv 2206.15365](https://arxiv.org/pdf/2206.15365) argues most claimed findings are likely true.
- [2nd] Deflated Sharpe ratio (Bailey and López de Prado 2014) adjusts for number of trials and non-normality; probability of backtest overfitting (Bailey et al. 2017) measures how often the in-sample winner falls below the out-of-sample median — [tutorial](https://dev.to/javadzareei/your-best-backtest-is-probably-luck-auditing-200-strategies-in-20-lines-of-python-1ml2)
- [2nd] White's Reality Check and Hansen's SPA are stationary-bootstrap tests of whether the best strategy beats a benchmark; SPA studentises and is less diluted by poor strategies; Romano-Wolf stepdown identifies which strategies beat it while controlling family-wise error — [holdout README](https://github.com/mlubbad/holdout), [deflated-alpha](https://github.com/0scarito/deflated-alpha)
- [2nd] One author's simulation: DSR keeps false positives near zero at a large cost in power; Bonferroni, Reality Check and SPA hold them near 5% — [Overfitting-Diagnostics](https://github.com/jettjolliffe/Overfitting-Diagnostics)

### Inferences
- "As many indicators as possible" is not supported. A better design is a few weakly correlated families (slow trend/breakout, 1-4 week time-series momentum, volatility state/sizing, cost and liquidity filter), each added only if it improves net out-of-sample results over the existing set.
- Count every variant ever tried (including discarded ones) as a trial when computing DSR or SPA.
- Ten large caps are highly correlated, so trades across coins are not independent observations; use block or day-clustered bootstraps. The reversal preprint makes the same caution about its cross-section ([arXiv 2608.21888](https://arxiv.org/html/2608.21888v1)).

### Gaps
- No study found that quantifies diminishing returns from adding technical indicators in crypto specifically.
- Forecast-combination and 1/N literature was not successfully searched.

## What follows for this bot, and what should be tested first?

### Takeaway
Nothing found validates an edge at exactly 1h bars / ~24h holds / 9 bp. The candidates worth testing are slow trend filters and volatility-aware sizing; hourly oscillators and short reversal are low priority.

### Cited Findings
- [PR] Time-series momentum survives realistic assumptions better than cross-sectional — [Han et al.](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)
- [WP] Cost-aware trade filtering improved hourly ML strategy results — [arXiv 2606.00060](https://arxiv.org/html/2606.00060v1)

### Inferences
- Cost arithmetic (own calculation, not from a source): one round trip per day at 9 bp is about 33% per year of notional for a continuously deployed slot (0.09% x 365). Any signal must clear that before funding and slippage.
- Suggested order (judgment, not evidence-ranked in any study): (1) cost-aware entry threshold / no-trade band; (2) daily multi-lookback Donchian or 1-4 week momentum as a direction filter; (3) inverse-volatility sizing; (4) hour/weekend effects only as liquidity/volatility inputs; (5) RSI/MACD/Bollinger/VWAP only if they add out-of-sample value beyond 1-4.
- Pre-register each test and report SPA or deflated Sharpe over the full trial count.

### Gaps
- Funding rates, open interest, order flow and other non-price data were outside this scope.
- The repository's own prior test results (docs/MEMORY.md) were not cross-checked in this pass; some of these candidates may already have been tested.
