# Before and after the causality fixes (2026-12-28, MEMORY §125)

`scripts/causality_fix_study.py`. Earlier study outputs are left as they were published.

```
224890 hourly bars. Live vote and signal values that changed: 0
level columns that changed (share of bars): amr 62.7%, amr_high 53.4%, amr_low 58.5%, awr 6.0%, awr_high 6.0%, awr_low 6.0%, brinks_high 15.3%, brinks_low 15.3%, ny_open 33.3%, pct_awr_used 6.0%
fair value gap vote taken from a gap already traded through: 69940 of 117659 (59%)

bracket backtest, 2024-06 to 2026-12, ten coins        trades   total R   avg R
  confluence (live votes)    old           8423      +627 +0.0744
  confluence (live votes)    new           8184       +10 +0.0012
  brinks_breakout            old           5750      -333 -0.0579
  brinks_breakout            new           5832      -401 -0.0688
  brinks_orb                 old           5879      +197 +0.0334
  brinks_orb                 new           5918      +107 +0.0180
  fvg_fill                   old          11102       +18 +0.0016
  fvg_fill                   new          10941      -425 -0.0389
```
