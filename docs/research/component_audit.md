# Strategy component audit: report (2026-12-28)

Plan: [component_audit_prereg.md](component_audit_prereg.md), committed before any run. Code:
`scripts/component_audit.py`. Numbers: `component_audit/`. **Nothing in the strategy was changed.**

## Short answer
- The unchanged strategy averages **+0.011R per trade** after 0.09% (-0.027 to +0.047): not
  distinguishable from zero. It was positive in 2019-2022 (+0.073) and negative in 2023-2024 (-0.033) and
  2025-2026 (-0.047). No variant here fixes that.
- One component passed the KEEP test (**v_vwap**). Two are REDUNDANT (**v_pd**, **Monday pause**). No component is a
  REMOVE CANDIDATE. The rest, including the gap vote, the vector vote and the trend filter, are INCONCLUSIVE.
- The ten votes behave like about **4.1 independent ones**.
- **68%** of orders are created with three or more same-direction orders already open.

## Verdicts
"Change" is net R per trade without the component minus with it (negative: the component helps).

| Component | Verdict | Change, 5 net votes | Change, 4 net votes | Holm p |
|---|---|---|---|---|
| v_vwap | **KEEP** | -0.032 | -0.010 | 0.04 |
| v_pd | **REDUNDANT** | -0.003 | -0.001 | 1.00 |
| Monday pause | **REDUNDANT** | +0.001 | — | 1.00 |
| v_emastack | **INCONCLUSIVE** | -0.025 | +0.000 | 0.05 |
| v_emafast | **INCONCLUSIVE** | -0.021 | -0.001 | 0.81 |
| v_cloud | **INCONCLUSIVE** | -0.021 | -0.002 | 0.68 |
| v_pivot | **INCONCLUSIVE** | -0.023 | -0.005 | 0.37 |
| v_dopen | **INCONCLUSIVE** | -0.012 | +0.000 | 1.00 |
| v_sweep | **INCONCLUSIVE** | -0.003 | -0.007 | 1.00 |
| v_vector | **INCONCLUSIVE** | +0.001 | -0.005 | 1.00 |
| v_fvg | **INCONCLUSIVE** | -0.008 | +0.000 | 1.00 |
| Trend filter | **INCONCLUSIVE** | -0.016 | — | 1.00 |
| Friday pause | **INCONCLUSIVE** | +0.003 | — | 1.00 |

- KEEP means better than removing it, **not** that the strategy makes money.
- v_pd is REDUNDANT by the preregistered rule (interval within ±0.02R and correlation of 0.6 or more): it is a
  mean-reversion vote that mostly cancels a trend vote. Removing it still changes many orders.
- News pause, owner pause, per-coin risk cap and human bias could not be tested: they never acted or cannot bind.

## A01-A09: every run
| Run | Trades/wk | Net R per trade (95%) | At 0.14% / 0.25% | PF | Max DD (R) | Losses in a row | 2019-22 / 23-24 / 25-26 | Change vs baseline (95%) | Holm p | Better in coins · years | Orders missed / added (their net R) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A01 baseline | 55.2 | +0.011 (-0.027 to +0.047) | -0.024 / -0.101 | 1.017 | 760 | 53 | +0.073 / -0.033 / -0.047 | — | — | — | — |
| A02 no v_fvg (5 of 9) | 55.4 | +0.003 (-0.034 to +0.041) | -0.031 / -0.108 | 1.005 | 851 | 39 | +0.059 / -0.038 / -0.046 | -0.008 (-0.019 to +0.003) | 1.00 | 4/10 · 1/8 | 8469 (+0.013) / 8511 (-0.009) |
| A02 no v_fvg (4 of 9) | 62.7 | +0.011 (-0.024 to +0.046) | -0.024 / -0.100 | 1.018 | 796 | 44 | +0.070 / -0.037 / -0.035 | +0.000 (-0.012 to +0.013) | 1.00 | 4/10 · 3/8 | 9961 (+0.018) / 13331 (+0.017) |
| A06 no v_vector (5 of 9) | 52.0 | +0.013 (-0.026 to +0.051) | -0.022 / -0.098 | 1.019 | 687 | 58 | +0.075 / -0.042 / -0.036 | +0.001 (-0.007 to +0.010) | 1.00 | 6/10 · 5/8 | 5856 (-0.005) / 4406 (-0.002) |
| A06 no v_vector (4 of 9) | 63.1 | +0.006 (-0.029 to +0.040) | -0.029 / -0.105 | 1.009 | 858 | 54 | +0.060 / -0.048 / -0.031 | -0.005 (-0.018 to +0.007) | 1.00 | 3/10 · 3/8 | 10983 (+0.008) / 14580 (-0.002) |
| A07 no v_emastack (5 of 9) | 44.9 | -0.013 (-0.054 to +0.027) | -0.048 / -0.126 | 0.980 | 904 | 44 | +0.052 / -0.074 / -0.060 | -0.025 (-0.040 to -0.009) | 0.05 | 1/10 · 1/8 | 13840 (+0.022) / 9127 (-0.027) |
| A07 no v_emastack (4 of 9) | 58.0 | +0.011 (-0.025 to +0.047) | -0.024 / -0.101 | 1.017 | 706 | 40 | +0.064 / -0.027 / -0.037 | +0.000 (-0.007 to +0.007) | 1.00 | 4/10 · 5/8 | 2913 (-0.007) / 4196 (-0.001) |
| A07 no v_emafast (5 of 9) | 45.8 | -0.010 (-0.050 to +0.030) | -0.046 / -0.124 | 0.984 | 995 | 35 | +0.058 / -0.080 / -0.051 | -0.021 (-0.040 to -0.002) | 0.81 | 3/10 · 1/8 | 16697 (+0.008) / 12405 (-0.029) |
| A07 no v_emafast (4 of 9) | 60.8 | +0.010 (-0.026 to +0.045) | -0.026 / -0.103 | 1.015 | 835 | 39 | +0.068 / -0.034 / -0.042 | -0.001 (-0.013 to +0.010) | 1.00 | 4/10 · 3/8 | 6540 (-0.026) / 9074 (-0.020) |
| A07 no v_cloud (5 of 9) | 40.7 | -0.010 (-0.052 to +0.032) | -0.045 / -0.122 | 0.986 | 821 | 36 | +0.056 / -0.079 / -0.048 | -0.021 (-0.039 to -0.003) | 0.68 | 1/10 · 2/8 | 16386 (+0.005) / 9772 (-0.037) |
| A07 no v_cloud (4 of 9) | 57.1 | +0.009 (-0.027 to +0.045) | -0.026 / -0.103 | 1.014 | 832 | 40 | +0.070 / -0.029 / -0.052 | -0.002 (-0.008 to +0.004) | 1.00 | 3/10 · 3/8 | 1760 (-0.021) / 2612 (-0.029) |
| A07 no v_vwap (5 of 9) | 41.4 | -0.021 (-0.062 to +0.021) | -0.055 / -0.132 | 0.969 | 924 | 40 | +0.041 / -0.090 / -0.053 | -0.032 (-0.050 to -0.014) | 0.04 | 1/10 · 1/8 | 17339 (+0.005) / 11099 (-0.052) |
| A07 no v_vwap (4 of 9) | 57.3 | +0.001 (-0.035 to +0.038) | -0.034 / -0.110 | 1.001 | 853 | 55 | +0.055 / -0.040 / -0.048 | -0.010 (-0.016 to -0.004) | 0.03 | 3/10 · 1/8 | 2664 (-0.014) / 3653 (-0.081) |
| A07 no v_dopen (5 of 9) | 42.6 | -0.001 (-0.042 to +0.040) | -0.036 / -0.114 | 0.998 | 802 | 36 | +0.061 / -0.072 / -0.034 | -0.012 (-0.031 to +0.006) | 1.00 | 3/10 · 4/8 | 17343 (+0.004) / 11594 (-0.020) |
| A07 no v_dopen (4 of 9) | 58.6 | +0.011 (-0.025 to +0.047) | -0.024 / -0.100 | 1.017 | 801 | 51 | +0.074 / -0.042 / -0.040 | +0.000 (-0.009 to +0.009) | 1.00 | 7/10 · 3/8 | 3569 (+0.027) / 5031 (+0.022) |
| A07 no v_pivot (5 of 9) | 41.7 | -0.012 (-0.053 to +0.030) | -0.047 / -0.124 | 0.982 | 861 | 35 | +0.054 / -0.081 / -0.050 | -0.023 (-0.041 to -0.005) | 0.37 | 2/10 · 3/8 | 17175 (+0.005) / 11014 (-0.037) |
| A07 no v_pivot (4 of 9) | 57.7 | +0.006 (-0.030 to +0.042) | -0.029 / -0.106 | 1.009 | 808 | 33 | +0.063 / -0.035 / -0.046 | -0.005 (-0.012 to +0.002) | 1.00 | 3/10 · 2/8 | 3231 (+0.031) / 4381 (-0.005) |
| A07 no v_pd (5 of 9) | 60.6 | +0.008 (-0.029 to +0.045) | -0.026 / -0.103 | 1.013 | 789 | 49 | +0.066 / -0.045 / -0.033 | -0.003 (-0.016 to +0.010) | 1.00 | 6/10 · 4/8 | 12299 (+0.002) / 14678 (-0.002) |
| A07 no v_pd (4 of 9) | 65.4 | +0.010 (-0.023 to +0.045) | -0.025 / -0.101 | 1.016 | 736 | 43 | +0.065 / -0.029 / -0.043 | -0.001 (-0.015 to +0.013) | 1.00 | 5/10 · 5/8 | 12816 (+0.006) / 17395 (+0.005) |
| A07 no v_sweep (5 of 9) | 56.0 | +0.008 (-0.029 to +0.045) | -0.027 / -0.104 | 1.013 | 760 | 54 | +0.065 / -0.033 / -0.044 | -0.003 (-0.009 to +0.004) | 1.00 | 6/10 · 4/8 | 3163 (+0.037) / 3501 (+0.015) |
| A07 no v_sweep (4 of 9) | 64.2 | +0.004 (-0.031 to +0.040) | -0.031 / -0.107 | 1.006 | 900 | 58 | +0.060 / -0.048 / -0.035 | -0.007 (-0.020 to +0.006) | 1.00 | 4/10 · 1/8 | 12135 (-0.001) / 16230 (-0.010) |
| A03 fresh gaps only | 55.6 | +0.008 (-0.029 to +0.046) | -0.027 / -0.104 | 1.012 | 756 | 38 | +0.061 / -0.030 / -0.041 | -0.003 (-0.013 to +0.007) | 1.00 | 4/10 · 2/8 | 7600 (+0.006) / 7758 (-0.003) |
| A04 partly used gaps only | 55.4 | +0.001 (-0.036 to +0.038) | -0.034 / -0.111 | 1.001 | 933 | 50 | +0.063 / -0.047 / -0.054 | -0.010 (-0.020 to -0.001) | 0.88 | 3/10 · 0/8 | 7877 (+0.022) / 7924 (-0.011) |
| A05 no fully used gaps | 55.3 | +0.005 (-0.032 to +0.043) | -0.030 / -0.107 | 1.008 | 848 | 51 | +0.065 / -0.037 / -0.051 | -0.006 (-0.015 to +0.003) | 1.00 | 4/10 · 2/8 | 6881 (+0.017) / 6910 (-0.004) |
| A08 no trend filter | 72.6 | -0.005 (-0.035 to +0.026) | -0.040 / -0.118 | 0.993 | 958 | 46 | +0.043 / -0.029 / -0.059 | -0.016 (-0.033 to +0.002) | 1.00 | 2/10 · 1/8 | 4540 (-0.043) / 12346 (-0.051) |
| A08 no friday filter | 55.9 | +0.014 (-0.023 to +0.052) | -0.021 / -0.098 | 1.022 | 697 | 53 | +0.071 / -0.026 / -0.040 | +0.003 (-0.001 to +0.007) | 1.00 | 8/10 · 6/8 | 923 (+0.096) / 1229 (+0.137) |
| A08 no monday filter | 55.6 | +0.012 (-0.025 to +0.049) | -0.023 / -0.100 | 1.019 | 729 | 53 | +0.072 / -0.029 / -0.045 | +0.001 (-0.003 to +0.005) | 1.00 | 6/10 · 3/8 | 456 (-0.025) / 620 (+0.029) |

(4 of 9 runs are the normalised threshold.) Gap variants A03-A05 are all inconclusive; fresh-only, partly-used-only and
excluding fully used gaps each did slightly worse than the current vote.

## A09: duplicated and correlated votes
| Pair | Correlation | Same sign when both vote |
|---|---|---|
| v_cloud / v_pivot | +0.76 | 93% |
| v_cloud / v_pd | -0.73 | 9% |
| v_pivot / v_pd | -0.72 | 14% |
| v_emafast / v_pd | -0.67 | 17% |
| v_emastack / v_cloud | +0.65 | 100% |
| v_emastack / v_emafast | +0.63 | 91% |
| v_cloud / v_vwap | +0.61 | 85% |
| v_vwap / v_dopen | +0.60 | 80% |

v_sweep votes on 19% of candles, v_vector on 13%, v_fvg on 54%; seven
others almost always vote.

## A10-A13: where results differ (descriptions, no filter follows from them)
| Comparison | Trades (side / other) | Net R (side / other) | Difference (95%) | Holm p | Stress 0.14% diff | 2019-22 / 23-24 / 25-26 diff | Higher in coins · years |
|---|---|---|---|---|---|---|---|
| A10 longs minus shorts | 11574 / 11219 | +0.007 / +0.015 | -0.008 (-0.090 to +0.072) | 1.000 | -0.006 | -0.005 / -0.006 / -0.039 | 6/10 · 5/8 |
| A11 trending minus ranging | 9048 / 6461 | +0.024 / +0.004 | +0.020 (-0.047 to +0.085) | 1.000 | +0.027 | +0.014 / -0.012 / +0.047 | 7/10 · 5/8 |
| A12 high minus low volatility | 7685 / 7727 | +0.014 / +0.011 | +0.003 (-0.077 to +0.080) | 1.000 | +0.033 | -0.033 / -0.035 / +0.111 | 5/10 · 2/8 |
| A13 London minus rest | 4364 / 18429 | -0.000 / +0.014 | -0.014 (-0.076 to +0.046) | 1.000 | -0.016 | -0.025 / -0.017 / +0.000 | 3/10 · 3/8 |
| A13 overlap minus rest | 2814 / 19979 | -0.003 / +0.013 | -0.016 (-0.087 to +0.060) | 1.000 | -0.018 | -0.079 / +0.067 / +0.003 | 4/10 · 3/8 |
| A13 New York minus rest | 5634 / 17159 | +0.033 / +0.004 | +0.029 (-0.032 to +0.088) | 1.000 | +0.028 | +0.096 / +0.002 / -0.023 | 6/10 · 6/8 |
| A13 Asia minus rest | 9981 / 12812 | +0.008 / +0.014 | -0.006 (-0.058 to +0.048) | 1.000 | -0.003 | -0.016 / -0.021 / +0.017 | 3/10 · 3/8 |

None of these differences is distinguishable from zero.

## A14: scan delay
As preregistered (a late order fills at its limit, which is how the paper journal books it):

| Comparison | Trades (side / other) | Net R (side / other) | Difference (95%) | Holm p | Stress 0.14% diff | 2019-22 / 23-24 / 25-26 diff | Higher in coins · years |
|---|---|---|---|---|---|---|---|
| A14 delay 0 min minus 5 min | 22807 / 22448 | +0.015 / -0.001 | +0.017 (+0.011 to +0.022) | 0.008 | +0.017 | +0.023 / +0.017 / +0.005 | 10/10 · 8/8 |
| A14 delay 15 min minus 5 min | 22165 / 22448 | -0.030 / -0.001 | -0.029 (-0.034 to -0.024) | 0.008 | -0.029 | -0.032 / -0.030 / -0.024 | 0/10 · 0/8 |
| A14 delay 30 min minus 5 min | 21843 / 22448 | -0.064 / -0.001 | -0.063 (-0.071 to -0.055) | 0.008 | -0.063 | -0.067 / -0.063 / -0.055 | 0/10 · 0/8 |
| A14 delay 55 min minus 5 min | 21354 / 22448 | -0.111 / -0.001 | -0.110 (-0.120 to -0.099) | 0.008 | -0.110 | -0.109 / -0.107 / -0.112 | 0/10 · 0/8 |

**Added after seeing those results** (not preregistered, not among the 38 tests). When the price is already past the
limit as the order goes live (about 12% of orders at 5 minutes, 29% at 30, 34% at 55), a real limit order fills at the
market, which is better for the trader than the limit. With that:

| Comparison | Net R (delay / 5 min) | Difference (95%) |
|---|---|---|
| delay 0 min minus 5 min | +0.015 / +0.014 | +0.001 (-0.004 to +0.007) |
| delay 15 min minus 5 min | +0.010 / +0.014 | -0.004 (-0.009 to +0.001) |
| delay 30 min minus 5 min | +0.009 / +0.014 | -0.005 (-0.014 to +0.003) |
| delay 55 min minus 5 min | +0.001 / +0.014 | -0.013 (-0.025 to -0.002) |

So most of the delay cost in the first table comes from the booking rule, not the market. The paper record is probably
**harsher than a real resting order** would have been. Recorded core orders since 1 December were created
24 minutes after the hour at the median (3 to 59, 10th to 90th percentile, 108 orders).
The journal is unchanged; changing how it books fills is the owner's call (CROSSROADS X13).

## A15: simultaneous exposure
- Average 5.8 orders open or pending at each new order; up to 10, all ten in the same direction at times.
- Results of overlapping same-direction trades correlate 0.31: ten such positions are roughly
  **2.6 independent bets**, so 1% risk each is far more than 1% of exposure.

| Comparison | Trades (side / other) | Net R (side / other) | Difference (95%) | Holm p | Stress 0.14% diff | 2019-22 / 23-24 / 25-26 diff | Higher in coins · years |
|---|---|---|---|---|---|---|---|
| A15 3+ same direction open minus fewer | 15495 / 7298 | -0.001 / +0.036 | -0.037 (-0.089 to +0.016) | 1.000 | -0.035 | -0.089 / -0.036 / +0.086 | 4/10 · 2/8 |

## A10-A15: the other required measures, each side on its own
| Comparison | Side | Trades/wk | Net R | PF | Max DD (R) | Losses in a row |
|---|---|---|---|---|---|---|
| A10 longs minus shorts | first | 28.1 | +0.007 | 1.011 | 502 | 33 |
| A10 longs minus shorts | other | 27.2 | +0.015 | 1.024 | 371 | 47 |
| A11 trending minus ranging | first | 21.9 | +0.024 | 1.037 | 244 | 28 |
| A11 trending minus ranging | other | 15.7 | +0.004 | 1.007 | 296 | 31 |
| A12 high minus low volatility | first | 18.6 | +0.014 | 1.023 | 303 | 30 |
| A12 high minus low volatility | other | 18.7 | +0.011 | 1.016 | 336 | 35 |
| A13 London minus rest | first | 10.6 | -0.000 | 1.000 | 201 | 29 |
| A13 London minus rest | other | 44.7 | +0.014 | 1.021 | 589 | 38 |
| A13 overlap minus rest | first | 6.8 | -0.003 | 0.996 | 85 | 24 |
| A13 overlap minus rest | other | 48.4 | +0.013 | 1.020 | 700 | 48 |
| A13 New York minus rest | first | 13.7 | +0.033 | 1.050 | 228 | 47 |
| A13 New York minus rest | other | 41.6 | +0.004 | 1.006 | 576 | 42 |
| A13 Asia minus rest | first | 24.2 | +0.008 | 1.012 | 349 | 34 |
| A13 Asia minus rest | other | 31.1 | +0.014 | 1.021 | 422 | 36 |
| A14 delay 0 min minus 5 min | first | 55.3 | +0.015 | 1.024 | 724 | 53 |
| A14 delay 0 min minus 5 min | other | 54.4 | -0.001 | 0.998 | 868 | 53 |
| A14 delay 15 min minus 5 min | first | 53.7 | -0.030 | 0.954 | 1212 | 62 |
| A14 delay 15 min minus 5 min | other | 54.4 | -0.001 | 0.998 | 868 | 53 |
| A14 delay 30 min minus 5 min | first | 52.9 | -0.064 | 0.905 | 1646 | 62 |
| A14 delay 30 min minus 5 min | other | 54.4 | -0.001 | 0.998 | 868 | 53 |
| A14 delay 55 min minus 5 min | first | 51.8 | -0.111 | 0.839 | 2440 | 54 |
| A14 delay 55 min minus 5 min | other | 54.4 | -0.001 | 0.998 | 868 | 53 |
| A15 3+ same direction open minus fewer | first | 37.6 | -0.001 | 0.999 | 569 | 40 |
| A15 3+ same direction open minus fewer | other | 17.7 | +0.036 | 1.057 | 236 | 22 |

A side with fewer trades has a smaller drawdown for that reason alone.

## How far to trust this
- **No period here is untouched.** 2023-2026 had been seen in earlier work, so "out of sample" means later periods,
  not unseen ones. The untouched window starts 2026-12-29 00:00 UTC and is evaluated once, not before 2027-06-29.
- Signals matched the live 600-candle pipeline on 2,000 random coin-hours with no difference.
- Results are on hourly candles (A14 on 5-minute), ten coins that were chosen knowing they survived, no funding,
  spread or slippage beyond the cost levels shown.
- The drawdown column adds every trade's R in exit order; it is not an account balance.
- v_vwap's corrected p is 0.04; with 200,000 resamples and three seeds it stayed between 0.02 and 0.03.
