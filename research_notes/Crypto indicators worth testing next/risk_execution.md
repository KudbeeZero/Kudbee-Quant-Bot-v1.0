# Risk, portfolio and execution improvements for a thin-edge 1h crypto bot (no new entry indicators)

## How should size be set (volatility targeting, fractional Kelly)?

### Takeaway
Sizing changes drawdown far more reliably than it changes edge. Use small fixed-fraction risk set from a portfolio-level fractional Kelly bound; treat volatility targeting as a tail and drawdown tool, not a return booster. Evidence: moderate for tail reduction, weak or contested for higher Sharpe.

(Method note for the writer: external claims below come from search-result summaries. Full pages could not be fetched because arxiv.org and www.lehigh.edu are outside this session's allowed network domains. Verify numbers against the primary PDFs before quoting them.)

### Cited Findings
- Cederburg et al. (JFE 2020), 103 equity strategies: no systematic evidence that volatility-managed versions beat unmanaged ones; real-time versions of the spanning-regression strategies generally earn lower certainty equivalents and Sharpe ratios, mainly from structural instability. — [COWY paper](https://www.lehigh.edu/~xuy219/research/COWY.pdf)
- Follow-ups disagree: downside-volatility scaling is reported to do better than total-volatility scaling. — [Downside paper](https://www.lehigh.edu/~xuy219/research/Downside.pdf); a conditional multifactor version is reported to work out of sample net of costs — [Martin-Utrera et al.](https://wp.lancs.ac.uk/fofi2022/files/2022/08/FoFI-2022-076-Alberto-Martin-Utrera.pdf)
- Harvey et al. (Man Group, 60+ assets, 2018): volatility targeting consistently reduces the likelihood of extreme returns; Sharpe effect negligible for bonds, currencies and commodities. Authors are Man-affiliated, not independent. — [Harvey et al.](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf), [Man summary](https://www.man.com/insights/the-impact-of-volatility-targeting)
- Kelly needs estimates of mean and covariance; estimation error (especially in the mean) can cause over-betting and ruin; fractional Kelly moderates it. — [MacLean, Thorp, Ziemba](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf), [Kelly chapter](https://www.maths.ed.ac.uk/mckinnon/blackouts/StochOptFinanceAndEnergySpringer/Chap1_KellyZiemba.pdf)
- Project data: per-trade standard deviation about 1.63R. — [repo docs/MEMORY.md §22](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project data: all signals on ten coins 2019-2026 (about 3,200 trades a year) gave max drawdown 214R, a 46-loss run, 36% losing months, worst month -106R; 0.5-1% risk per trade on the whole book is ruled out. — [repo docs/MEMORY.md §107](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project data: an earlier per-trade volatility-size test lowered R standard deviation and drawdown but did not raise Sharpe; the harness could not judge compounded equity. — [repo docs/MEMORY.md §23](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

### Inferences
- With a 1.5-ATR stop, fixed-fraction risk already sizes each coin inversely to its own volatility. A further "volatility target" only matters at the book level (total open risk, or scaling when realized strategy volatility or cross-coin correlation rises). Test that, not per-coin vol scaling again.
- Single-bet Kelly m/s^2: 1.5% at m=+0.04R, 3.4% at m=+0.09R (s=1.63). This overstates badly when bets overlap.
- Equicorrelated approximation, f = m / (s^2 (1+(k-1)rho)), with m=0.04, rho=0.6 (assumed, not measured): k=5 gives 0.44% full Kelly, k=10 gives 0.23%. Quarter Kelly is about 0.06-0.11% per trade.
- Scaling the 214R drawdown by risk per trade (compounded, same order of trades): 0.1% gives about 19%, 0.25% about 41%, 0.5% about 66%, 1% about 88%. A future drawdown can be worse than the historical one.
- Expected yearly total at 3,000 trades is 120-270R; yearly standard deviation is about 89R even if trades were independent, and larger with clustering. A losing year is plausible at the low end of the edge.
- Expected effect: size changes return and drawdown roughly together. Halving size halves both (less compounding drag). It does not create edge.
- How to test: event-time portfolio replay with mark-to-market equity, overlapping positions, fees and funding; compare constant risk against a causal book-volatility scaler matched to the same average risk; report CAGR/maxDD and worst month; block-bootstrap by week.

### Gaps
- No study found of volatility targeting or Kelly sizing on an intraday bracket strategy in crypto.
- rho between simultaneous trade outcomes is not measured for this bot.

## Should correlated same-direction positions be limited?

### Takeaway
Yes, as a risk control; this is the highest-value sizing change for ten correlated large caps. It is unlikely to raise per-trade expectancy, and the existing code guard looks mis-specified.

### Cited Findings
- Crypto correlations spike in crises; a smaller spread basket gave nearly the same diversification as a 10-coin set. — [arXiv 2304.08902](https://arxiv.org/pdf/2304.08902)
- A newer study of the 13 largest coins (2021-2025) concludes intra-crypto diversification fails on the downside (publication status unverified). — [arXiv 2606.16840 listing](https://ideas.repec.org/p/arx/papers/2606.16840.html)
- Project data: about 40 liquid alts had median rho 0.79 and effective N of 1.3. — [repo docs/MEMORY.md §60](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project code: `CorrelationGuard` (off by default in `paper_scan`) blocks a same-direction entry when correlation exceeds 0.80 over 20 bars, computed on raw close prices, not returns. — [correlation_guard.py](/home/user/Kudbee-Quant-Bot-v1.0/kudbee_quant/risk/correlation_guard.py)
- The existing net-exposure guard is per coin (2% gross), not book-wide. — [repo docs/MEMORY.md §14](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- A cap on simultaneous same-direction trades (2/3/5) is already coded in a study script; it replays the live journal and reports total R and max drawdown. A "4+ coins at once" entry filter failed on fresh history. — [journal_edge_study.py](/home/user/Kudbee-Quant-Bot-v1.0/scripts/journal_edge_study.py), [repo docs/MEMORY.md §99](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

### Inferences
- Price-level correlation over 20 bars is unstable and can be high or low for trending series regardless of return co-movement. Use 1h return correlation over a few hundred bars, or simply cap total same-direction open risk (no estimate needed).
- Effective independent bets k/(1+(k-1)rho): 10 coins at rho 0.79 is about 1.2.
- A risk budget (shrink each new position as same-side open risk grows) keeps all trades and their edge; a hard count cap drops trades and can drop the good ones.
- Expected effect: lower drawdown and worst day; lower total R at fixed per-trade size. Judge at equal volatility or equal drawdown, never on total R alone.
- How to test: pre-register 2-3 rules (cap 3, cap 5, budget 1/(1+open same-side)); multi-year replay; also compare with simply using smaller size on every trade. A cap must beat that benchmark to matter.

### Gaps
- I did not find a multi-year cap result recorded in the repo (only the script and the failed entry filter).

## Do drawdown controls or equity-curve filters help?

### Takeaway
Drawdown rules buy a smaller drawdown with expected return; equity-curve on/off filters help only if trade results are positively autocorrelated. Keep a hard kill-switch for "the edge is broken", not as an alpha source. Evidence: theory moderate, equity-filter evidence weak (blogs and simulations).

### Cited Findings
- Man Group study: drawdown-based rules can help detect managers who have lost their edge, but using them to cut risk affects both expected return and risk. — [Van Hemert et al., "Drawdowns"](https://people.duke.edu/~charvey/Research/Published_Papers/P147_Drawdowns.pdf)
- Grossman-Zhou: hold risky exposure proportional to wealth above a floor tied to the running maximum. — [Grossman and Zhou](https://www.semanticscholar.org/paper/OPTIMAL-INVESTMENT-STRATEGIES-FOR-CONTROLLING-Grossman-Zhou/386324a45f74173fc68cffcc20b99baefdf02269)
- With proportional transaction costs, following that policy can turn expected return negative at some drawdown level; a small risk floor is proposed. — [Drawdown Control with a Risk Floor](https://www.researchgate.net/publication/277607375_Drawdown_Control_with_a_Risk_Floor)
- Simulation (practitioner blog): a moving-average equity filter generally does not improve a system unless returns are positively autocorrelated and costs are low. — [R. Carver blog](https://qoppac.blogspot.de/2015/), [thread summarising it](https://www.elitetrader.com/et/threads/trading-the-equity-curve-doesnt-seem-to-work.295776)
- With independent trades, skipped trades averaged the same expectancy as taken ones; only drawdown fell (from less exposure). — [MQL5 post](https://www.mql5.com/en/blogs/post/782705)
- Project data: an "after a loss" filter failed on fresh history. — [repo docs/MEMORY.md §99](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

### Inferences
- The project's weak years (2023-24 about +0.015R) look like slow regime variation. That could give some clustering in results, so test autocorrelation of daily or weekly book R first; if absent, do not build the filter.
- Prefer: (a) continuous de-risking with a floor (for example half size beyond a pre-set drawdown), (b) a pre-registered halt threshold set from the bootstrap distribution of max drawdown, so normal 200R-type drawdowns do not trigger it.
- How to test: compare any filter with the same average exposure applied constantly, and with random on/off blocks of the same duration (placebo). Include the restart rule; shadow-trade while off.

### Gaps
- No peer-reviewed test of equity-curve filters on intraday crypto systems found.

## Universe selection and number of coins

### Takeaway
More large-cap coins add trades but few independent bets; the project's own test rejected widening to 40. Evidence against long-tail expansion on this strategy is moderately strong (own data); published support for broad universes is for daily trend-following, not this setup.

### Cited Findings
- Top-40 expansion rejected: tail out-of-sample +0.037R but profitable on only 3% of 30 assets, median out-of-sample Sharpe -2.60, effective N 1.3; blip from one rally. — [repo docs/MEMORY.md §60](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Ten never-tested coins gave about +0.042R net on the same rules. — [repo docs/MEMORY.md §107](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Daily trend-following on a top-20-by-liquidity rotating, survivorship-free universe is reported at Sharpe above 1.5 and about 10.8% annual alpha vs bitcoin, net of fees (working paper). — [Zarattini, Pagani, Barbon](https://abarbon.com/papers/catching-crypto-trends)
- The same authors stress that common crypto datasets overweight surviving tokens. — [Concretum](https://concretumgroup.com/building-a-survivorship-bias-free-crypto-dataset-with-coinmarketcap-api/)
- A 2025 paper ties crypto momentum (daily/weekly) to large-cap coins. — [Springer](https://link.springer.com/article/10.1007/s11408-025-00474-9)

### Inferences
- The gap between the live ten (+0.095R on fresh history, §99) and unseen coins (+0.042R) suggests the low end of +0.04 to +0.09R is the safer planning number.
- Choosing coins by their past strategy results is a multiple-testing trap. If changing the list, use a causal liquidity rule (trailing volume, listed age, point-in-time membership) including delisted coins.
- Expected effect of 10 to 20 coins: roughly double the trades and fee load, small gain in effective N, probably lower average edge. Not recommended without a forward paper book.

### Gaps
- No study found on optimal coin count for intraday crypto strategies.

## Timeframe diversification

### Takeaway
Diversifying across horizons is well supported for slow trend-following; for this bot, shorter frames are fee-poisoned and a slower frame is untested as a diversifier. Evidence for this use: weak.

### Cited Findings
- Time-series momentum was consistently profitable over a century across 67 markets (monthly data). — [AQR](https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing)
- Recent work: adding more trend horizons does not always improve diversification; some are redundant. — [arXiv 2510.23150](https://arxiv.org/pdf/2510.23150v1)
- Project data: 1h +0.1265R; 15m about breakeven (+0.0014R, not significant); 5m loses with any execution. — [repo docs/MEMORY.md §42](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

- Workflow comment records earlier live paper results by timeframe as net negative for 15m, 2h and 4h (-0.36, -0.38, -0.55R), from a short period on a top-100 universe. — [paper-trade-confluence.yml](/home/user/Kudbee-Quant-Bot-v1.0/.github/workflows/paper-trade-confluence.yml)

### Inferences
- A 4h sleeve has a wider ATR stop, so the same fee is a smaller fraction of R (roughly half if 4h ATR is about twice 1h ATR). Its trades will overlap the 1h trades in direction, so measure the correlation of daily R between sleeves before counting it as diversification.
- Test: identical rules, no retuning, causal bars; accept only if the combined book improves return/maxDD at equal risk in each of the 2019-22, 2023-24 and 2024-26 windows.
- Do not add 15m or 5m.

### Gaps
- No multi-year 4h result for the current rules was located in the sections read.

## Exit rules (trailing, time stops, partial profit, target)

### Takeaway
The project's own tests say trailing stops, shorter time exits and partial-profit/breakeven management did not help; theory says stops add value only with momentum or regime persistence. The live workflow has already dropped the partial/breakeven rule, so no exit change is recommended now.

### Cited Findings
- Stop-loss rules reduce expected return under a random walk; can add value under momentum or regime switching. — [Kaminski and Lo](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Stop-loss rules improved weekly/daily-style momentum portfolios in 147 coins, 2015-2022 (a different strategy from a 1h bracket). — [Sadaqat and Butt 2023](https://ideas.repec.org/a/eee/beexfi/v39y2023ics2214635023000473.html)
- Chandelier trailing: no multiple passed significance (best p=0.293); the 1-ATR version cut short 82% of former 3R winners. Recorded as a settled negative. — [repo docs/MEMORY.md §72](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Time exit: 12h -0.104R and 18h -0.024R vs 24h; 36-48h +0.040R but p=0.34; 24h kept. — [repo docs/MEMORY.md §68](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Management geometry (paired, n=3,730): ride-to-3R -0.007R, bank-half plus breakeven (live at that date) -0.055R; difference +0.048R (bootstrap p 0.000); 112 live trades agreed in sign. — [repo docs/MEMORY.md §73](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- The live scan has since been reverted to ride-to-3R with no partial and no breakeven slide (2026-07-01). — [paper-trade-confluence.yml](/home/user/Kudbee-Quant-Bot-v1.0/.github/workflows/paper-trade-confluence.yml)
- Moving the runner stop to TP1 lost on all six coins. — [repo docs/MEMORY.md §82](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- 4R target failed its pre-set test (p=0.13); 3R stays. — [repo docs/MEMORY.md §107](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Lead, unproven: no 3R cap with 72h exit gave +551R more over two windows (p=0.045, noticed after the fact), 22% win rate, bigger drawdowns in two of three windows; a paper test book is running. — [repo docs/MEMORY.md §99-100](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

### Inferences
- Trailing stops and partials trade away the right tail that pays for a low win rate. Higher win rate is not evidence of improvement.
- §72/§73 absolute levels (around zero) disagree with §99 (+0.095R); the repo records the gap as unreconciled. Trust paired differences more than levels.
- Exit changes alter holding time and overlap, so judge them in a portfolio replay with exposure limits, not by per-trade mean alone.
- Next step: keep the 3R/24h live rules and let the pre-registered `_run` book accumulate.

### Gaps
- No reliable external study of partial profit-taking on trend or bracket strategies found.

## Reducing trading costs (maker orders, adverse selection, Binance fees)

### Takeaway
Cost is the most certain lever: every saved basis point is added expectancy. But maker fills are adversely selected, and the backtest's touch-to-fill rule overstates them.

### Cited Findings
- Binance USD-M regular tier: 0.02% maker, 0.05% taker (secondary sources agree; official rate table not retrieved). — [feerevo](https://feerevo.com/en/articles/binance-futures-trading-fee-usdm-usdc/), [Binance FAQ](https://www.binance.com/support/faq/360033544231)
- Paying USD-M futures fees in BNB gives 10% off; BNB must be in the futures wallet. — [Binance FAQ](https://www.binance.com/en/support/faq/detail/98488a516eb84e3eb34605683dffd554)
- From 30 December 2026, 08:00 UTC: zero maker fee and discounted taker (regular users 0.04%) on TradFi perpetuals only; reported, not yet in effect; no reported change to crypto perpetual rates. — [TokenPost](https://www.tokenpost.com/news/business/81729), [Longbridge](https://longbridge.com/en/news/309662805)
- Albers et al., live experiment on Binance BTC perpetual: maker fill likelihood and post-fill return are negatively correlated; orders tend to fill when price is about to move against them; reported expected return about -0.8 bp, -0.3 bp net of rebate. — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5074873), [arXiv 2502.18625](https://arxiv.org/abs/2502.18625)
- Non-peer-reviewed markout study, BTCUSDT perp: pessimistic fill rule median -0.73 bp; touch-based rule slightly positive. Fill assumption flips the sign. — [GitHub](https://github.com/phittayanan/btc-perp-markout)
- Project data: 0.25-ATR maker retrace beat market entry on every timeframe (1h +0.1265R vs +0.055R); the 14-15% unfilled signals would have been strong winners (+1.22R, upward biased). — [repo docs/MEMORY.md §42](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project data: paper maker-entry fill rate 86.6%; paper fills do not guarantee exchange fills. — [repo docs/MEMORY.md §47](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project code: a limit counts as filled when `low <= limit` (long) or `high >= limit` (short), i.e. on a touch. — [bracket.py](/home/user/Kudbee-Quant-Bot-v1.0/kudbee_quant/backtest/bracket.py)
- Project data: measured taker 0.045% per side was on BTCC, the basis for the 0.09% round trip. — [repo validated_defaults.py](/home/user/Kudbee-Quant-Bot-v1.0/kudbee_quant/config/validated_defaults.py)

### Inferences
- Cost in R = round-trip fraction / stop distance fraction. At a 1% stop, 0.09% is 0.09R, as large as the edge; at 1.5% it is 0.06R.
- On Binance regular tier: taker both sides 0.10%; maker entry plus taker exit 0.07% (0.063% with BNB); maker both 0.04% (0.036%). Stops and time exits normally take liquidity; a resting target can be maker.
- Moving from 0.09% to 0.07% saves 0.02%, about 0.013-0.02R per trade at 1-1.5% stops, or about 40-60R a year at 3,000 trades. Effect on drawdown is small but favourable.
- Venue fees differ, so model per leg for the venue actually used (maker entry, maker target, taker stop and time exit) instead of one flat number.
- Queue-level studies are about top-of-book quoting over seconds; a limit resting 0.25 ATR away for hours is a different case. The direction of the warning applies (you fill when price comes through you), the basis-point figures do not transfer.
- Honest test: (1) re-run requiring price to trade through the limit by 1, 3 and 5 bp (and for targets too); (2) if the edge survives, small real or testnet orders logging fill/no-fill, time to fill, markouts, and signal-to-fill slippage, including unfilled signals' outcomes. Testnet fills are not realistic evidence of queue position.
- Perpetual funding should be added to the replay: holds of up to 24h can cross funding times. Not researched here.

### Gaps
- Official current Binance fee table and BNB rules for December 2026 not confirmed.
- No adverse-selection measurement found for hour-scale resting pullback orders.

## How to test all of this honestly

### Takeaway
Pre-register few variants, compare paired on the same signals in a portfolio-level replay, bootstrap by time blocks, count all trials, and confirm on untouched data or forward paper.

### Cited Findings
- Deflated Sharpe ratio corrects for selection across multiple trials and non-normal returns. — [Bailey and López de Prado](https://papers.ssrn.com/abstract=2460551)
- Probability of backtest overfitting can be estimated with combinatorially symmetric cross-validation. — [Bailey et al.](https://papers.ssrn.com/abstract=2326253)
- Project experience: an apparent effect found after looking reversed on holdout; live journal alone would need about 7,600 trades to see a +0.10R edge. — [repo docs/MEMORY.md §106, §99](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)
- Project data: 32 logged candidates, 4 naive winners, 0 survived false-discovery correction. — [repo docs/MEMORY.md §18](/home/user/Kudbee-Quant-Bot-v1.0/docs/MEMORY.md)

### Inferences
- Unpaired detection of a 0.04R difference (s=1.63, 80% power) needs about 13,000 trades; 0.02R about 52,000. Paired comparisons on identical entries need far fewer; use them.
- Resample by day or week, not by trade, because simultaneous trades are correlated.
- Metrics: CAGR at matched max drawdown, max drawdown distribution, worst month, total R; by window and by coin. Report cost sensitivity at 0.07, 0.09 and 0.12%.
- Fix first: fill model (trade-through, fill-candle stops, funding). Every other result depends on it.
- Suggested priority: (1) honest fill and cost model; (2) book-level same-direction risk cap or budget and smaller size; (3) keep current exits; (4) maker target orders, BNB discount; (5) forward `_run` book; (6) 4h sleeve study. Skip: trailing stops, shorter time exits, universe widening, equity-curve filter without autocorrelation evidence.

### Gaps
- No source found on paired block-bootstrap specifically for overlapping trade books; the block choice above is a methodological judgement.
