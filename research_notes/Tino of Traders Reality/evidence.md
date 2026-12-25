# Independent evidence for and against the Traders Reality (Tino) method

Scope: PVSRA vector candles / VSA, market-maker manipulation cycles and stop hunts, session / Asian-range breakouts, EMA stacks (incl. 800 EMA), ADR and previous high/low levels, and round-number levels. The question is whether any of these has a measured edge, especially in crypto, after costs.

Method note: 15 tool calls (web search, plus attempted fetches). WebFetch to **arxiv.org** and **ideas.repec.org** failed because those hosts are outside this session's allowed network (DNS ENOTFOUND). Most findings below therefore come from abstracts, repository listings and search-result excerpts, not full texts. Specific numbers marked "(abstract/excerpt)" should be checked against the paper before anyone relies on them.

---

## Q1. Are there published backtests of the method's components, and what did they find?

### Takeaway
None of the Traders Reality-branded constructs has a published, independent, cost-inclusive, out-of-sample backtest: not PVSRA vector candles, not the market-maker weekly cycle, and not Asian-range or ADR rules as taught. The only component with a real academic literature behind it is the moving-average trend filter. In crypto that literature mostly finds gross predictive power, but the profit is fragile to costs, to the choice of coin and period, and to data-snooping controls. Wyckoff/VSA has only anecdotal tests, and the one self-reported systematic test failed out of sample.

### Cited Findings

**PVSRA / vector candles**
- I found no backtest results anywhere. Every search hit is a TradingView indicator listing. For example, "PVSRA Auto" classes a candle as Peak when its volume is at least 200% of the prior 10-bar average and Rising at 150%, and its author says it is "not a trading signal on its own". A "PVSRA v5" strategy script trades "volume-driven threshold breaches" expecting reversion, but its listing shows no performance figures. — [TradingView PVSRA Auto](https://br.tradingview.com/script/jZR20JlW-PVSRA-Auto-PhantomCipher/); [TradingView PVSRA v5](https://www.tradingview.com/script/Ur1WikV7-PVSRA-v5/); [Vector Candle MTF table](https://www.tradingview.com/script/PVMbUnjT-Vector-Candle-Multi-Timeframe-Analysis-Bull-Bear-Table/)

**Volume Spread Analysis / Wyckoff**
- The only systematic test found is a self-reported MQL5 blog post, not peer-reviewed. It tried 324 Wyckoff "spring" rule combinations on gold CFD data. The best rule was profitable in 2010–2017 and lost money in 2018–2026, a textbook overfit and decay pattern. Trades were simulated on closed bars with the real spread paid. The author notes that CFD gold has only tick volume, not exchange volume. — [MQL5 blog](https://www.mql5.com/en/blogs/post/782618)
- A compilation page says the main quantitative criticism of "successful" Wyckoff backtests is overfitting. It also says historical charting success is "heavily impacted by survivorship bias and post-hoc data mining", and that it found no documented use of the method by top systematic funds. The author is anonymous, so treat this as commentary. — [evidencefinance.neocities.org](https://evidencefinance.neocities.org/wyckoff)
- I found no peer-reviewed out-of-sample study of VSA or Wyckoff signals. (Search result; see Gaps.)

**Market-maker weekly cycle (BTMM / Steve Mauro lineage, which Traders Reality builds on)**
- I found no independent backtest of the weekly cycle. The available material is promotional chart posts describing accumulation, then manipulation (a stop hunt), then trend release, and seminar notes on "The Three Day Cycle". — [TradingView Weekly MM Cycle](https://tradingview.com/chart/AUDJPY/YGP8MN3k-Weekly-Market-Maker-Cycle-Go-With-It); [Studocu Mauro notes](https://www.studocu.com/row/document/university-of-namibia/computer-science/steve-mauro-notes/101534871)
- An adjacent vendor-authored test covered 11 supply/demand and order-block methods on 28 forex pairs over 2016–2026, and reported that 10 of the 11 lost money after costs. The author also notes the unfalsifiability problem: "Every loss becomes 'that wasn't a real zone', and every win proves the method." This is from a search summary of MQL5 results; I could not open the page to confirm the URL or the numbers. — [MQL5 blog (likely source)](https://www.mql5.com/en/blogs/post/783344)
- A vendor page for an "MMXM" (ICT market-maker model) guide claims it is "backtested" but publishes no results. — [Backtrex MMXM](https://backtrex.com/en/blog/mmxm-ict-market-maker-model-guide)

**Moving-average and trend rules in crypto (the closest analogue to the EMA stack and the 800 EMA)**
- *Annals of Operations Research*, 2021 (Hudson & Urquhart, "Technical trading and cryptocurrencies"). The study tests about 15,000 rules across five rule classes and reports "predictive power and profitability in every class and cryptocurrency examined". Breakeven transaction costs for most rules are well above observed crypto costs (abstract/excerpt). — [Springer](https://link.springer.com/article/10.1007/s10479-019-03357-1); [PDF mirror](https://typeset.io/pdf/technical-trading-and-cryptocurrencies-1w8eblmirh.pdf)
- Grobys, Ahmed & Sapkota (2020), *Finance Research Letters*. Daily data on 11 cryptocurrencies, 2016–2018. A 20-day MA rule did best, with excess return of 8.76% per year **excluding Bitcoin**, which implies the rule did not add value on BTC itself in that sample (abstract/excerpt). — [Osuva PDF](https://osuva.uwasa.fi/bitstream/10024/11192/2/Osuva_%20Grobys_Ahmed_Sapkota_2020.pdf)
- *J. of International Financial Markets, Institutions & Money*, vol. 79 (2022). Tests 69 MA and breakout rules on daily and 1-minute data across 2016–2021 bubble periods, with and without costs. Results are mixed: the rules helped for some coins (Ripple, Litecoin) and hurt for others (Bitcoin, Ethereum) (excerpt). — [RePEc](https://ideas.repec.org/a/eee/intfin/v79y2022ics1042443122000816.html) (fetch blocked)
- *Financial Markets and Portfolio Management*, 2023. Uses a wide set of MA rules with multiple-hypothesis testing for data snooping, and reports that results are "very sensitive to moderate transaction costs" (excerpt). — [Springer PDF](https://link.springer.com/content/pdf/10.1007/s11408-023-00433-2.pdf)
- Erasmus MSc thesis (Bakker). Tests 3,312 intraday rules on 5-minute BTC/USD data, 2013–2017, and reports profitable rules that survive data-snooping and cost adjustments. This is a student thesis and the sample is early and illiquid. — [EUR thesis](https://thesis.eur.nl/pub/41546/Bakker.pdf)
- arXiv preprint 2602.10785 (Feb 2026). An EMA walk-forward study on 1–60 minute intraday crypto data. It explicitly criticises prior work for omitting fees and slippage and for "repeated optimizations on data designated as out-of-sample". I could not read the full results because arxiv.org is blocked. — [arXiv 2602.10785](https://arxiv.org/html/2602.10785v1)

**Opening/Asian-range breakouts and previous-day high/low and ADR**
- I found no crypto-specific opening- or Asian-range breakout backtest that includes both costs and out-of-sample testing. One practitioner piece shows a classic ORB variant turns into a loser once a single outlier day is removed, and warns that bar-based backtests overstate breakout fills in fast markets. — [QuantInsti ORB](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)
- A Gate.com explainer offers only a *hypothetical* BTC/USDT-perp ORB with a 15-minute range starting 00:00 UTC, with no results. — [Gate.com](https://www.gate.com/learn/articles/what-is-orb-trading-strategy)
- Previous-day high/low and ADR: the available "evidence" is community indicators with optional backtest windows and an analytics vendor (Edgeful) that reports break frequencies of the prior day's range. I found no published numbers and no independent study. — [TradingView PDH/PDL](https://id.tradingview.com/script/3QWpoMwv-Previous-Day-High-Low-Breakout-Indicator/); [Edgeful](https://www.edgeful.com/blog/posts/previous-days-range-report)

**Classic survey**
- Park & Irwin (2007), *Journal of Economic Surveys* 21(4):786–826, "What do we know about the profitability of technical analysis?". As cited, it concludes that technical analysis was profitable in FX and commodity futures, especially in earlier samples. It flags testing problems: data snooping, ex-post rule selection, and the difficulty of estimating risk and transaction costs. Later work finds daily-data profits declined or vanished in stocks. — [RePEc listing](https://econpapers.repec.org/RePEc:bla:jecsur:v:21:y:2007:i:4:p:786-826); [AgMAS working-paper version](https://ageconsearch.umn.edu/record/37487/files/AgMAS04_04.pdf)
- Park & Irwin (2010), *Journal of Futures Markets* 30(7), "A reality check on technical trading rule profits in U.S. futures markets", is the data-snooping-adjusted follow-up. — [RePEc](https://ideas.repec.org/a/wly/jfutmk/v30y2010i7p633-659.html)
- WIFO working paper (Schulmeister, 2007). Argues technical profits migrated to intraday data: the same models on 30-minute data produced an average gross 7.2% per year over 1983–2007 (gross, not net). — [WIFO WP 2007/289](https://wifo.ac.at/wp-content/uploads/upload-4606/WP_2007_289.pdf)

### Inferences
- In evidence terms the Traders Reality bundle splits in two. The trend-filter part (EMA stack, 800 EMA) has a large literature showing *gross* predictability in crypto. Net-of-cost profitability is coin-, period- and frequency-dependent, and weakest on BTC and ETH, the most liquid and most likely traded pairs. The proprietary parts (vector candles, the MM weekly cycle, Asian-range/ADR rules as taught) have **zero** independent tests. That is an absence of evidence, not evidence of no edge.
- The one VSA/Wyckoff test found, 324 variants that collapsed out of sample, matches the standard multiple-testing failure pattern. It suggests a discretionary volume-pattern method will look good in hindsight and decay when frozen.
- Higher-frequency MA studies report profits that are more cost-sensitive. A method built on 1–15 minute vector candles faces the hardest cost hurdle.

### Gaps
- I could not read full texts (arXiv and RePEc blocked), so I could not extract Sharpe ratios, cost assumptions or out-of-sample splits from the 2021–2026 crypto MA papers.
- I found no study of the specific 800 EMA (or an 8/13/21/50/200/800 stack) as a filter. Its closest proxy is long-lookback time-series momentum (see Q2).
- I found no study of Asian-range breakouts in crypto, nor of ADR "exhaustion" targets, in any market.
- I found no Forex Factory or Reddit backtest thread specifically on PVSRA; none surfaced in search.

---

## Q2. What does market-microstructure research say about stop hunting, round numbers, prior highs/lows, session effects and crypto trend following?

### Takeaway
The strongest academic support for any Traders Reality idea is Carol Osler's FX order-book work. Stop-loss orders really do cluster just beyond round numbers, and prices really do move faster ("cascade") when they reach those clusters. The effect lasts hours, not days, and the evidence is correlational. Published support and resistance levels predicted intraday trend interruptions better than random levels. Crypto prices cluster at round numbers too, but returns after round numbers show no reliable pattern. Crypto time-series momentum is well documented. Intraday time-of-day *return* anomalies in Bitcoin are unstable, while *activity* follows traditional market hours.

### Cited Findings

**Stop-loss clustering, round numbers and cascades (FX)**
- Osler, NY Fed Staff Report 125 / *Journal of Finance* 58(5), 2003, "Currency orders and exchange rate dynamics". Stop-loss orders cluster strongly just beyond round numbers: sell-stops just below, buy-stops just above. Take-profit orders cluster *at* round numbers. The paper offers this as an explanation for two technical-analysis predictions: trends reverse at support and resistance (take-profits) and accelerate once levels are crossed (stops). — [NY Fed SR125](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf); [JF via RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819)
- Osler, NY Fed Staff Report 150, "Stop-loss orders and price cascades in currency markets" (later in the *Journal of International Money and Finance*). Exchange-rate trends are unusually rapid when rates reach levels where stop-losses are documented to cluster. The response to stop-loss orders is larger and longer-lasting than to take-profit orders. Results are significant for **hours but not days**, and Osler states statistics cannot prove causality. Data: about 9,700 stop-loss and take-profit orders at one large dealing bank, 1 Sep 1999 to 11 Apr 2000. — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf); [conference draft](https://icmaif.soc.uoc.gr/Year/8conf/docs/Osler-Price%20Cascades-03-03.doc)
- Osler (2000), FRBNY *Economic Policy Review*, "Support for Resistance". It tested support and resistance levels that six FX firms published to customers against 10,000 sets of *arbitrary* levels, using 1-minute data from 9am to 4pm New York time, 1996–1998. There is "strong evidence" that the published levels predict intraday trend *interruptions*. Predictive power varies by currency and firm, and lasts at least five business days after publication. An excerpt cites a 56.2% average bounce rate off arbitrary levels, which shows bounces are common even at random levels; that figure is fragmentary, so verify it. — [FRBNY EPR](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.html); [PDF](https://resources.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf)

**Round numbers in crypto**
- Urquhart (2017), *Economics Letters* 159:145–148, "Price clustering in Bitcoin". Significant clustering at round numbers: over 10% of prices end in .00. Price and volume relate positively to clustering, consistent with Harris's negotiation hypothesis. As summarised from the abstract and listings, there is **no significant pattern of returns after round numbers**. — [Southampton eprints](https://eprints.soton.ac.uk/412873/); [EconPapers](https://econpapers.repec.org/RePEc:eee:ecolet:v:159:y:2017:i:c:p:145-148)
- Follow-ups: one study finds psychological barriers in BTC, Dash, NEM and XRP. An ICIS 2019 paper finds barriers at the 1,000 and 10,000 levels and clustering at the 10 and 100 levels on Coinbase, Bitstamp and Bitfinex. Quiroga-García et al. (2022) find marked clustering for ETH, XRP and LTC. — [ICIS 2019](https://aisel.aisnet.org/icis2019/blockchain_fintech/blockchain_fintech/12); [Price clustering extension, FRL 2020](https://ideas.repec.org:443/a/eee/finlet/v32y2020ics1544612318305907.html); [Financial Innovation 2022](https://ideas.repec.org/a/spr/fininn/v8y2022i1d10.1186_s40854-021-00307-4.html)

**Liquidation cascades and stop hunts in crypto**
- I found no peer-reviewed study testing whether stops or liquidations cluster at prior swing highs and lows, or whether a "sweep" of those levels reliably reverses. Two 2026 arXiv preprints study Binance and BTCUSDT perpetual liquidation cascades (LUNA May 2022, FTX Nov 2022, Aug 2024 yen-carry, Dec 2024, Feb 2025, Apr 2025 and others). As reported, no tested price, leverage or order-flow metric warned consistently before all seven, which suggests cascades are not reliably predictable in advance. — [arXiv 2607.27070](https://arxiv.org/pdf/2607.27070); [arXiv 2608.03616](https://arxiv.org/pdf/2608.03616); [CryptoSlate summary](https://cryptoslate.com/new-bitcoin-study-shows-the-strongest-recurring-liquidation-warning-signs-cannot-warn-of-an-individual-crash/)
- Compliance and industry commentary (not empirical tests): cascades form where many traders share leverage profiles and liquidation thresholds in narrow bands, and get worse when depth is thin. — [Elliptic](https://www.elliptic.co/corpus/gen-3051/market-risk/liquidity-risk-and-forced-liquidation-cascades-in-crypto-markets.html)

**Session and intraday seasonality in crypto**
- Baur, Cahill, Godfrey & Liu (2019), *Finance Research Letters* 31:78–92. Over 15 million observations from seven continuously traded BTC exchanges. Time-of-day *return* anomalies exist in some periods but **do not persist over time**. Trading *activity* is persistently lower in local evenings and on weekends. — [EconPapers](https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92); [UWA repository](https://research-repository.uwa.edu.au/en/publications/bitcoin-time-of-day-day-of-week-and-month-of-year-effects-in-retu/)
- Eross, McGroarty, Urquhart & Wolfe (2019), *Research in International Business and Finance*. Four years of 5-minute Bitstamp data. Intraday return and volume patterns resemble FX, with returns falling from about 4pm until midnight. Realised volatility is fairly flat across the day. — [Southampton eprints](https://eprints.soton.ac.uk/429352/)
- Jahanshahloo, Corbet & Oxley (2022), *Finance Research Letters*. NYSE sessions lead Bitcoin trading activity, and the authors call Bitcoin "at best, '12/5'" rather than 24/7. — [Cardiff ORCA](https://orca.cardiff.ac.uk/151082)

**Time-series momentum / trend following in crypto**
- Liu & Tsyvinski, "Risks and Returns of Cryptocurrency" (NBER w24877; *Review of Financial Studies* 2021). Strong time-series momentum at daily and weekly horizons for BTC, XRP and ETH. Investor-attention proxies forecast returns. — [NBER](https://www.nber.org/papers/w24877); [SSRN](https://papers.ssrn.com/abstract=3226806)
- Liu, Tsyvinski & Wu, "Common Risk Factors in Cryptocurrency" (published in the *Journal of Finance*). A three-factor model (market, size, momentum) prices crypto momentum strategies. — [Cowles PDF](https://cowles.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf)
- Han, Kang & Ryu (AUT working paper). Under more realistic implementation assumptions, time-series momentum stays strong while cross-sectional momentum is weak. — [AUT ACFR PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)
- Shen, Urquhart & Wang (2022), *Financial Review*, "Bitcoin intraday time series momentum". Using volume as the clock, the first half-hour return positively predicts the last half-hour return, which the authors attribute to liquidity provision. — [Birmingham repository](https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/)

### Inferences
- Osler gives a *mechanical*, non-conspiratorial basis for "stop hunts". Stops pile up just beyond round numbers (and plausibly beyond obvious prior highs and lows), and touching them accelerates price for hours. This supports *part* of the Traders Reality story: liquidity pools beyond obvious levels, and fast moves through them. It does not require, or support, the claim that a coordinated "market maker" engineers weekly cycles. Ordinary order-flow mechanics produce the same chart pattern.
- Osler's design (published levels vs 10,000 random levels) is the right template for testing Tino-style levels. Arbitrary levels "bounce" often, so a level must beat a random-level baseline, not just show bounces.
- Round-number clustering in crypto is real. Urquhart reports no exploitable return pattern after round numbers, so "round numbers matter" holds for *where orders sit*, not necessarily for *direction*.
- Session timing matters for *activity and volatility* (useful for execution and timing filters). The evidence for stable session *return* edges (Asian-range fade/breakout) is weak, because return anomalies did not persist in Baur et al.
- The 800 EMA and EMA stacks are best understood as long-lookback trend or TSMOM filters. That is the most evidence-backed component, but the evidence is for *generic* trend following, not these specific lengths.

### Gaps
- Osler's FX data are 1999–2000 from a single bank. I found no equivalent order-level study for modern crypto venues; for example, whether Binance perp stop or liquidation orders cluster beyond prior day highs and lows or round numbers.
- I could not obtain effect sizes (bps per hour, hit rates) for the cascade effect or for Shen et al.'s intraday momentum without the full texts.
- I found no study testing "sweep of previous-day high/low then reversal" as an event study in any market.

---

## Q3. What critiques exist of "smart money" / market-maker-manipulation education (ICT, BTMM, Traders Reality)?

### Takeaway
I found no peer-reviewed test of ICT/SMC/BTMM concepts as defined. Critiques come from backtesting vendors, MQL5 developers and blogs, and converge on four points. The rules are too vague to reproduce. The frameworks are unfalsifiable because failures are reclassified ("not a real zone"). Signature patterns such as fair-value gaps occur constantly even in random walks. Founders' performance claims are unaudited. Crypto volume, PVSRA's input, is also heavily contaminated by wash trading on unregulated venues.

### Cited Findings
- I found no peer-reviewed study testing ICT/SMC concepts as defined; one critic cites only an unreviewed 2026 preprint. — [Thor Trade Copier blog](https://thortradecopier.com/blog/does-ict-smart-money-concepts-work)
- **Reproducibility:** ambiguity over which combination of order blocks, FVGs, kill zones and liquidity sweeps counts as a signal makes backtests "impossible to reproduce consistently". Two ICT traders with slightly different entry rules get very different results. — [Forex Tester](https://forextester.com/blog/ict-smc-backtesting-one-repeatable-setup/); [Backtrex SMC vs ICT](https://backtrex.com/en/blog/smc-vs-ict-trading-comparison-backtest)
- **Base rates:** a blogger's own random-walk simulation found FVGs on about a third of bars, and 83.4% of bullish FVGs "revisited" within 20 bars. Gap fills are therefore expected by chance and are not evidence of smart-money intent. This is the blog's own simulation, not a published study. — [MQL5 blog "Alpha Decay, SMC Traps"](https://www.mql5.com/en/blogs/post/775689)
- **Mechanical tests:** a developer reports that an automated raw-FVG strategy in MetaTrader 5 was not profitable. — [MQL5 blog](https://www.mql5.com/en/blogs/post/775689)
- **Unaudited claims:** Michael Huddleston's (ICT's) claimed private-account results have no brokerage statements or external audit. — [Backtrex profile](https://backtrex.com/en/blog/ict-real-name-michael-huddleston)
- **Repackaging:** SMC is described as price action repackaged with new terminology, without a clear causal explanation for why imbalances fill. — [EarnForex SMC flaws](https://earnforex.com/guides/smart-money-concepts-flaws)
- **Unfalsifiability:** "Every loss becomes 'that wasn't a real zone', and every win proves the method." This comes from the author of the 11-method / 28-pair test (10 of 11 lost after costs), who is a vendor. — [MQL5 (attribution from search summary)](https://www.mql5.com/en/blogs/post/783344)
- **Backtest vs live divergence:** a forum post notes that backtests "looked fine" while live signals over the same months differed, and asks for multi-year broker-verified records instead. — [MQL5 forum](https://www.mql5.com/en/forum/518149)
- **Volume quality in crypto, directly relevant to PVSRA:** Cong, Li, Tang & Yang, "Crypto Wash Trading", *Management Science* 69(11):6427–6454 (2023). Wash trading averaged **over 70% of reported volume on unregulated exchanges** (late-2019 sample), detected via first-digit distributions, trade-size rounding and tail tests. Regulated spot exchanges were about 0.8% of total reported crypto volume. A separate Management Science study by Jiasun Li et al. on a different dataset estimated wash trades at about 2.1% of transactions, so estimates vary widely by venue and method. — [NBER w30783](https://nber.org/papers/w30783); [INFORMS](https://pubsonline.informs.org/doi/10.1287/mnsc.2021.02709); [GMU news on Li](https://business.gmu.edu/news/2024-08/self-dealing-has-long-history-crypto-exchanges)
- FX tick volume (not real volume) is the input for forex PVSRA/VSA. The MQL5 Wyckoff test explicitly flags tick volume as a weakness. — [MQL5 blog](https://www.mql5.com/en/blogs/post/782618)

### Inferences
- The "market maker manipulation" narrative is structurally unfalsifiable as usually taught. Any move can be relabelled after the fact as accumulation, manipulation or release. Hindsight-annotated charts, the main teaching medium, are therefore not evidence.
- PVSRA's core input (volume relative to a 10-bar average) is only meaningful on venues with credible volume. For a crypto bot that means regulated or top-tier venue data, or a cross-venue aggregate. Raw volume from smaller exchanges may be mostly fabricated.
- Survivorship bias is a natural concern: educators are visible *because* they survived and their students' losses are unreported. I found no source quantifying it for Traders Reality specifically.

### Gaps
- I found no critique or review specific to Traders Reality / Tino; all critiques found target ICT, SMC or BTMM generically.
- I found no audited performance record for Traders Reality educators or students.

---

## Q4. Which parts look most and least plausible, and which are testable?

### Takeaway
Most plausible: long-lookback trend filters (EMA stack / 800 EMA as a time-series-momentum proxy), the existence of order and stop clustering beyond round numbers and obvious levels, and session-dependent volatility and activity. All rest on peer-reviewed evidence, though net-of-cost edge on BTC and ETH is unproven. Least plausible: intentional market-maker weekly cycles, and vector candles as a predictive signal on crypto venues with questionable volume. Nearly every component *can* be made testable by freezing mechanical definitions and comparing against a random baseline.

### Cited Findings
(Evidence supporting each rating is cited in Q1–Q3; repeated here for traceability.)
- Trend filter: crypto TSMOM is strong at daily and weekly horizons — [Liu & Tsyvinski, NBER](https://www.nber.org/papers/w24877); survives more realistic assumptions — [Han, Kang & Ryu](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf); MA-rule profits are cost-sensitive and weaker on BTC and ETH — [JIFMIM 2022](https://ideas.repec.org/a/eee/intfin/v79y2022ics1042443122000816.html), [FMPM 2023](https://link.springer.com/content/pdf/10.1007/s11408-023-00433-2.pdf), [Grobys et al. 2020](https://osuva.uwasa.fi/bitstream/10024/11192/2/Osuva_%20Grobys_Ahmed_Sapkota_2020.pdf)
- Stop clustering and cascades beyond round numbers (FX, hours-scale) — [Osler SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf), [Osler JF 2003](https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819)
- Published S/R levels beat random levels at predicting intraday interruptions — [Osler 2000](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.html)
- Crypto round-number clustering is real but gives no return signal — [Urquhart 2017](https://eprints.soton.ac.uk/412873/)
- Session return anomalies are unstable; activity patterns are stable — [Baur et al. 2019](https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92), [Jahanshahloo et al. 2022](https://orca.cardiff.ac.uk/151082)
- Volume-based signals: wash trading over 70% on unregulated venues — [Cong et al. 2023](https://nber.org/papers/w30783); the VSA/Wyckoff systematic test failed out of sample — [MQL5](https://www.mql5.com/en/blogs/post/782618)

### Inferences

**Plausibility ranking** (my synthesis, not a source claim):

| Component | Plausibility | Evidence basis | Main caveat |
|---|---|---|---|
| EMA stack / 800 EMA as trend filter | Moderate–high (as a filter) | Crypto TSMOM and MA literature | Specific lengths untested; net edge on BTC/ETH fragile to costs; likely redundant with any generic trend filter |
| Round numbers as liquidity / volatility zones | Moderate | Osler (FX); Urquhart and follow-ups (crypto clustering) | Clustering ≠ directional edge; Osler's effect lasts hours |
| Stop hunts as *mechanical* cascades through clustered stops | Moderate | Osler cascades | No crypto order-level confirmation; no evidence sweeps reliably *reverse* |
| Session timing (activity and volatility) | Moderate for execution and timing | Baur; Eross; Jahanshahloo | Session *return* edges unstable |
| Previous-day high/low as S/R | Low–moderate | Indirect (Osler published-levels result) | No direct test found |
| ADR as exhaustion / target | Low (untested) | None found | Pure practitioner lore |
| Asian-range breakout / fade | Low (untested in crypto) | ORB literature mostly equities/futures; fragile | Crypto is 24/7; "Asian session" boundaries arbitrary |
| PVSRA vector candles as signal | Low | None; VSA/Wyckoff test failed OOS | Wash-traded volume (crypto), tick volume (FX); 10-bar/200% thresholds arbitrary |
| Market-maker weekly manipulation cycle | Very low | None | Unfalsifiable as taught; same chart patterns arise from ordinary order flow |

**Testable formulations** (each needs frozen rules, fees and slippage, a held-out period, and a multiple-testing correction across variants):
1. *Vector-candle event study:* after bars with volume ≥200% of the 10-bar average (using regulated or top-venue volume), measure forward 1–24h returns and the "recovery-to-wick" probability versus matched random bars of similar range.
2. *Level-touch test (Osler design):* compare bounce and breakthrough rates and post-touch velocity at round numbers, PDH/PDL, weekly high/low and Asian-range bounds against thousands of random levels at similar distance.
3. *Sweep-and-reverse:* when price trades through the PDH/PDL or Asian high/low and closes back inside within N bars, measure net forward returns against an unconditional baseline.
4. *ADR exhaustion:* once the realised intraday range exceeds X% of the 14-day ADR, test whether continuation probability actually drops versus the unconditional.
5. *Trend-filter increment:* check whether the EMA stack / 800 EMA filter adds net Sharpe over a plain long-lookback TSMOM filter. If not, it is redundant.
6. *Session filter:* test whether trading only in London/NY-overlap hours improves net expectancy mainly through lower slippage and costs rather than through return differences.

### Gaps
- No source rates Traders Reality components specifically; the ranking above is my inference from adjacent evidence.
- Whether any of these survive costs on the bot's actual venue and pairs can only be settled by running the tests above. I found no external result that answers it.
