# Start here (for any AI agent)

Kudbee Quant is a **paper-only** crypto trading bot. No real money is traded. This page lists where
the information lives. Read it, then go to the source you need.

## Current picture
| Want | Read |
|---|---|
| Results after fees, open trades, strategy rules, scan health | `data/agent_brief.md` (`.json` for data) |
| AI agents' opinion on each new trade (once switched on) | `data/agent_reviews.json` |
| Every trade, with factor votes and zone tag | `data/trades.csv` |
| Raw journal (about 2 MB, no fees) | `data/journal.json` |
| Feature switches, pause state | `data/feature_flags.json`, `data/control.json` |

The bot rewrites the brief and CSV after each hourly scan, so pull `main` first. Factor votes exist
only on trades opened from 2026-12-25.

## History and decisions
| Want | Read |
|---|---|
| What was tested and learned (newest sections last) | `docs/MEMORY.md` |
| Last session's handoff | `docs/HANDOFF.md` |
| Open decisions | `docs/CROSSROADS.md` |
| Upgrade plan: findings, phases, acceptance criteria | `docs/ADAPTIVE_UPGRADE_PLAN.md` |
| Map of the memory layers | `docs/BRAIN.md` |
| Study scripts behind the numbers | `scripts/*_study.py`, `scripts/confluence_lab.py` |

## Is it running?
The repo is on GitHub, so run logs can be read with `gh api`:

    gh api "repos/{owner}/{repo}/actions/workflows/WORKFLOW/runs?per_page=5"
    gh api repos/{owner}/{repo}/actions/runs/RUN_ID/jobs
    gh api repos/{owner}/{repo}/actions/jobs/JOB_ID/logs

| Workflow | Log lines |
|---|---|
| `hourly-clock.yml` | starts the two below just after each hour |
| `paper-trade-confluence.yml` | `Summary sent.`, `Trade detail: sent` |
| `telegram-poll.yml` | `telegram-poll: answered /trades.`, `skipped an update: ...` |

## Rules
Follow `CLAUDE.md`. Quote results after fees. Do not commit `data/journal.json`. Anything touching
live money needs the owner's approval. This repo is public: never log or commit tokens, chat ids or
message text.
