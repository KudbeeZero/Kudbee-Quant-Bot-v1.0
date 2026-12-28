# Volume-universe backtest, first run (2026-12-28, commit 46dee2d). SUPERSEDED, kept as recorded.

Fill window 6h, 24h counted from the fill, unfilled orders ignored, no blocked windows. See MEMORY §122 and §124.

```
592 coins in the pool, 564 with enough history

2022-09 to 2024-05
group         trades  coins  total R    avg R  R/maxDD  avg R, wider spreads
fixed ten       5785     10     +128  +0.0221     0.60               +0.0221   | our ten +0.0221, others +nan
top10          13422    385     -835  -0.0622    -0.97               -0.0878   | our ten +0.0169, others -0.0948
               avg R minus fixed ten -0.0844, 95% -0.1321 to -0.0335
top20          24354    402    -1432  -0.0588    -0.99               -0.0918   | our ten +0.0140, others -0.0776
               avg R minus fixed ten -0.0809, 95% -0.1280 to -0.0314
top40          42166    407    -1465  -0.0347    -0.99               -0.0753   | our ten +0.0150, others -0.0425
               avg R minus fixed ten -0.0569, 95% -0.1040 to -0.0078
relvol10       12076    386     -410  -0.0339    -0.79               -0.0624   | our ten -0.0210, others -0.0359
               avg R minus fixed ten -0.0561, 95% -0.1160 to +0.0062
volatile10      7198    381     -308  -0.0428    -0.89               -0.0641   | our ten +0.0860, others -0.0454
               avg R minus fixed ten -0.0650, 95% -0.1421 to +0.0100
hybrid         15293    385     -774  -0.0506    -0.91               -0.0730   | our ten +0.0221, others -0.0948
               avg R minus fixed ten -0.0727, 95% -0.1120 to -0.0315
steady10        5724     39      +37  +0.0064     0.21               -0.0154   | our ten +0.0071, others +0.0052
               avg R minus fixed ten -0.0157, 95% -0.0464 to +0.0164

2024-06 to 2026-12
group         trades  coins  total R    avg R  R/maxDD  avg R, wider spreads
fixed ten       8479     10     +532  +0.0627     3.76               +0.0627   | our ten +0.0627, others +nan
top10          16082    490     -419  -0.0261    -0.61               -0.0521   | our ten +0.0566, others -0.0711
               avg R minus fixed ten -0.0888, 95% -0.1323 to -0.0458
top20          31648    522     -870  -0.0275    -0.70               -0.0598   | our ten +0.0498, others -0.0505
               avg R minus fixed ten -0.0902, 95% -0.1350 to -0.0460
top40          57423    525    -1007  -0.0175    -0.59               -0.0556   | our ten +0.0588, others -0.0302
               avg R minus fixed ten -0.0803, 95% -0.1261 to -0.0350
relvol10       17192    495     -346  -0.0201    -0.64               -0.0485   | our ten +0.0597, others -0.0349
               avg R minus fixed ten -0.0828, 95% -0.1381 to -0.0283
volatile10     10152    493     -563  -0.0555    -0.90               -0.0761   | our ten -0.0023, others -0.0561
               avg R minus fixed ten -0.1182, 95% -0.1920 to -0.0467
hybrid         18888    490     -209  -0.0111    -0.38               -0.0332   | our ten +0.0627, others -0.0711
               avg R minus fixed ten -0.0738, 95% -0.1089 to -0.0389
steady10        8329     39     +658  +0.0790     5.34               +0.0586   | our ten +0.0718, others +0.0916
               avg R minus fixed ten +0.0163, 95% -0.0122 to +0.0443

relvol10     better in both [False, False], significant False (p 0.9978), with wider spreads [False, False] -> FAIL
volatile10   better in both [False, False], significant False (p 0.9990), with wider spreads [False, False] -> FAIL
top10        better in both [False, False], significant False (p 1.0000), with wider spreads [False, False] -> FAIL
top20        better in both [False, False], significant False (p 1.0000), with wider spreads [False, False] -> FAIL
top40        better in both [False, False], significant False (p 1.0000), with wider spreads [False, False] -> FAIL
hybrid       better in both [False, False], significant False (p 1.0000), with wider spreads [False, False] -> FAIL
```
