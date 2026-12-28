# Adaptive market intelligence upgrade: assessment and plan

Written 2026-12-28 from an inspection of the repo. The goal is not more trades. It is to get better at
identifying, measuring and rejecting bad opportunities.

**Fixed rules:** paper trading only · no real-money execution · no paid service without the owner's yes · no unverified
profit claims · no silent change to strategy rules · small reviewable units · old results stay on record.

## 1. Current architecture

| Part | Where | State |
|---|---|---|
| Hourly scan | `.github/workflows/paper-trade-confluence.yml`, `kudbee_quant/paper/paper.py` | Core, trend and two test books, fixed list of ten coins |
| Signals | `levels/builder.py`, `confluence/`, `signals/` | 10 factor votes, 800 EMA filter |
| Exits | `backtest/resolver.py`, shared by backtest and journal | Sound; the code around it had the defects below |
| Record | `data/journal.json`, committed to git each hour | About 2.5 MB, rewritten whole every scan; atomic on disk |
| AI desk | `trade_agents.py` | Four agents and a reviewer, opinions only, off until a key is added |
| Alerts | `notifications/`, `telegram_commands.py` | Telegram |
| Website | HTML files at the repo root, Cloudflare Pages | Static, reads the published data files |
| API | `api.py` | 25 routes, write routes use a token |
| Research | about 50 scripts in `scripts/`, results in `docs/MEMORY.md` | Good record, but each script rebuilds its own test loop |

Strengths: one exit engine, a written history that includes failures, and about 850 tests. Weaknesses: results
measured differently in the journal and in studies, a git file used as a database, and health checks that cannot see a failed scan.

## 2. Technical findings, most important first

| # | Finding | Effect | Status |
|---|---|---|---|
| 1 | Fills in the hour an order is placed were missed | Mostly hid winners | Fixed, PR #157 |
| 2 | A stop hit in the same candle as the fill was ignored | Hid losses: 126 closed trades | This pull request |
| 3 | A late or skipped scan moved the time exit, once by 34 days | 120 trades closed over an hour late | This pull request |
| 4 | The scan steps end in `\|\| true` and the health stamp is written regardless | A failed scan looks healthy | Next, unit 1b |
| 5 | London Brinks box, `ny_open` and weekly/monthly range use information too early or partial periods | Some research scores are flattered | Unit 1c (CROSSROADS X4) |
| 6 | `bracket_backtest` ignores stops in the fill candle | Older limit-entry backtests are flattered | Unit 1c |
| 7 | `bracket_excursions` credits the stop candle's best price; gap zones never clear | Wrong hit-rate studies | Unit 1c |
| 8 | The journal lives in git | Write races, no per-trade change history | Phase 7 |
| 9 | API allows any site to read it unless `KUDBEE_SITE_ORIGIN` is set | Low: reads are public by design | Phase 7 |

### The record, measured both ways
Same orders the bot placed, `scripts/corrected_record_study.py`, after fees. The journal itself is unchanged.

| Finished since 2026-07-02 | As recorded | Today's rules (findings 1 to 3 fixed) |
|---|---|---|
| Core | 755 trades, -49.2R | 776 trades, -36.7R |
| Trend | 405 trades, -2.2R | 423 trades, +31.3R |
| Both | 1,160 trades, -51.4R | 1,199 trades, -5.4R |

The difference is +46.0R with a 95% range of -2.3 to +96.9. **Core is still losing money, and the trend book is not proven.**

## 3. Target architecture

```
market data ─► point-in-time universe ─► signals (unchanged rules) ─► risk limits ─► paper order
                    │                          │                                       │
                    └── scanner (research) ────┴── score + accept/reject reason ──► ledger ─► site, Telegram
                                                                                   ▲
                                         AI desk: opinion saved before the outcome ┘ (cannot trade)
```

- **One measurement engine.** Journal, studies and dashboard use the same fill and exit code.
- **The scanner is separate from trading.** It writes observations. Trading reads its own fixed list until the owner approves a change.
- **Every number has a label:** market data, paper trade, AI opinion, or backtest.
- **AI only writes opinions.** It has no path to the order code.

## 4. Roadmap and 7. acceptance criteria

| Phase | Units | Done when |
|---|---|---|
| 1 Measurement | 1a journal exits (this PR) · 1b honest health · 1c backtest defects with a before/after table | Journal and an independent replay agree on 99% of orders; a scan that fails for every coin shows as failed; each defect has a test that fails on the old code |
| 2 Universe research | 2a volume groups (this PR) · 2b trending/ranging split, listing age | Selection uses closed candles only, delisted coins included, equal rules for every group, result published either way |
| 3 Ranking | 3a log a score and accept/reject reason for each signal · 3b test it | Score is explainable from its parts; the top half beats the bottom half out of sample after correcting for the number of tests |
| 4 AI desk | 4a first real reviews with the current five · 4b Quant Researcher weekly note | 100 closed trades with opinions saved first, compared with taking every trade; spend stays under the cap |
| 5 Command Center | 5a scanner and health page · 5b agent panels · 5c experiments page | Every figure traces to a published file, shows its age and carries a label; nothing shown when data is missing |
| 6 Research lab | 6a one shared test harness (walk-forward, out of sample, regimes, Monte Carlo, sensitivity, correction for many tests, cost stress) | An old study rerun on it gives the same result; failures listed beside successes |
| 7 Infrastructure | 7a ledger design and import test · 7b run both side by side · 7c switch | Two weeks with no difference between the git journal and the database; a restore has been tested |

Order: 1b, 1c, 6a, 3a, 5a, then 7a. The shared harness comes before more studies so they stop repeating each other's mistakes.

## 5. File-level plan

| Unit | Files |
|---|---|
| 1a | `journal/journal.py`, `paper/paper.py`, `tests/test_strict_exits.py`, `scripts/corrected_record_study.py` |
| 1b | `cli.py` (scan reports coins tried and failed), `notifications/heartbeat.py`, the workflow, tests |
| 1c | `levels/builder.py`, `levels/microstructure.py`, `backtest/bracket.py`, tests, table in MEMORY |
| 2a | `scripts/adaptive_universe_study.py` |
| 3a | new `intelligence/opportunity.py`, `paper/paper.py` (log only), `data/opportunities.json` |
| 4b | `trade_agents.py`, its workflow step |
| 5a to 5c | new `command-center.html`, a published-data writer in `cli.py` |
| 6a | new `validation/harness.py`, moving code out of `scripts/fresh_window_test.py` |
| 7a | new `journal/store.py` with file and Postgres versions behind one interface |

The six agents in the plan map to the desk that exists: Liquidity, Structure plus Vector (technical), Risk, and Reviewer.
Market Intelligence and Quant Researcher are new. One weekly researcher note is cheaper than a sixth opinion on every trade.

## 6. Data and running cost

| Need | Source | Cost |
|---|---|---|
| Hourly and minute candles, dollar volume, delisted coins | Binance public data, no key | $0 |
| Bid/ask spread and order-book history | Not available free for the past. Must be recorded from now on; until then studies stress costs instead | $0 to record |
| Listing dates | First candle per coin | $0 |
| Hourly jobs | GitHub Actions on a public repo | $0 |
| AI desk | DeepSeek, stops at the monthly cap | $0 now, up to $2 a month once a key is added |
| Database (Phase 7) | A free Postgres tier should fit a few MB. Check its limits before choosing | $0 planned, owner's yes before anything paid |

## First Phase 2 result (2026-12-28, MEMORY §122)
Choosing coins by the hour's volume lost money in both periods, as did relative volume, volatility and a hybrid list. The fixed
ten made money in both. The scanner is still worth building as a way to **reject**: a sudden volume spike on a coin outside the
steady list is evidence against a trade. The only lead is a steady list by 90-day volume. It matches the fixed ten without beating them.

## Status 2026-12-28 (MEMORY §123 to §125)
- **1a done** (#157, #158), confirmed by an independent minute replay on 1,365 of 1,365 orders.
- **1b done:** four health states, honest stamps, alerts only when trouble lasts, journal persistence check.
- **1c done** except the live fair-value-gap vote (CROSSROADS X12).
- **6a started:** `backtest/live_rules.py` is the shared engine. It showed that the ten coins have no demonstrated
  edge since late 2022 (CROSSROADS X11). Every later phase must use it.
- **New research track:** `docs/VECTOR_RECOVERY_RESEARCH_PLAN.md`.

## Decisions recorded
- New rules apply to new orders only. Old results are never rewritten; the corrected view is a separate study.
- Universe selection stays research. Its pass rule was written in the script before the first run (MEMORY §122).
- The live list of ten, entry, stop, target and fees are unchanged by this plan.
