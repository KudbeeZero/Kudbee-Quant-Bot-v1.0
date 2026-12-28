# Volume-universe backtest under the live execution rules (2026-12-28, MEMORY §124)

Replaces the first run (adaptive_universe_v1_2026-12-28.md, kept). Same coins, periods and pass rule.

```
592 coins in the pool, 564 with enough history

2022-09 to 2024-05
group         trades  coins  total R    avg R  R/maxDD  avg R, wider spreads
fixed ten       5415     10     -262  -0.0483    -0.84               -0.0483   | our ten -0.0483, others +nan
top10          12533    383    -1370  -0.1093    -1.00               -0.1350   | our ten -0.0602, others -0.1295
               avg R minus fixed ten -0.0610, 95% -0.1082 to -0.0128
top20          22800    401    -2242  -0.0983    -1.00               -0.1316   | our ten -0.0466, others -0.1115
               avg R minus fixed ten -0.0500, 95% -0.0973 to -0.0016
top40          39641    407    -3144  -0.0793    -0.99               -0.1201   | our ten -0.0545, others -0.0831
               avg R minus fixed ten -0.0310, 95% -0.0769 to +0.0146
relvol10       11325    384     -919  -0.0812    -0.96               -0.1097   | our ten -0.0930, others -0.0794
               avg R minus fixed ten -0.0328, 95% -0.0945 to +0.0286
volatile10      6744    379     -582  -0.0864    -0.98               -0.1077   | our ten +0.0351, others -0.0888
               avg R minus fixed ten -0.0381, 95% -0.1132 to +0.0348
hybrid         14293    383    -1412  -0.0988    -1.00               -0.1213   | our ten -0.0483, others -0.1295
               avg R minus fixed ten -0.0505, 95% -0.0894 to -0.0111
steady10        5382     39     -314  -0.0583    -0.95               -0.0803   | our ten -0.0580, others -0.0588
               avg R minus fixed ten -0.0100, 95% -0.0404 to +0.0201

2024-06 to 2026-12
group         trades  coins  total R    avg R  R/maxDD  avg R, wider spreads
fixed ten       7921     10      -84  -0.0106    -0.25               -0.0106   | our ten -0.0106, others +nan
top10          15028    489    -1104  -0.0735    -0.93               -0.0996   | our ten -0.0132, others -0.1060
               avg R minus fixed ten -0.0629, 95% -0.1052 to -0.0221
top20          29661    521    -2268  -0.0765    -0.95               -0.1092   | our ten -0.0216, others -0.0926
               avg R minus fixed ten -0.0659, 95% -0.1078 to -0.0246
top40          53859    525    -3451  -0.0641    -0.93               -0.1026   | our ten -0.0125, others -0.0726
               avg R minus fixed ten -0.0535, 95% -0.0984 to -0.0100
relvol10       16058    496    -1078  -0.0671    -0.96               -0.0958   | our ten +0.0086, others -0.0807
               avg R minus fixed ten -0.0566, 95% -0.1097 to -0.0036
volatile10      9461    492     -945  -0.0998    -0.97               -0.1205   | our ten -0.0263, others -0.1006
               avg R minus fixed ten -0.0893, 95% -0.1554 to -0.0245
hybrid         17685    489    -1118  -0.0632    -0.93               -0.0855   | our ten -0.0106, others -0.1060
               avg R minus fixed ten -0.0527, 95% -0.0870 to -0.0192
steady10        7767     39      +64  +0.0082     0.36               -0.0126   | our ten -0.0094, others +0.0384
               avg R minus fixed ten +0.0188, 95% -0.0088 to +0.0473

relvol10     better in both [False, False], significant False (p 0.9840), with wider spreads [False, False] -> FAIL
top40        better in both [False, False], significant False (p 0.9935), with wider spreads [False, False] -> FAIL
volatile10   better in both [False, False], significant False (p 0.9958), with wider spreads [False, False] -> FAIL
top10        better in both [False, False], significant False (p 0.9982), with wider spreads [False, False] -> FAIL
top20        better in both [False, False], significant False (p 0.9985), with wider spreads [False, False] -> FAIL
hybrid       better in both [False, False], significant False (p 0.9985), with wider spreads [False, False] -> FAIL
```
