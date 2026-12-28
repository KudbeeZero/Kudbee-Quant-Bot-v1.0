# Live execution rules: what each one does to the backtest (2026-12-28, MEMORY §124)

`scripts/execution_rules_study.py`, ten coins, 1h, 0.09% fee.

```

2019-01-01 to 2022-05-15
rules                               trades  total R    avg R   95% range
1 as the studies ran it               8766    +1335  +0.1523   +0.0880 to +0.2135
2 + twelve hours to fill              8704    +1527  +0.1754   +0.1099 to +0.2378
3 + unfilled order blocks coin        8230     +677  +0.0823   +0.0186 to +0.1451
4 + 24h counted from the order        8359     +722  +0.0864   +0.0239 to +0.1461
5 + Friday/Monday pauses (live)       8217     +740  +0.0901   +0.0267 to +0.1512
6 idea: new signal replaces order     8883     +878  +0.0989   +0.0373 to +0.1580

2022-09-01 to 2024-06-01
rules                               trades  total R    avg R   95% range
1 as the studies ran it               5812     +113  +0.0194   -0.0516 to +0.0916
2 + twelve hours to fill              5755     +252  +0.0438   -0.0279 to +0.1162
3 + unfilled order blocks coin        5450     -199  -0.0365   -0.1023 to +0.0308
4 + 24h counted from the order        5562     -226  -0.0407   -0.1049 to +0.0235
5 + Friday/Monday pauses (live)       5441     -272  -0.0500   -0.1131 to +0.0150
6 idea: new signal replaces order     5846     -238  -0.0407   -0.1085 to +0.0279

2024-06-01 to 2026-12-25
rules                               trades  total R    avg R   95% range
1 as the studies ran it               8479     +531  +0.0626   -0.0150 to +0.1431
2 + twelve hours to fill              8421     +704  +0.0836   +0.0055 to +0.1635
3 + unfilled order blocks coin        7932      -32  -0.0040   -0.0754 to +0.0686
4 + 24h counted from the order        8053      -61  -0.0076   -0.0768 to +0.0641
5 + Friday/Monday pauses (live)       7919      -83  -0.0104   -0.0817 to +0.0632
6 idea: new signal replaces order     8598      -12  -0.0014   -0.0782 to +0.0780
```

## Three-way check of the journal (scripts/verify_corrections_study.py)

```
1365 finished orders, 0 left out (no minute data)
  journal         1220 trades,    -3.4R after fees, -0.0028 a trade
  minutes         1220 trades,    -3.4R after fees, -0.0028 a trade
  hourly engine   1255 trades,   +80.3R after fees, +0.0640 a trade
  minutes agrees with the journal on 1365/1365 (100.0%); the 0 others differ by +0.0R in total, largest 0.00R
  hourly engine agrees with the journal on 1329/1365 (97.4%); the 36 others differ by +83.8R in total, largest 4.00R
by the minute of the hour the order was placed (hourly engine against the journal):
  0-5      466 orders,   2 differ, engine higher by   +4.3R
  6-15     232 orders,   2 differ, engine higher by   +6.9R
  16-30    325 orders,  18 differ, engine higher by  +48.3R
  31-59    342 orders,  14 differ, engine higher by  +24.3R
```
