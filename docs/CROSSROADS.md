# CROSSROADS.md — the decision board (the OFC's desk)

> One place for every open fork: the evidence, the options, the recommended default,
> and who has to move. This is real decision-making made visible — see `docs/BRAIN.md`
> Part II (the OFC/insula/reward council that sits here).
>
> **Discipline:** a decision made or deferred moves on this board **the same turn**,
> or the council is choosing on stale information. Each row is: *the fork → what we
> know → the options → the recommended default → who acts → status.*
>
> Legend — **OWNER** = needs your call/sign-off · **AGENT** = I can do it under the
> streaming workflow (direct commit / PR as it earns one) · **WATCH** = a trigger that
> fires later, no decision yet. Updated 2026-07-06 (N4 shipped; branch ledger stood up).

---

## 🔴 DECIDE — needs the owner

### X11 · The live rules show no edge since late 2022: what to do  · **OWNER** (§124, 2026-12-28)
- With hindsight fills removed, the fixed ten average +0.090R a trade 2019→2022, -0.050R 2022→2024, -0.010R 2024→2026.
  The real paper record since July is -0.003R. Nothing is at risk: paper only.
- **Recommended:** change nothing in the strategy now. Keep the paper books running, treat earlier "validated" figures as
  withdrawn, and put new research (Vector Recovery Lab, ranking) through the shared live-rules engine.
- Other options: pause the books (loses the forward record) · tune parameters to find an edge (invites overfitting).

### X12 · The `v_fvg` vote uses gaps already traded through  · **OWNER** (§125)
- 59% of its non-zero votes come from a used gap; the docstring said such gaps were cleared. Clearing them changes the
  strategy. **Recommended:** leave it; test it as its own experiment (the lab's V18) before touching the live vote.

### X9 · Real AI agents behind the trade-story windows  · **OWNER** (idea raised 2026-12-27)
- Today the Liquidity, PVSRA, Structure, Reviewer and Risk windows are a scripted animation. Owner wants specialised agents.
- **Recommended:** an AI model reviews each new paper trade once, one role per window, using only the bot's own numbers. Save each
  verdict before the result is known. It must not block, size or change a trade. Score it after 100 closed reviewed trades.
- Shown on Telegram for open trades; on the website only after a trade closes (open levels are private).
- **Status (§115):** built, off. Owner switches it on by adding the `DEEPSEEK_API_KEY` repo secret; $2/month cap. `chart_review.py` is OpenAI-based and off.

### X0 · App layer not wired end-to-end (root cause + repo-side fixes)  · **OWNER**
- **Found (2026-07-02, `docs/wiring-verification-2026-07-02.md`):** the marketing
  site is live + hardened, but three app-layer breaks surfaced. **Decided:** backend
  host = **Fly.io** (owner: "not using Render"); `render.yaml` retired.
- **Fixed in-repo:** `Dockerfile` + `fly.toml` + `.github/workflows/fly-deploy.yml`;
  Pages Function `functions/api/[[path]].js` (the `/api/*` proxy was Netlify-only,
  dead on Cloudflare Pages); Pages Function `functions/data/[[path]].js` (closed a
  **privacy leak** — raw `data/journal.json`, incl. open entry/stop/target, was
  publicly downloadable via Pages serving the repo root).
- **The remaining owner action (the Fly deploy) is now step 3 of the consolidated
  bring-up checklist → see X2.** Kept here only as the historical record of what
  broke and why; don't track the deploy step in two places.
- **Status:** repo-side fixes on `main`. Deploy tracked under X2.

### X1 · Live bring-up: the money-path pre-live gate  · **OWNER**
- **Fork:** enable live execution someday, or stay paper-only.
- **Know:** the on/off gate is airtight, but `docs/audits/security-review-2026-07-02.md`
  lists **8 latent bugs** that bite the first time live runs — critically, `submit`
  places an entry with **no venue-side stop** (a live position could run unstopped).
- **Options:** (a) stay paper — do nothing; (b) authorize me to fix the defensive
  subset (NaN/target/kill-switch fail-closed) now; (c) authorize the full pre-live
  hardening (venue stops, idempotency, partial fills) as a reviewed PR.
- **Recommended:** (b) now — pure fail-closed hardening that can't place a worse order;
  hold (c) until you actually intend to go live. **Never merge-on-green — money path.**
- **Status:** OPEN, awaiting owner. No live capital is at risk today (live unwired).

### X2 · Full bring-up checklist: domain + API + mailboxes  · **OWNER**
- **Consolidated (2026-07-02):** everything left to flip the site from "live
  marketing page" to "fully wired product" in one ordered list. Phone-doable except
  the Fly deploy (needs `flyctl` on a machine).
  1. **DNS zone → Cloudflare** (free): owner OWNS `kudbeex.xyz` on **Namecheap** — no
     new domain needed. Cloudflare → Add site `kudbeex.xyz` (Free) → get 2 nameservers
     → Namecheap → Domain → Nameservers → Custom DNS → paste them.
  2. **Pages custom domain:** once Active, add **both** `kudbeex.xyz` **and** `www` —
     apex verified **200 live** 2026-07-02; `www` couldn't be confirmed from the agent
     container (proxy 502'd it while apex succeeded), so confirm both are attached.
  3. **Deploy the API to Fly.io** (X0, the app-layer blocker) — **fastest path
     (2026-07-06):** install flyctl + `fly auth login`, then
     `bash scripts/fly_bootstrap.sh` does the rest (creates the app, secrets,
     deploy, smoke-test, prints the one token you paste into GitHub yourself).
     Manual steps still in `docs/HOSTING.md` if preferred. If the Fly app name
     isn't `kudbee-quant-api`, also set `API_ORIGIN` in Pages → Settings →
     Environment variables to `https://<your-app>.fly.dev` so `functions/api/[[path]].js`
     proxies to the right place.
  4. **Email Routing** (free, solves the mailbox need): Cloudflare → Email → forward
     `hello@/partners@/press@`.
  5. **Worker `TRIGGER_SECRET`:** `wrangler secret put TRIGGER_SECRET` (else the
     manual trigger URL 403s — the cron itself still runs without it).
  6. **`KUDBEE_API_TOKEN` repo secret** (found missing by the §86 Telegram audit): repo
     Settings → Secrets → Actions → `KUDBEE_API_TOKEN` = the same write token set as a
     Fly secret. Without it `telegram-register.yml` can never self-register the webhook,
     so slash commands stay dead even after step 3 deploys the API.
- **Alt (step 1):** keep DNS on Namecheap + its free email forwarding — loses
  Cloudflare Email Routing and a clean Pages custom domain. **Recommended:** move
  nameservers.
- **Status:** OPEN, owner-side. Steps 1/2/4/5 are phone-doable; step 3 needs a
  machine with `flyctl`. Repo-side halves of steps 2–3 (the proxy Functions) are
  already committed to `main`.
- **Confirmed 2026-07-06:** `fly-deploy.yml` has run on every push/schedule since —
  its "Set up flyctl"/"Deploy" steps SKIP every time (`FLY_API_TOKEN` genuinely unset,
  not a workflow bug). **Owner explicitly deferred this** to self-serve later via
  `docs/HOSTING.md` (asked directly, chose "I'll do it myself later" over a guided
  walkthrough now) — this is a deliberate deferral, not a stalled/forgotten item.
  Meanwhile the marketing site (Cloudflare Pages) DOES auto-deploy from `main` on
  every push and stays in sync automatically; only the API/dashboard backend +
  Telegram webhook wait on this step. Do not re-raise this unprompted; pick it back
  up only if the owner brings it up or asks for deploy status.

### X3 · Transparency posture: the whole repo is public (GitHub + Pages)  · **OWNER**
- **Found (2026-07-05, Fable-5 review §83):** the GitHub repo is **public**, and
  Cloudflare Pages publishes the repo root, so `docs/MEMORY.md`, `docs/audits/`,
  `research/`, and the engine source are all world-readable on BOTH surfaces. Yet we
  block `/data/*` on the site (§80 "privacy leak" fix) — an inconsistent posture:
  the journal that Function hides is public on GitHub anyway.
- **Options:** (a) **embrace transparency** (it fits the "honest quant" thesis) —
  keep everything public, accept that strategy internals/ops playbooks are readable,
  optionally still blocking `/data/*` as a courtesy speed-bump; (b) **go private** —
  make the GitHub repo private + restrict Pages to an allowlist of site files (needs
  a build step or a catch-all Function); (c) middle: keep the repo public but strip
  the site publish surface to HTML/assets only.
- **Recommended:** (a) — the site already markets radical honesty, the edge is
  execution not secrecy (§2), and (b) breaks the public journal/lab pages. Decide
  deliberately rather than by accident.
- **Status:** OPEN, owner call. No action taken.

### X5 · Branch cleanup: approve the dead-branch deletion list  · **OWNER**
- **From the 2026-07-06 Branch Execution Ledger** (`docs/AGENT_ORCHESTRATION_LEDGER.md`,
  bottom section): of 135 remote branches, **102 are dead** (66 fully merged + 36
  patch-equivalent squash leftovers — section D), **21 are superseded** (section C, now
  fully harvested per N7/MEMORY §88), **8 carry unique value** (section B — each with its
  own recommended action; `zcash-…` stays SALVAGE-HOLD per MEMORY).
- **Owner APPROVED (2026-07-06): delete D now, C after the N7 harvests.** But the agent
  container **cannot delete remote refs** (the git credential proxy 403s `push --delete`;
  the GitHub MCP toolset has no delete-branch tool) — so the approved deletion is packaged
  as **`scripts/delete_dead_branches.sh`**: re-verifies every branch is still
  merged/patch-equivalent against fresh `origin/main` immediately before deleting it,
  skips loudly otherwise; dry-run by default (`--run` to execute). Dry-run verified
  2026-07-06: 102/102 verified dead, 0 skipped.
- **N7 harvests DONE (2026-07-06, MEMORY §88):** conf_70/psych-1h/VAH-trap verdicts
  recorded, #102/#14 audit reports landed, no-JS fix confirmed already-live. Section C
  (21 branches, pinned-SHA verified) appended to the script.
- **Remaining action (owner, one command):** `bash scripts/delete_dead_branches.sh --run`
  from any machine with push rights (or delete from the GitHub branches UI). Dry-run
  verified 2026-07-06: 123/123 deletable (102 dead + 21 superseded), 0 skipped.
- **Status:** APPROVED — execution owner-side (script ready, fully populated).

### X6 · ~~Redeploy the Cloudflare Worker~~ — RETIRED by owner 2026-12-25  · **CLOSED**
- **Decision (2026-12-25, §98):** owner doesn't want to maintain the Worker; its dead
  `GH_TOKEN` only produced hourly 401 alerts. Cron removed (`crons = []`); GitHub's cron
  carries the bot at ~3-5 scans/day. Don't re-raise unprompted. History below.
- **Found (2026-12-02, §96):** `paper-trade-confluence.yml` fired 1–4×/day for a month;
  **zero** Worker `workflow_dispatch` runs since the 2026-11-03 workflow rename (the repo
  `wrangler.toml` was updated, the live Worker never redeployed — or its `GH_TOKEN`
  expired). Every run is green, so nothing alerted.
- **Likely root cause (§97):** an active D1 binding with a placeholder id made every
  `wrangler deploy` fail. Fixed (binding commented out; CI-guarded).
- **Action — now PHONE-DOABLE (§97):** add two repo secrets (GitHub → Settings → Secrets
  → Actions): `CLOUDFLARE_API_TOKEN` (Cloudflare → My Profile → API Tokens → template
  "Edit Cloudflare Workers") and `CLOUDFLARE_ACCOUNT_ID` (Workers & Pages sidebar). Then
  Actions → "Deploy Cloudflare cron Worker" → Run workflow (or ask the agent to trigger
  it). If Telegram then reports a dispatch 401, also add `WORKER_GH_TOKEN` (fine-grained
  PAT, this repo, Actions R/W) and re-run. Success = a `workflow_dispatch` paper-trade
  run within the hour. Telegram failure alerts are wired automatically.
- **2026-12-02 23:14 UTC: secrets added by owner, Worker DEPLOYED** (version `ab9a3d3e`).
  First tick 00:00 UTC: Worker fired but GitHub returned **401 Bad credentials** (stale
  `GH_TOKEN`). Remaining owner step: create PAT → `WORKER_GH_TOKEN` secret → redeploy.
- **2026-12-19 11:13 UTC: redeployed again** (version `f68ca9e1`) — log says
  `WORKER_GH_TOKEN not set`, so the dead token is still in place; still zero Worker
  dispatches in 16 days (paper loop ran ~3×/day on GitHub cron). Blocker unchanged.
- **Trade-off accepted:** the W1 forward sample stays scheduler-biased (setups that form
  and expire between scans are never logged).
- **Status:** CLOSED — retired.

### X7 · Hourly scans without Cloudflare  · **OWNER**
- **Why (§99):** since September the bot logged 365 of ~699 available trades (~+83R vs ~+211R
  backtested). GitHub's cron delivers ~3-5 scans/day.
- **Option (recommended):** one long-running Actions job that scans each hour and hands off to
  the next run. No Cloudflare, no new token. Same rules, paper only.
- **Decision (2026-12-25, §100):** owner said yes. Built as `hourly-clock.yml`; it starts when its PR
  reaches `main`.
- **Status:** BUILT, awaiting merge. Check a day after merge: ~24 of 24 hours scanned.

### X10 · Record fills in the hour an order is placed  · **DECIDED: (a)** 2026-12-28, see MEMORY §120
- **Evidence:** MEMORY §118. The journal misses fills in the first partial hour: 37 orders recorded as cancelled since
  July would have made +61.2R. Book -50.3R as recorded, +4.4R with those fills (difference 95% +9.1 to +102.3).
- **Options:** (a) check that hour on one-minute candles for new orders only; (b) also correct past trades, with the
  original results kept alongside; (c) leave as is.
- **Recommended:** (a) first, in its own PR. It changes how results are measured, so never merge-on-green.

### X8 · Paper-test "let winners run"  · **OWNER**
- **Why (§99):** best lead found, not proven. No 3R cap, 72h exit, same entries and stop.
- **Option (recommended):** a separately tagged paper book beside the current one.
- **Decision (2026-12-25, §100):** owner said yes. Built as the `_run` paper book. Judge it with
  `cli scorecard` (book `runner(_run)`) against core over the same dates, not on a few big wins.
- **Status:** BUILT, awaiting merge. Adopting it for the main book is a separate owner decision.

### X4 · Core-engine fixes from the §83 review (change-gated code)  · **OWNER**
- **Fork:** the review found real defects in the levels/backtest core, which is
  off-limits without your sign-off: the **London Brinks box lookahead** +
  `ny_open` leak + AWR/AMR stub-period gap (`levels/builder.py`), the
  **entry-bar fill blind spot** in the maker-entry backtests (`backtest/bracket.py`
  — entry-bar stop-outs impossible by construction, optimistic bias), the
  `bracket_excursions` MFE/stop-bar accounting, and never-clearing FVG zones
  (semantics differ from the docstring the `v_fvg` vote was validated under).
- **Know:** none of these touch the live 3.0R/1.5-ATR/1h defaults directly, but the
  Brinks/FVG items affect research-layer scores, and the entry-bar item means every
  maker-entry backtest (incl. §42's) is somewhat flattered. Fixes are localized and
  test-pinnable; changing them will shift research numbers, so it earns a PR.
- **Options:** (a) authorize a reviewed PR fixing all of the above with regression
  tests + a before/after impact table; (b) fix only the causality bugs (Brinks/
  ny_open/FVG) and leave fill simulation for later; (c) leave as documented caveats.
- **Recommended:** (a) — one honest PR, since the whole point of the harness is that
  its numbers are trustworthy. **Not merge-on-green — backtest core.**
- **Status:** DECIDED (owner, 2026-12-28: "Begin Phase 1C"). Fixed in §125 except the FVG vote (now X12); in a
  pull request for owner review, never merge-on-green.

---

### X13 · The journal books the limit price for an order that is already past it  · **OWNER** (§130)
- A scan runs some minutes after the candle closes (median 24 for recorded core orders since 2026-12-01). If price has
  already passed the limit, a real order would fill at the market, better than the limit; the journal books the limit
  and can also book an instant -1R. In the audit's 5-minute replay this convention is most of the apparent delay cost
  (`docs/research/component_audit.md`, A14).
- **Options:** (a, default) leave it until the 2027 prospective review, and read the paper record as harsh;
  (b) book the market price for passed orders, from a stated date, old rows unchanged.


## 🟡 DO NEXT — I can act (your pick of order)

### N7 · Ledger harvests (small, docs/research-honesty)  · **AGENT**
- From the Branch Execution Ledger section B: record the **conf_70 high-conviction
  result** (Δ+0.195R p=0.035, `handoff-audit-rk3gn7`, with a predates-§75/§77 caveat),
  the **psych-1h HARD NEGATIVE** and the **VAH-trap REJECT** verdicts into MEMORY;
  copy the **#102/#14 audit reports** into `docs/audits/`; re-test the **no-JS
  white-screen site fix** (`kudbeex-blank-page-q6pdql`) against the current site.
- All tiny, all sharpen the record; unblocks section C deletions under X5.

### N1 · E2 — binance.us cross-venue data honesty  · ✅ **DONE (2026-07-02, §78)**
- **Chosen:** option (a) — frames tagged with `source_venues`, loud warning on any
  `.us` fallback, `.us` kept as a tagged last resort. `/code-review` caught that the tag
  was lost on cache reuse → `DataCache` now persists+restores `df.attrs` and re-warns on
  every cache hit. Tests cover miss / clean-path / reuse. Direct commit to `main`.

### N2 · TradingView indicator suite  · ✅ **DONE (2026-07-06, §90)**
- **Phase (a)** (2026-07-02, §78): synced `pinescript/kudbee_confluence.pine` to the
  current engine — VWAP momentum (§75), ride-3R default (§76), and
  `barstate.isconfirmed` closed-bar gating on the bracket + webhook + both
  alertconditions (§77 parity, no intrabar repaint).
- **Phases (b)/(c)** (2026-07-06, §90): split into standalone indicators —
  `kudbee_session_killzones.pine`, `kudbee_mlevels_pivots.pine`,
  `kudbee_confluence_meter.pine` (new) + `pvsra_vector_candles.pine` (already existed,
  verified in sync). All mirror the Python engine formulas 1:1; the killzone tool
  carries an explicit honesty note that killzone hours underperform off-hours on the
  24/7 book (§62-era finding).

### N3 · Deepen the brain — DMN generative layer  · ✅ **DONE (2026-07-02, §79)**
- **Done:** `scripts/idea_generator.py` — the DMN now COMPOSES new candidates
  (regime-gate × execution-override), dedups vs tested history + hand-written registry,
  and feeds the significance gate. `--list`/`--emit N`. 3 new tests.
- **Still open (creative direction, future):** split the Hippocampus into
  encoding/consolidation/retrieval modules; give the amygdala/risk region a finer map.

---

## 🟢 WATCH — triggers that fire later (no decision yet)

### W1 · Post-fix forward record (the new era-3)  · **WATCH**
- After **50+ resolved 1h trades** post-2026-07-01, `journal-score` the momentum+ride-3R
  book (the §75/§76/§77 config — the first time the live bot has run the exact validated
  configuration) as its own era; do NOT pool across the 06-16→07-01 rotation era. Then
  the fork opens: keep / adjust.
- **2026-12-02: TRIGGER FIRED long ago.** `scorecard --since 2026-07-01 --mode all`
  (§97, exact per-trade fees, bootstrap CI): core n=694 −0.050R/t CI [−0.164,+0.065];
  trend(_cts) n=367 +0.005R/t CI [−0.164,+0.173]. **Both n.s. — no edge after fees is
  demonstrated in either book.** Sample is scheduler-biased (X6).
- **Options:** (a) fix X6, keep running unchanged, re-read at ~+300 trades of
  clean-hourly data; (b) pre-register a 50pct-bucket-only test (the only positive
  bucket gross in both books — a post-hoc slice, so it must be pre-registered and run
  through the harness, not just switched on); (c) pause paper books.
  **Recommended: (a) now, (b) queued** — no strategy change without a gated test.
- **2026-12-25 (§99): (b) REJECTED on fresh history.** Live matches the same-month backtest,
  but caught only about half the available trades since September.


---

## Recently decided (short memory, so the board shows momentum)
- **§96 silent-failure sweep SHIPPED** (2026-12-02, direct-to-main): levels/vectors
  snapshots now committed (Telegram `/levels /history /vectors` finally get data),
  `/vectors` shows only genuinely unrecovered climaxes, `/scan` targets the renamed
  workflow, and a CI guard pins every dispatched workflow name. Opened X6 (Worker dark).
- **§97 SHIPPED** (2026-12-02, direct-to-main): Worker deploy-from-Actions workflow (X6
  now phone-doable), D1 placeholder binding removed (likely deploy blocker), Worker also
  drives telegram-poll hourly, scorecard bootstrap CI → era-3 read: both books n.s.
- **N2 Pine indicator suite phases (b)/(c) SHIPPED** (2026-07-06, direct-to-main, §90) —
  split into `kudbee_session_killzones.pine` / `kudbee_mlevels_pivots.pine` /
  `kudbee_confluence_meter.pine` (new) + verified `pvsra_vector_candles.pine`
  already in sync. N2 fully closed (both phases done).
- **N7 ledger harvests SHIPPED** (2026-07-06, direct-to-main, §88) — the LAST item in
  the §83-review agent queue (N4-N7 all done). conf_70/psych-1h/VAH-trap verdicts now in
  MEMORY; #102/#14 audit reports landed in `docs/audits/`; the no-JS site fix confirmed
  already live on `main`. `scripts/delete_dead_branches.sh` now covers all 123
  deletable branches (102 dead + 21 superseded-and-harvested).
- **N6 research-honesty fixes SHIPPED** (2026-07-06, direct-to-main, §87): CV purge
  now closes the label-end leak (a `horizon` param, auto-computed by
  `build_dataset`); `scenarios/audit.py` can no longer report clean on zero checks
  (both call sites fixed + a hard dataclass guard); `overnight_research.py`'s cache
  fallback refuses data older than 72h instead of reusing it forever; `resample.py`
  drops a trailing partial bucket instead of handing it downstream as if closed;
  `memory/registry.py`'s broken-import path now logs loudly instead of silently
  looking like "no candidates." 772/772 tests (16 new). No live/strategy changes.
- **Telegram audit + upgrades SHIPPED** (2026-07-06, §86, owner-picked): polling-mode
  slash commands (no server needed, self-stands-down when the webhook arrives), scheduled
  suite finally enable-able (repo Variables + committed flags file), `daily_recap` ON,
  entry-fill event ping added, emitters say WHY they send zero. Slash commands answer in
  ~10-20 min from the next cron; instant path still = X2 steps 3+6.
- **N5 deploy/CI hardening SHIPPED** (2026-07-06, direct-to-main, §85): flyctl action
  SHA-pinned (=1.6) + `permissions: contents: read` on both workflows; `requirements.lock`
  (full transitive pin, Docker image installs from it — the hourly rebuild can't drift);
  `api.py` webhook base-URL now `?url=` → `API_ORIGIN` → `FLY_APP_NAME` → request base
  (dead `RENDER_EXTERNAL_URL` removed) + uvicorn `--proxy-headers`; MATIC dropped
  (delisted); Kestra flows now scan TOP_10 like the Action; `/summary` copy honest
  ("across all books"). 747/747 tests (1 new). Fly deploy itself is still X2 step 3.
- **N4 journal durability SHIPPED** (2026-07-06, PR #140 merged, owner-authorized):
  atomic saves (journal/chart_reviews/control), per-symbol isolation in `check_open()`,
  NaN guards on the paper path, JSON-validated `commit_journal.sh`; 746/746 (6 new tests).
  Closes the "bot silently stopped trading" failure class from §83.
- **PR #138 merged** (2026-07-06, owner-authorized) — the parallel `/handoff-audit` of
  #137 (`docs/audits/pr-137.md`, PASS ×2 with #139's) + baton reconciliation; its baton
  collision with #139 resolved. **Branch Execution Ledger stood up** the same turn
  (`docs/AGENT_ORCHESTRATION_LEDGER.md`): 135 branches classified, deletions gated on X5.
  (§82) — the "test it properly" fork closed; do not re-test without a new angle.
- **W2 (§70 24h deadline)** — resolved KEPT (§73); row removed this sweep as planned.
- **Fable-5 full-codebase review** (§83, 2026-07-05) — findings triaged into X3/X4/N4–N6
  above; docs/memory layers reconciled the same session.
- **Ride-3R shipped** to the paper book (§76, PR #131) — geometry fork closed.
- **VWAP reverted to momentum** (§75, PR #130) — signal fork closed.
- **Forming-candle fix** (§77, PR #136) — the bot now reads closed bars only.
- **Security + engine review** (PRs #134/#135) — web surface hardened, safe engine fixes shipped.
- **Website redesign → The Journal** (PR #133) + SEO/mobile sweep (PR #132) — done.
- **Workflow → streaming** + **BRAIN.md** brain map — done (direct-to-main, 2026-07-02).
- **N1 binance.us data honesty + N2 Pine sync** (§78, /code-review'd) — done (direct-to-main).
- **BRAIN.md Part II** (creative + decision council) + **this board** — done.
- **N3 DMN idea generator** (§79) — the registry is now generative; done (direct-to-main).
- **Backend host → Fly.io** (§80, Render retired) + **`/api` proxy fix** + **`data/` privacy
  leak closed** — repo-side wiring done (direct-to-main); Fly deploy is X2 step 3, owner-side.
