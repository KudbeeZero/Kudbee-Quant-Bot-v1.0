# Vector Recovery Lab, Round 1 results (V01 to V05), 2026-12-28

Preregistered in `../VECTOR_RECOVERY_RESEARCH_PLAN.md` and committed before the first run.
`scripts/vector_recovery_round1.py`, ten coins, 1h, 4h and 1d, 2019 to 2026. Research only; nothing live changed.

## The answer to the main question

**Once price has recovered 50% of a vector body, how often does it go on to 75%, and from 75% to 100%?**
Very often, but no more often than for an ordinary candle of the same size.

| Within 48 candles | 1h vector | 1h ordinary | 4h vector | 4h ordinary |
|---|---|---|---|---|
| 50% → 75% | 95.9% | 96.6% | 96.0% | 96.6% |
| 75% → 100% | 96.1% | 96.6% | 96.3% | 96.8% |

On 1h and 4h, vector bodies are slightly **less** likely to be recovered further than matched ordinary bodies.
A high percentage on its own is not an edge: nearly every small price zone gets crossed within 48 candles.

## Verdicts

- **V01 to V04 (trade the rejection at 25/50/75/100%):** no advantage on any timeframe. Ten of twelve rejected, two
  (1d, 50% and 100%) inconclusive. Every version loses after fees.
- **V05 (progression):** rejected on 1h and 4h, and for the two deeper steps on 1d. One test passed the rule: 1d,
  25% → 50% (+2.2 points, 584 cases). It is a weak lead: it is one of nine, 1d cells are thin so only a minority of
  daily vectors could be compared, and the matching trade (V01, 1d) does not make money. Not proposed for trading.

## Limits

- share of vectors with at least 5 ordinary candles in their cell (the rest cannot be compared): 1h 100%, 4h 86%, 1d 17%. On 1d this is a selected subset.
- Candles only: no spread or slippage, which would make the trades worse.
- A stop inside the fill candle counts and a target inside it does not, so gross results start below zero for
  vectors and controls alike; read the difference column for the signal.
- Drawdown is over all coins' trades in time order, ignoring position limits.
- 5m and 15m, wick zones and Rounds 2 to 4 are not done. Nothing is stored or shown live yet.

## Full output

```
144383 vector candles, 563668 ordinary candles with a body
share of vectors with at least 5 ordinary candles in their cell (the rest cannot be compared): 1h 100%, 4h 86%, 1d 17%

Share of bodies reaching each level within 48 candles, and median candles to get there
  1h vector                  25%:  96.0% (1)  50%:  91.8% (1)  75%:  87.6% (2)  100%:  83.6% (2)
  1h ordinary (unmatched)    25%:  98.1% (1)  50%:  96.2% (1)  75%:  94.1% (1)  100%:  92.1% (1)
  4h vector                  25%:  95.8% (1)  50%:  91.1% (1)  75%:  86.8% (2)  100%:  82.5% (3)
  4h ordinary (unmatched)    25%:  98.1% (1)  50%:  96.1% (1)  75%:  94.0% (1)  100%:  91.9% (1)
  1d vector                  25%:  94.3% (1)  50%:  89.1% (1)  75%:  83.8% (2)  100%:  78.7% (3)
  1d ordinary (unmatched)    25%:  97.9% (1)  50%:  95.5% (1)  75%:  93.2% (1)  100%:  90.9% (1)

V05 progression: chance of the next level, vector against matched ordinary candles
  step    tf         n  vector  control    diff        95% interval  Holm p  dev / val / oos         verdict
  25->50  1h    107445   95.9%    96.7%  -0.85%    -1.03% to -0.67%   1.000  -0.89% / -0.89% / -0.73%REJECTED
  50->75  1h    102684   95.9%    96.6%  -0.72%    -0.88% to -0.56%   1.000  -0.81% / -0.66% / -0.64%REJECTED
  75->100 1h     97964   96.1%    96.6%  -0.52%    -0.68% to -0.36%   1.000  -0.59% / -0.53% / -0.39%REJECTED
  25->50  4h     22918   95.7%    96.5%  -0.80%    -1.27% to -0.36%   1.000  -1.14% / -0.48% / -0.60%REJECTED
  50->75  4h     21605   96.0%    96.6%  -0.60%    -1.01% to -0.22%   1.000  -1.38% / -0.59% / +0.58%REJECTED
  75->100 4h     20245   96.3%    96.8%  -0.45%    -0.80% to -0.11%   1.000  -0.49% / -0.53% / -0.31%REJECTED
  25->50  1d       584   97.1%    94.9%  +2.23%    +0.86% to +3.53%   0.022  +0.96% / +5.05% / +1.56%CANDIDATE
  50->75  1d       501   96.6%    96.3%  +0.33%    -1.36% to +1.88%   1.000  +1.22% / -0.44% / -0.86%REJECTED
  75->100 1d       434   97.5%    97.4%  +0.06%    -1.99% to +1.83%   1.000  -0.86% / -0.92% / +3.17%REJECTED

V01-V04 rejection, 1 ATR stop and target, net of 0.09% (R per trade)
  test     tf    trades     net  control    diff      95% interval  Holm p  oos net   verdict
  V01 25%  1h    107445  -0.127   -0.123  -0.005   -0.013 to +0.003   1.000  -0.157   REJECTED
  V02 50%  1h    102684  -0.125   -0.115  -0.010   -0.018 to -0.002   1.000  -0.163   REJECTED
  V03 75%  1h     97964  -0.132   -0.126  -0.006   -0.015 to +0.003   1.000  -0.169   REJECTED
  V04 100% 1h     93384  -0.137   -0.132  -0.005   -0.014 to +0.004   1.000  -0.172   REJECTED
  V01 25%  4h     22918  -0.068   -0.061  -0.007   -0.028 to +0.015   1.000  -0.124   REJECTED
  V02 50%  4h     21605  -0.074   -0.063  -0.011   -0.031 to +0.009   1.000  -0.128   REJECTED
  V03 75%  4h     20245  -0.093   -0.074  -0.019   -0.038 to +0.000   1.000  -0.136   REJECTED
  V04 100% 4h     19101  -0.098   -0.086  -0.012   -0.031 to +0.007   1.000  -0.155   REJECTED
  V01 25%  1d       584  -0.068   +0.035  -0.102   -0.201 to +0.000   1.000  +0.002   REJECTED
  V02 50%  1d       501  -0.058   -0.001  -0.057   -0.170 to +0.052   1.000  -0.015   INCONCLUSIVE
  V03 75%  1d       434  -0.122   -0.050  -0.073   -0.190 to +0.048   1.000  -0.212   REJECTED
  V04 100% 1d       394  -0.123   -0.082  -0.041   -0.163 to +0.083   1.000  -0.196   INCONCLUSIVE

Detail for vector trades (all periods): win rate, profit factor, max drawdown R, mean MFE and MAE in ATR,
net R at 0% / 0.09% / 0.20% fee
  1h  25%  win 48.5%  PF 0.77  maxDD   13786  MFE 0.59  MAE -1.01  -0.029 / -0.128 / -0.248
  1h  50%  win 48.7%  PF 0.78  maxDD   12893  MFE 0.60  MAE -1.03  -0.026 / -0.125 / -0.245
  1h  75%  win 48.4%  PF 0.77  maxDD   12962  MFE 0.60  MAE -1.05  -0.032 / -0.131 / -0.252
  1h 100%  win 48.1%  PF 0.76  maxDD   12930  MFE 0.60  MAE -1.07  -0.038 / -0.137 / -0.259
  4h  25%  win 49.1%  PF 0.88  maxDD    1743  MFE 0.60  MAE -1.00  -0.019 / -0.065 / -0.122
  4h  50%  win 48.7%  PF 0.87  maxDD    1839  MFE 0.60  MAE -1.03  -0.026 / -0.072 / -0.129
  4h  75%  win 47.7%  PF 0.83  maxDD    2238  MFE 0.59  MAE -1.06  -0.046 / -0.093 / -0.150
  4h 100%  win 47.4%  PF 0.82  maxDD    2266  MFE 0.59  MAE -1.08  -0.052 / -0.098 / -0.156
  1d  25%  win 48.6%  PF 0.91  maxDD     195  MFE 0.59  MAE -1.00  -0.028 / -0.045 / -0.065
  1d  50%  win 49.1%  PF 0.94  maxDD     150  MFE 0.60  MAE -1.02  -0.017 / -0.033 / -0.053
  1d  75%  win 49.2%  PF 0.94  maxDD     141  MFE 0.60  MAE -1.05  -0.016 / -0.032 / -0.052
  1d 100%  win 47.5%  PF 0.88  maxDD     237  MFE 0.58  MAE -1.11  -0.050 / -0.066 / -0.086

By colour, 50->75 and 75->100 against control (descriptive, not tested)
  1h bull_climax   50->75: -0.80%  75->100: -0.89%
  1h bear_climax   50->75: -1.12%  75->100: -0.67%
  1h bull_rising   50->75: -0.02%  75->100: -0.00%
  1h bear_rising   50->75: -0.34%  75->100: +0.07%
  4h bull_climax   50->75: -0.69%  75->100: -0.90%
  4h bear_climax   50->75: -1.00%  75->100: -0.74%
  4h bull_rising   50->75: +0.10%  75->100: +0.05%
  4h bear_rising   50->75: -0.37%  75->100: +0.42%
  1d bull_climax   50->75: -1.28%  75->100: +0.55%
  1d bear_climax   50->75: -0.76%  75->100: -0.68%
  1d bull_rising   50->75: +3.35%  75->100: +1.34%
  1d bear_rising   50->75: +1.95%  75->100: -0.62%
```
