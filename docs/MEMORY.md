# Kudbee Quant — Memory Layer

> **Persistent, git-versioned memory.** The remote container is ephemeral; this
> file (and the journal) is what survives across sessions. It records what we
> have *learned and tested* so we never re-derive it or re-test dead ends.
> The thesis of this whole project, in one line: **the rules are commodity —
> the edge is in the reasoning and the execution.**

_Last updated: 2026-08-21 (§95)._

---

## STANDING USER PREFERENCES (honor every session)

- **Don't re-raise fees on positive results (2026-06-16, user-set).** The plan is
  to trade the **zero-fee assets** (the `YAHOO:` TradFi venue — Nasdaq / ES / index /
  forex; `VENUE_FEE_PCT["tradfi"] = 0`). The fee model is already understood and
  documented (§25/§26); do **not** volunteer fee caveats / exchange-fee rundowns
  when a reading comes back positive. Assume fees are off the table unless the user
  explicitly asks about a fee-paying (crypto taker) venue.
- **Don't over-caution / re-litigate (2026-06-16).** This is the user's own research
  sandbox — not a public signals/advisory product. Skip "this is/ isn't financial
  advice" framing and compliance hand-wringing; execute the directed change and report
  results honestly. Iteration + honest measurement is the whole point.
- **🧠 SELF-UPDATING MEMORY + STREAMING WORKFLOW (2026-07-02, owner-set).** Write memory
  AS YOU GO, not just at closeout: a repeated instruction → save it; a new agreed convention
  → save it immediately; the same mistake twice → save it as a hard-negative + a guard/test.
  File each under the right region in `docs/BRAIN.md` (the full cognitive map). Workflow: the
  strict one-PR rule is retired — commit low-risk/docs/verified work directly to `main`; open
  a PR only when it earns one (large/risky, the money path, a preview-worthy visual, or a
  requested review); merge-on-green when the owner has authorized it. See `CLAUDE.md`.
- **🔒 CONTAMINATION-WINDOW CHECK before shipping on a prior study (2026-07-01,
  owner-set — detail in §76).** Before any change justified by a prior study: verify the
  study's raw-data span AND the code-era that selected its population (signal version,
  features, resolver) against every since-confirmed bad-data/bad-code period. Overlap →
  quantify; thin/contaminated clean subset → RERUN on clean data and ship what the clean
  data supports, never the prior conclusion by default.

---

## 0. THE OPERATING MODEL (the click — read this first)

**Direction = the human read. Scalping = the bot's execution.** These are
SEPARATE jobs. A skilled discretionary read (Tino-style, or KudbeeX) sets the
HIGH-PROBABILITY DIRECTION for a symbol ("SOL going down to ~62"). The bot then
takes only confluence-R scalps THAT AGREE with that direction — trading WITH the
identified market-maker momentum, never against it.

Why this is right (and why it took a while to click): when the ENGINE picks
direction from confluence, the edge is modest and regime-dependent. But the
data already shows the with-direction side is far stronger (downtrend: short-only
scalps +0.267R vs +0.159R both-sides). When the human supplies the correct
direction, the bot's *execution* edge (limit-retrace, 3R, maker) compounds on
the right side. Human judgment (direction) + machine discipline (execution +
measurement) = the real product. Neither alone is the edge.

Implementation: `kudbee_quant/bias.py` (BiasBook, data/biases.json) + the paper
loop's direction gate. CLI: `bias-set SOLUSDT short --target 62 --note "..."`,
`bias-list`, `bias-clear`. The hourly Action scalps WITH active biases.

---

## 1. The validated strategy (current best — tested, not believed)

> **1h timeframe · confluence ≥ 50% (of ~10 factors) · 3R target · LIMIT entry
> on a 0.25-ATR retrace (maker fill) · both directions · sized small.**

- Walk-forward, 6 folds × 6 assets incl. **gold & S&P** (correlation 0.00):
  **83% of cells positive, median ~+0.19–0.24R/trade** at realistic maker cost.
- It came from **execution** (limit-retrace) + **R:R** (3R), NOT from adding
  signals. Market-order/taker execution turns it **negative** — execution is the
  edge.
- **Regime-dependent & with-trend:** short-led in downtrends, long-led in
  uptrends; thinner in chop. Real drawdowns (−15 to −31R) → size small.
- **Status:** validated *backward*. Forward/paper proof is accumulating via the
  hourly GitHub Action (`paper-scan` → `journal-check` → `journal-score`). No
  real capital until forward R holds.

The engine: `kudbee_quant/confluence/stack.py` (factors → score),
`backtest/bracket.py` (R, limit-retrace, confirmation), `paper/` (forward loop).

---

## 2. Honest scoreboard — what we tested (DON'T re-test these)

**Beats the null (keep):**
- The 10-factor confluence direction (trend/level votes) — modest directional edge.
- **Limit-retrace entry** — ~doubled expectancy + maker fills. THE lever.
- **3R > 2R** with the limit entry (asymmetric R:R).
- **Range exhaustion** (forward range shrinks as % ADR used rises) — real, but a
  known volatility effect, non-directional.

**Does NOT beat the null (proven dead — stop adding these):**
- Adding factors: **Order Blocks, macro (DXY/ES/VIX), BOS/CHoCH structure,
  funding rate, RSI divergence** — ALL diluted the edge. The 10-factor set is
  **saturated**; more price-derived factors hurt.
- **Multi-timeframe (1h+4h) agreement** — reduced edge (1h already encodes the
  HTF trend; filters out reversal trades). Vol 10's MTF win-rate claim did not
  replicate.
- **PVSRA-MM strategy** — crypto beta, not alpha.
- **Vector "always recovered"** — recovers at the same rate as a random zone (no
  magnet edge).
- **Daily-open 2nd-test / Tuesday / NY** slices — noise (too few events).
- **Confluence-as-reversal** (does confluence raise reaction?) — flat ~50%.
- Hand-flipping "contrarian" factors — overfits (factor signs non-stationary).

**Mixed / open:**
- **Candlestick confirmation** at the entry ("stopping candle") — helped the
  aggregate walk-forward (+0.243→+0.324R) but hurt SOL held-out. Configurable
  option, NOT default; A/B it once forward data exists.

**Killed by reality:**
- **1-minute scalping** — costs (0.7–2.6 R/trade) dwarf any edge. Dead.

---

## 3. Why the edge is reasoning + execution (the project's core lesson)

We extracted and mechanized the ENTIRE Traders Reality / ICT / BTMM corpus
(research Vols 1–10) and tested it. **The mechanical rules do not beat the
null.** What *did* matter:
1. **Execution** — entering on a limit retrace at the level (maker), not chasing.
2. **R:R discipline** — small fixed losses, bigger asymmetric wins (3R).
3. **Direction selection** — the confluence picks the right side by regime.
4. **Discretionary reading** — KudbeeX's own live calls (DOT $1.84→$0.60, SOL
   shorts) have played out; the *reading* may carry edge the mechanics can't.

So the next real gains are in **better execution and capturing the reasoning**,
not more indicators.

---

## 4. Traders Reality / Tino methodology (distilled, for reference)

- **Hybrid System** = PVSRA (vector candles) + Steve Mauro BTMM (session
  timing / market-maker cycle). Lineage: Wyckoff → Tom Williams (VSA) → Ney.
- **PVSRA vector candles:** climax (green/red) = volume ≥ 2× the 10-bar avg
  OR vol×spread = highest of 10; above-avg (blue/violet) = ≥ 1.5×. Faithfully
  in `signals/pvsra.py` (+ Pine).
- **Sessions (NY local / UTC):** Asian (accumulation) → London (manipulation /
  stop hunt) → New York (distribution / real move). London–NY overlap
  (08:00–11:00 ET) = peak liquidity. Frankfurt 07:00 GMT, London 08:00 GMT.
- **Brinks box** = the ~1h pre-session window where stops are hunted ("set-up
  for the session"). EU Brinks 08:00–09:00 UTC (DST-off). Trade the reversal
  AGAINST the initial breakout (Judas swing).
- **Key levels:** daily/weekly/monthly open, PDH/PDL/PWH/PWL, session highs/lows,
  ADR projections, pivots (PP/R/S), EMA stack (5/13/50/200/800), volume nodes,
  psychological round numbers, vector zones. (All computed in `levels/`.)
- **Market-open game plan (his videos):** mark the levels, expect a session-open
  stop hunt / Frankfurt trap, then the real move; trade with MM momentum, not
  against it; "the fast move is the false move."
- **His reasoning principles (the part that matters):** work WITH the market
  maker's intent; few high-probability trades in premium windows; clues/“traps”
  before moves; percentage-of-R goals over dollar amounts; stay humble.

---

## 5. Video library (Traders Reality — transcript status)

| ID | Title | Transcript |
|---|---|---|
| aYnclx5ZI6U | Market Open Game Plan: Key Levels & What to Expect | ❌ blocked |
| 8h3Q6ZS3zZ8 | HOW TO TRADE BITCOIN (NEW YORK SESSION) July 06 | ❌ blocked (live session video) |
| msOFp7XP1EY | Clues For Moves In BITCOIN | ❌ blocked — topic: "clues" = **vector candles** |
| wNJ1oGVUoSI | How To Project Bitcoin Price? (30Min Lesson) | ❌ blocked — topic: **unrecovered-vector projection** |

> **Limitation confirmed twice:** I cannot watch video/audio, and YouTube +
> every transcript service are blocked from this environment (captcha /
> JS-rendered captions). Reliable path: open the video → "…more" → **Show
> transcript** → paste it here, and I'll distill the *reasoning* into this file.

**Key cross-reference (what the two lessons teach vs. what we measured):**
- "Clues For Moves" teaches **vector candles** as the clue to MM intent. We tested
  vectors as a confluence factor and as a recovery magnet → no edge over null.
- "How To Project Price" teaches **unrecovered-vector targets** ("recovers the red
  vector like clockwork"). **We measured this directly:** vectors recover at the
  SAME rate as a random equidistant zone (≈92% vs 93% over 60d) — no projection
  edge. So the *mechanical* claim of this lesson is already a NULL in our tests.
  The value Tino adds is the *discretionary* choice of WHICH zone, in WHAT
  context — the reasoning, not the rule.

---

## 6. KudbeeX's own reads & calls (the discretionary track record)

- **DOT/USDT (2025-12-31):** weekly imbalance-fill, $1.84 → target $0.60.
  Playing out (reached ~$0.95). *Directionally correct, in progress.*
- **SOL/USDT (2026-06-09):** short scalp off daily-open rejection + 50-EMA wick,
  target the psych high ~64.5 then ~62. Logged (`reach_below 64.5`). Open.
- Reasoning style: session-open stopping candles, vector recovery %, NY range
  high / Brinks confluence, bull-trap detection.

> These get logged in `data/journal.json` and scored forward — the honest test
> of whether the discretionary *reading* has edge (the open question).

---

## 7. Open hypotheses (next, ranked by honesty-of-upside)

1. **Forward-validate the live strategy** (paper loop running) — the only proof
   left that matters. Then A/B candlestick confirmation on live data.
2. **Log Tino's daily calls** (if subscribed) and score his real forward R — the
   rigorous way to value his reasoning / a paid channel.
3. **Capture reasoning from transcripts** (when pasted) — mine his market-open
   DECISION logic, not level names.
4. Better entry execution variants (partial profits 50/25/25, ATR-trailing) —
   Vol 10 trade-management ideas, tested honestly.

---

## 8. How this memory grows

Append here whenever we (a) validate or kill a hypothesis, (b) distill a video/
lesson, (c) log a real call + outcome. Keep the honesty layer: record what
*failed* as loudly as what worked, so we never burn time re-testing dead ends.

## 9. Timeframe survey (where the edge lives) — 2026-06-09

Validated config across timeframes (walk-forward, 3R, 0.25-ATR limit, 0.04% maker,
realistic per-TF cost):

| TF | BTC | SOL | note |
|----|-----|-----|------|
| 7m | +0.250R (67%) | -0.121R (33%) | asset-dependent; cost fee_r ~0.10-0.15 |
| 15m | -0.054R | +0.055R | weak/negative (cost+noise) |
| 30m | -0.077R | -0.101R | NEGATIVE — do not run standalone |
| **1h** | **+0.252R (100%)** | +0.066R (67%) | **sweet spot** (robust + sample) |
| 2h | +0.189R (83%) | +0.018R | viable, fewer trades |
| 3h | +0.464R (81 tr) | +0.398R (81 tr) | high exp, small sample |
| 4h | +0.102R (50%) | +0.232R (83%) | viable, fewer trades |

Conclusion: 1h is the core; **2h/4h are viable ADDITIONS** (more chances, fewer
trades) -> paper loop now scans 1h+2h+4h. 15m/30m FAIL as standalone strategies;
7m is asset-dependent. NOTE: this tested each TF as a STANDALONE strategy. The
trader's real method (1h direction -> drop to 15m/1m to TIME the entry) is NOT
this -- that's entry refinement, still untested and the next build. Tool:
`tf-survey SYMBOL`.

## 10. Stop/target geometry + TradingView indicator — 2026-06-09

STOP/TARGET (1h, limit-retrace, maker, walk-forward): lowering R:R by widening
only the stop (3:1.2=2.5R, 3.2:1.5=2.1R) HURTS per-risk expectancy (+0.147/+0.175
vs +0.204 at 3:1). The WIN is to widen the stop AND scale the target to keep ~3:1:
1.5-ATR stop / 4.5-ATR target = +0.235R (vs +0.204 at 1.0/3.0) AND +0.353 ATR
absolute, higher win rate, lower cost-per-R. -> Adopted 1.5-ATR stop default
(paper + API + indicator). For a higher win rate (sanity), 1.5/3.2 (2.1R) gives
41% wins at +0.175R.

VECTOR ENTRY (the cookie-crumb read): green-climax-in-premium / red-in-discount
lifted naive vector-fade from -0.10R to +0.006R (breakeven, still null); rejection
wick made it worse. -> Use as the human's contextual READ (bias), not a bot rule.

PROJECT SYNDICATE: real ~69K-follower TradingView SMC vendor; paid "AI algo" MT5
bots (~5k USDT, anchored "20k value"). Self-described BLACK BOX (no verifiable ML),
no audited live track record, all win-rates self-reported (some via paid PR). CFTC
flags "AI predicts price"+"guaranteed returns" as fraud markers; >95% of TV
"predictive" indicators repaint. His FREE open-source scripts are conventional SMC
(double-top detector, liquidity zones) -- inspectable, not magic. Verdict: no $10k
crystal ball; only borrow specific readable mechanisms AFTER they beat our null.

TRADINGVIEW INDICATOR: pinescript/kudbee_confluence.pine -- the 10-factor
confluence score + dashboard, PVSRA vector colouring, key levels, the limit-
retrace bracket, bias filter, and phone alerts. alert() fires a JSON webhook ->
POST /api/alert -> auto-logs a paper trade (chart setup -> journal -> forward
score). The engine now lives ON the trading screen.

## 11. Project Syndicate pattern + MTF entry refinement — 2026-06-09 (final session tests)

PROJECT SYNDICATE double-top/bottom (his signature "Pattern Recognition"):
- FADE equal highs/lows (enter early): +0.046R, 58% positive — weak/breakeven.
- NECKLINE BREAK (wait for confirmation): +0.181R, 75% positive — REAL edge
  (first borrowed mechanism to beat the null; still < confluence-R +0.235R and
  likely correlated). Lesson reinforced: the CONFIRMATION/execution timing is the
  edge, not the pattern (same as limit-retrace).

MTF ENTRY REFINEMENT (1h direction -> 15m timing, the top-down method):
- 15m alone: -0.045R. 15m GATED by 1h direction: -0.013R. Both NEGATIVE -- the
  mechanical 15m entry is not viable (cost+noise), and the 1h gate doesn't rescue
  it. CONCLUSION: bot executes on 1h/2h/4h; the lower TFs are for the HUMAN's
  discretionary entry timing (stopping candle, cookie-crumb vectors), which the
  machine can't bottle. Consistent with the whole project.

## 12. TP1/TP2 partial profit + MFE survival + stocks — 2026-06-09

The user asked to "set up target one and target two for profit taking" and to
measure how often the FIRST target is hit vs the FULL one. Built it honestly.

WHAT WAS BUILT (opt-in; full-3R stays the validated DEFAULT):
- bracket.py: `tp1_r`/`tp1_frac`/`be_after_tp1` (scale out, move stop to BE after
  TP1) + `bracket_excursions()` (per-trade Max Favorable Excursion in R).
- journal.py: Prediction.tp1/tp1_frac/be_after_tp1/tp1_filled_at + `_resolve_partial`
  (stateless blended-R resolution; banks TP1, rides rest, BE stop).
- paper.py: optional `tp1_r`/`tp1_frac`. Pine: optional TARGET ONE line.

MFE SURVIVAL (how often each R-target is reached before the 1R stop; just counting
— SOLID). 1h, >=50% confluence, 1.5-ATR stop, 0.25-ATR limit retrace:
  CRYPTO (n=676):  1R=58% 1.5R=46% 2R=35% 2.5R=28% 3R=22% 4R=14%
  STOCKS (n=904):  1R=51% 1.5R=41% 2R=33% 2.5R=27% 3R=21% 4R=12%
  => TP1 at 1.5R is hit ~2x as often as the full 3R target. Taking something off
     the table is real — but it CAPS the winners that pay for the losers.

REAL EXPECTANCY (proper bracket_backtest — NOT the -1R-on-miss proxy, which is too
pessimistic and wrongly printed negative). Pooled, by fee:
                       zero    ~0.02% (stock spread)   0.04% (crypto maker)
  CRYPTO full-3R:    +0.270R        +0.249R                +0.227R
  CRYPTO scale 2R+4R:+0.235R        +0.209R                +0.182R
  STOCKS full-3R:    +0.168R        +0.148R                +0.129R
  STOCKS scale 2R+4R:+0.143R        +0.119R                +0.095R
HONEST VERDICT: full-3R has the HIGHEST expectancy and best return/drawdown (~9.7
vs ~5-6 for scale-out). Scaling out RAISES win-rate (39%->43-48%) and feels better
but costs ~0.04-0.07R of expectancy. Use TP1 for psychology / "free trade" comfort,
not as an edge enhancer. STOCKS work too (commission-free now): positive but a bit
lower than crypto (+0.13-0.17R). LOWER FEES improve everything — the user is right.

## 13. Dollar sizing on $100 + double-top/bottom + S/R — 2026-06-09

300-TRADE DOLLAR SIM ($100 start, validated 1h confluence, 0.04% maker, last 300
trades across top-10; the SAMPLE had +0.264R expectancy, 43% win, 1.45% mean stop):
  10x FULL notional (~14%/trade): -> $9.90  *** ACCOUNT BLOWN *** (maxDD -99%)
  10% risk/trade:                 -> $9.81  *** BLOWN ***
  2%  risk/trade:                 -> $416   (+316%, maxDD -64%)
  1%  risk/trade:                 -> $212   (+112%, maxDD -40%)
THE LESSON (biggest of the project): a POSITIVE-edge system still BLOWS UP at 10x
full notional — variance ruins you before the edge pays. Same trades, only sizing
differs. RIGHT SIZE: to risk 2% with a ~1.4% stop you use ~1.4x equity, NOT 10x.
10x leverage is a CAP/tool, never the bet size. Recommend 1% risk/trade on crypto
(DD still -40% at 1%; crypto is brutal). Code: backtest/money.py (trade_log +
simulate_account, modes full_notional / fixed_fractional). Tested.

DOUBLE-TOP/BOTTOM NECKLINE BREAK (scenarios/patterns.py, same limit-retrace exec):
  +0.111R mean, median +0.103R, 80% of top-10 positive, 538 trades. A REAL but
  SECONDARY edge (< confluence +0.26R) — confirms §11: trade the BREAK not the
  touch. support_resistance() exposes nearest swing-high/low + equal-level shelves.

## 14. Averaging-down verdict + net-exposure guard — 2026-06-09

20/20/20/40 AVERAGE-DOWN test (2y SOL, $1000, no leverage, same signals):
  single defined-risk @1x:      $622 (-38%), 34% win, -73% DD
  avg-down WITH hard stop @1x:  $879 (-12%), 82% win, -36% DD, worst -13.8%
  avg-down NO stop @1x:        $1185 (+18%), 94% win, -51% DD, worst -24.8%
  avg-down NO stop @3x lev:      $75 (-93%), 92% win, -94% DD, worst -65.9% *BLOWN*
VERDICT: the high win-rate is a LIAR — averaging down wins small constantly then
one trend erases it; survivable ONLY with a hard stop + zero leverage; lethal the
instant leverage touches it. The real fix for all of them is SIZING (single-entry
@1% risk made +51%, §13), not the entry style. Don't build it into the system;
documented as a tested warning.

NET-EXPOSURE GUARD (kudbee_quant/exposure.py): two-sided trading IS supported (open
trades keyed by symbol+timeframe, so 1h-long + 5m-short coexist as independent
trades). symbol_exposure/portfolio_exposure tally long/short open+pending brackets;
gross_risk=(nL+nShort)*risk, net_risk=|nL-nShort|*risk. paper_scan now SKIPS a new
trade if it would push a coin's GROSS risk over max_symbol_risk (default 2% at 1%/
trade). CLI `journal-exposure`; also in /api/journal. Tested.

## 15. Lab build-out + LONG vs SHORT scenario — 2026-06-09

LONG vs SHORT vs BOTH (top-10, 1h, validated, 0.04% maker, full history ~2014 trades):
  LONG  : 937 trades, +0.048R, 34% win, +45.0R total
  SHORT : 1077 trades, +0.224R, 41% win, +240.9R total
  BOTH  : 2014 trades, +0.142R, 37% win, +285.9R total
Read: this window was crypto-WEAK so SHORTS carried it; the point is the system is
SYMMETRIC and regime-adaptive (in a bull window longs carry). Two-sided is WHY it
stayed green while assets fell (cf. §13 SOL: +51% vs buy-hold -61%). Don't assume
shorts always win — regime-dependent. Lab now plots long/short/both equity curves.

NEW (all in main, tested):
- journal Prediction.source ("bot" vs "human"); j.source_record() + resolved_series().
  CLI `read-add` logs YOUR discretionary calls (scored apart from the bot). First
  human read logged: ZEC 1m short off daily-open rejection (453->446).
- Lab page additions (assets/js/lab.js, CSP-safe): long/short equity chart, live
  FORWARD track-record curve + bot-vs-human split (from /api/journal), position-size
  calculator, live exposure panel, exchange-fee venue picker (interpolates the
  measured fee curve). /api/journal now returns by_source + resolved_series +
  exposure + total_gross_risk_pct.

## 16. Edge-booster lab — what lifts expectancy, what HURTS — 2026-06-09

Tested ~12 entry filters across top-10 1h (11,465 trades, baseline +0.091R, 36% win):
WINNERS (real):
- HTF TREND FILTER (price vs 800-EMA agree): +0.141R (Δ+0.050), keeps 83%. Counter-
  trend signals were NEGATIVE (-0.146R). ROBUST: +0.054R/+0.046R in both split-halves.
  -> IMPLEMENTED as confluence_position(trend_align=True) + paper_scan(trend_filter=True),
     CLI --trend-filter, now ON in the forward Action (setup tagged "_tf").
- killzone (London/NY-brinks/macro): +0.144R (Δ+0.053), keeps 25%. Tino's sessions hold.
- WITH premium/discount (long in discount/short in premium): +0.151R (Δ+0.060), keeps 10%.
- strong confluence >=70%: +0.176R (Δ+0.085), keeps only 5% (confluence IS ~monotonic).
- STACKED trend+killzone +0.185R; trend+strong +0.210R; trend+Tue-Fri +0.271R (38%).
HONEST NEGATIVES (go AGAINST intuition — kept as findings):
- "near daily open <=0.5ATR" (mechanical): +0.014R (Δ-0.078) — HURTS. The bot blindly
  trading at the daily open is chop; the user's daily-open edge is the DISCRETIONARY read,
  not a mechanical proximity rule.
- "ADR room left <70%": Δ-0.025 — slightly hurts. EMA cloud / structure_dir agreement:
  ~0 effect (already baked into confluence). climax-vector-at-signal: only Δ+0.016.
SUGGESTIVE but data-mining risk (need walk-forward before trusting): day-of-week (Mon
-0.217R worst, Thu +0.256R / Tue +0.239R best), NY hours 1-4 (+0.18..+0.22R) vs 14/22/23
(negative). Tino's Tuesday/session lore shows up but DON'T hard-code yet.

PROJECT STATE: complete & validated-backward; forward paper proof accruing via the
hourly Action (top-10 majors, 5m/15m/1h/2h/4h, TREND-FILTERED). Everything in main: engine +
website + Live Signals + The Lab (interactive charts/calculator/venue/exposure/
forward-record) + API + TradingView indicator + alert->journal webhook + bias layer
+ TP1/TP2 partials + dollar sizing + double-top/bottom + S/R + net-exposure guard +
human-read scoring + HTF trend filter + research Vols 1-10. Ready to archive.

## 17. Overnight research harness — autonomous honest hypothesis testing — 2026-06-09

The user asked, before bed, for an overnight build that "spins up agents to find
out-of-the-box ways to raise the % / chances of our trades" so the algorithm is
stronger by morning. Built it the ONLY honest way: not by bolting on believed
"win-rate boosters" (the project's cardinal sin — §2), but as a repeatable worker
that TESTS candidate edges against the shipping baseline and records the verdict.

WHAT WAS BUILT:
- `scripts/overnight_candidates.py` — a registry of candidate edges, each a
  function `(df, scored, base_sig) -> (signal, size, overrides)`. Every candidate
  lives in execution / entry-timing / regime / sizing (where edge has historically
  been), NEVER "one more confluence factor". Seeded from two parallel research
  agents + my own; 30 candidates so far.
- `scripts/overnight_research.py` — the harness. Pools trades across the top-10
  majors, compares candidate vs the shipping baseline (1h, ≥50% conf + trend
  filter, 0.25-ATR limit, 1.5-ATR stop, 3R, maker), and runs a SPLIT-HALF
  robustness check. Verdict = WINNER (ΔR≥+0.015 AND both halves positive),
  SUGGESTIVE, NEUTRAL, HURTS, or THIN. Queue in `data/overnight_queue.json`,
  machine log in `data/overnight_results.json`, human report in
  `docs/research/overnight_findings.md`. Per-candidate try/except + parquet cache
  fallback so a bad candidate or network blip can't kill a cycle.
- `tests/test_overnight.py` — contract tests (every candidate well-formed; gating
  candidates are a strict subset of the baseline; evaluator returns an honest record).

FIRST-NIGHT RESULTS (baseline pooled +0.166R, ~1577 trades, top-10 1h):
TWO WINNERS (beat baseline in BOTH halves — promising, NOT yet shipped; forward
paper-proof required before they touch the default, per the honesty contract):
- `clean_trend_stack` +0.115R (h1 +0.203 / h2 +0.009), keeps ~51% of trades →
  +0.281R. Only trade when the 13/50/800-EMA stack has been monotonically ordered
  10 bars AND the 13/50 gap is widening (a clean, separating trend, not a braid).
- `highvol_bigtarget` +0.067R (h1 +0.014 / h2 +0.133), keeps ~48% → +0.233R. In
  the high-vol regime (top-40% ATR%), aim for 4R instead of 3R — volatile regimes
  run further. (Note: h1 thin; treat as suggestive-strong.)
DEAD ENDS this sweep (logged so we never re-test — §2 discipline): vol_regime_mid,
vol_contraction, relvol_participation (and its quiet A/B), shallow & deeper
retrace (≈neutral), fast/slow time-stop, lowvol_smalltarget, round_number_entry,
voltarget_size, size_by_confluence (HURT badly −0.103R), variance_ratio_trend
(HURT −0.086 — the textbook regime filter did NOT help here), skip_overextended.
Reinforces the project thesis: most clever ideas fail; the survivors are about
REGIME SELECTION and EXECUTION GEOMETRY, not new signals.

HOW IT RUNS OVERNIGHT: this branch runs the harness hourly via the Claude `/loop`
(Binance is reachable from the container, verified). Each cycle drains ~3 queued
candidates, an idea-agent appends fresh candidate ideas to a backlog, results +
report are committed to `claude/overnight-algo-research-plan-hyqzf6`. NOT merged
to main / no live-capital change — winners must clear forward paper proof first.
NEXT (queued, needs a small engine extension): path-dependent EXECUTION variants
the agents flagged as highest-leverage — ATR/chandelier TRAILING stop, time-decay
target, MAE "give-up" early exit. bracket.py currently does fixed stop/target/
tp1/time-stop only; add trailing + early-exit, then test the same honest way.

## 18. Project Edge: meta-labeling + execution engine + 6-layer memory — 2026-06-09

A full-stack build (user asked for "something major / new logic"). The honest
verdict is the deliverable: we built sophisticated, correct infrastructure, and it
told us the truth — the two headline ideas are NULLS at the validated config, and
the multiple-testing ledger says our overnight "winners" are probably luck. That
is the project working as designed.

WHAT WAS BUILT (all tested; 156 suite green):
- backtest/resolver.py — ONE shared trade resolver. bracket.py AND journal.py now
  delegate to it (resolution logic was duplicated -> drift risk between backtest &
  live). Pure refactor, behaviour identical.
- Path-dependent EXITS on the resolver (off by default): chandelier TRAILING stop,
  MAE give-up, time-decay target. Threaded through bracket_backtest; candidates
  exit_trail_3atr / exit_mae_giveup / exit_time_decay queued for the loop.
- ml/ : labels.py (meta-labels = did the trade reach target before the 1R stop;
  causal feature frame from votes+levels), cv.py (purged + embargoed walk-forward,
  Lopez de Prado), meta_model.py (GBT + interpretable logit, scored OUT-OF-SAMPLE,
  win-rate-beats-base gated by Wilson CI). scikit-learn added.
- memory/ : the 6 layers formalized — registry.py (L4 strategies as objects),
  working.py (L5 biases + open hypotheses), reflection.py (L6 regime + overfit
  alarms + failure rollup), testing_ledger.py (family-wide deflated/BH-FDR).
  scripts/reflect.py + scripts/meta_eval.py.

HONEST RESULTS (top-10, 1h, validated config):
- META-LABELING at the 3R target: WEAK/NULL. GBT OOS AUC ~0.55; gating at
  prob>=0.7 lifted win-rate +0.068 but the Wilson CI did NOT clear the base rate
  (n too small). Logit top features: -atr_pct, +pct_awr_used, +in_overlap,
  +v_emastack. Infra is reusable for other labels (e.g. 1.5R, expectancy-positive).
- EXECUTION EXITS: trailing (-0.024 to -0.035R) and time-decay (-0.040R) HURT
  pooled expectancy; the fixed-3R fat tail pays for the losers (consistent with
  §10/§12). MAE give-up at 1.0R is a no-op (that IS the stop); 0.8R queued.
- MULTIPLE-TESTING LEDGER (the big honest win): of 32 candidates logged, 4 naive
  winners, **0 survive family-wide BH-FDR**; highvol_bigtarget (h1 +0.014/h2
  +0.133) and clean_trend_stack (h1 +0.203/h2 +0.009) flagged UNSTABLE across
  halves. Expected false winners under pure noise ~1.6. => Treat ALL overnight
  "winners" as UNPROVEN; forward paper is the only proof. This directly corrects
  the earlier "2-4 winners!" enthusiasm.

LESSON (reinforces the whole project): more machinery did not manufacture an edge.
The durable wins are STRUCTURAL — no backtest/live drift (shared resolver), a
reusable meta-labeling/CV rig for honest future tests, and a memory spine that
re-grades every result under multiplicity so we never mistake luck for edge.

## 19. THE LEAD: meta-gating lifts expectancy, cross-asset — 2026-06-09 (do not over-trust yet)

After §18's nulls, fixed the approach and found the first real signal of the whole
build. THREE changes mattered: (1) LABEL on realized PROFIT (realized_r>0), not the
rare 3R tag; (2) measure on R-EXPECTANCY, not hit-rate; (3) significance-test it.

RESULT (GBT meta-model, purged+embargo OOS, top-10 1h, 1.5R bracket):
  gate prob>=0.60 -> take 34% of trades, expectancy +0.219R vs +0.093R base
  (lift +0.126R), permutation p=0.007 (beats RANDOM selection of the same size).
  Monotonic across thresholds (0.50->0.65 all significant). Beats even the
  shipping 3R config (~+0.16R).
CROSS-ASSET HONESTY CHECK (the one that kills fake edges): train on CRYPTO only,
apply to STOCKS (SPY/AAPL/NVDA/MSFT/TSLA/AMZN, rho~0.15): gate prob>=0.60 ->
+0.379R on 17% of trades, lift +0.313R, p_perm=0.001. THE EDGE TRANSFERS across
asset classes -> it is not crypto-regime luck; the model learned something general
about which confluence setups are high quality. Note: logit (linear) shows NO
lift -> the edge is nonlinear interactions (watch overfit; that's why we permission
-test + cross-validate).

STATUS: a genuine LEAD, validated BACKWARD across two uncorrelated asset classes
with significance. NOT yet proven: forward paper. NEXT: wire a meta-gated 1.5R
variant into the paper loop as a SECOND tracked strategy and accrue forward R
beside the baseline; only then does it earn live capital. Code: kudbee_quant/ml/
(labels realized_r, meta_model expectancy_gate + permutation p). CLI:
python scripts/meta_eval.py.

ANTI-RECURRENCE (so §18's "lucky winners" never happen again): the overnight
harness verdict now REQUIRES a bootstrap p<0.05 on ΔR (plus both-halves robust)
to call anything a WINNER; the memory testing-ledger re-grades the whole family
under BH-FDR. Luck no longer earns the word "winner".

## 20. KudbeeX live read — BB-upper rejection short (SOL) + the setup, recorded — 2026-06-09

The user supplied a REAL annotated trade (two screenshots) and asked to record the
setup so we can measure and adjust the logic. This is the §0 operating model in
action: human reads direction, machine records + scores it.

THE TRADE (logged: journal id 84dcb6ce, source='human', scored forward):
- SOLUSD Perp SHORT, 20x, real fill 66.43 @ 06/08/2026 22:10 (UTC-5), #32007241.
- Live at log: price 66.14, PnL +7.88% (20x), liq 76.77, position $410.73.
- Logged as SOLUSDT 1h short, entry 66.43, target 64.5 (then 62), structural stop
  ~68.1 (reclaim of the upper band — inferred; he didn't state an explicit stop).

THE SETUP (his words, distilled) — "Bollinger-upper rejection / stopping candle":
1. A STOPPING CANDLE prints ABOVE the BB basis (mid), up near the UPPER band
   (chart: BOLL 26,2 → mid 66.91, upper 68.06; price had run to ~68.3).
2. Two "REVERSE HAMMERS" at the top = inverted-hammer / shooting-star candles
   (long UPPER wick, small body, little/no lower wick); one was green.
3. The NEXT bar GAPS DOWN (lower open / first bid lower), prints a solid body with
   a long upper wick and ~no lower wick → sellers in control.
4. ENTER short on the OPEN of that confirmation bar.
5. Confluence stack he cited: MACD bearish (DIF 0.04 < DEA 0.17, hist −0.25); KDJ
   bearish (K 40.25 < D 49.06, J 22.62); order book 65% sell / 35% buy.

MECHANIZED FOR TESTING: scripts/overnight_candidates.py `bb_band_reject` — a
STANDALONE BB(26,2) rejection reversal (shooting-star@upper → short, hammer@lower
→ long), enqueued for the overnight harness so we measure honestly whether the
mechanical core beats the shipping baseline. (If it doesn't, the edge is in his
READ/timing, not the rule — consistent with the whole project; we keep scoring his
calls via source='human'.)

HONEST RISK NOTE (project duty, §13/§14): this is 20x leverage. A positive-edge
setup still BLOWS UP at high leverage — liq here is only ~16% away (76.77). The
trade is green and the read is clean; the flag is about SIZE, not the setup. The
documented stance remains ~1% risk/trade, leverage as a tool not the bet size.

## 21. KudbeeX 'fast-fail' early-exit theory — measured — 2026-06-09

His theory: with higher leverage, cut the loss small by EXITING EARLY if the trade
isn't going your way within the first few candles (keep a stop for a bad candle).
"You should know quickly if it's working." Tested on the validated 1h (his "1-3
minute" gut is a 1m idea; 1m is dead for us, §2 — the principle maps to the first
2-3 bars of whatever TF you trade). Built on the resolver's mae_giveup exit.

RESULT (top-10, 1h, ~2000 trades):
                              expR    win   avgLoss  worst   std
  baseline (1.5 stop/3R)     +0.158   38%   -0.99   -1.20   1.63
  show-me: not +0.5R by bar3 +0.113   38%   -0.76   -1.18   1.38
  show-me: not +0.3R by bar2 +0.116   37%   -0.74   -1.17   1.38
  tight 1.0 stop             +0.185   34%   -1.04   -1.30   1.78
  tight1.0 + show-me bar2    +0.175   34%   -0.92   -1.30   1.67
HONEST VERDICT (applying §20-era anti-luck discipline):
- The EXPECTANCY differences (~0.04R) are WITHIN NOISE (SE≈0.047 at n≈2000) — do
  NOT claim fast-fail raises return.
- What IS real + structural (not statistical luck): it SHRINKS the loss (avg loss
  -0.99 -> -0.76R) and cuts VARIANCE ~15% (std 1.63 -> 1.38). Edge/variance
  (Kelly-ish) is flat-to-better -> you can SIZE UP for the same risk-of-ruin. So
  this is a RISK-EFFICIENCY lever, exactly right for a leverage style — not a
  bigger-return edge.
- The TIGHT 1.0 stop raises expectancy but ALSO worst-case (-1.30R, gap-through)
  and variance -> it FIGHTS leverage safety. Keep the 1.5 stop + the show-me exit.
QUEUED for the full significance gauntlet (bootstrap p + both-halves): candidates
exit_showme, exit_tight_showme (scripts/overnight_candidates.py).

## 22. Leverage / risk-of-ruin math (2 research agents) + the SAFE-LEVERAGE answer — 2026-06-09

Two web-research passes (cited below) turned KudbeeX's "smaller losses → safer
leverage" intuition into computable math. Built kudbee_quant/risk.py (Kelly,
risk-of-ruin, Vince optimal-f, vol-target, perp max-safe-leverage) + tests +
scripts/risk_report.py. Per-trade MAE/adverse-move added to ml/labels.trade_outcomes
(measured ONLY while the position is open — bug fixed: was scanning the full window).

THE NUMBERS (validated strategy, top-10 1h, real distribution):
- mean +0.158R, std 1.63. Full Kelly f* ≈ 0.066 (m/s²). => trade QUARTER-KELLY ≈
  1.65% risk/trade. optimal_f 0.079 (a CEILING, never a target).
- **MAX SAFE LEVERAGE ≈ 9x** to keep P(liquidation) < 1% over the sample
  (liq_distance = 1/lev − MMR; fed REAL per-trade adverse-% excursions). 20x is
  ~2x above this ceiling — the ~5% liq buffer at 20x ≈ a normal bad-trade wick.

KEY HONEST + COUNTERINTUITIVE FINDING: the fast-fail show-me exit (§21) does NOT
raise the liquidation ceiling (both 9x). Liquidation is an INTRA-BAR wick event;
a close-based early exit can't prevent it. Fast-fail smooths the EQUITY CURVE
(std 1.63→1.38, MC ruin-DD 16.3%→15.1%) and lifts Kelly-safe size ~18% in theory,
but for LIQUIDATION safety only a tighter INTRA-BAR hard stop or LOWER LEVERAGE
works. So: size to ~quarter-Kelly (~1.6%/trade) and cap leverage ~8–9x, not 20x.

WHAT THE LITERATURE SAYS TO BUILD NEXT (encodable, queued/flagged):
- CONSTANT-VOL position sizing (Barroso-Santa-Clara; Moskowitz-Ooi-Pedersen): size
  ∝ target_vol/realized_vol — strongest, most-replicated Sharpe evidence; de-levers
  on vol spikes (the #1 perp survival behavior). NOTE: our harness judged
  voltarget_size as "HURTS" on RAW MEAN-R — the WRONG lens; it's a VARIANCE
  reducer. ACTION: add risk-adjusted metrics (Sharpe/maxDD/Kelly) to the harness so
  variance-reducers are judged honestly (next build).
- MAE-percentile stop (Sweeney): stop at ~85th pct of WINNERS' MAE (use our mae_r).
- Vol-expansion exit (Daniel-Moskowitz panic state): exit non-progressing trade if
  ATR_now/ATR_entry ≥ ~1.5-2.
- Kaminski-Lo theorem: stops add return only in MOMENTUM regimes, cost in random
  walk → gate aggressive exits by a trend filter. CPPI / drawdown floor for sizing.

SOURCES: Kelly (Wikipedia; Thorp f*=μ/σ²; MacLean-Ziemba-Blazenko frac-Kelly);
Vince optimal-f (Mathematics of Money Management); Kaminski & Lo "When Do Stop-Loss
Rules Stop Losses?" (JFM 2014); Daniel-Moskowitz "Momentum Crashes" (JFE 2016);
Barroso-Santa-Clara "Momentum Has Its Moments" (JFE 2015); Moskowitz-Ooi-Pedersen
"Time Series Momentum" (JFE 2012); Sweeney MAE; perp liq mechanics (MetaMask/Bybit).

## 23. Harness upgrade: risk-adjusted verdicts (Sharpe/DD) + the honest re-grade — 2026-06-09

Acted on §22's lesson: the overnight harness now records, per candidate, the
per-trade SHARPE (mean/std), return STD, and MAX DRAWDOWN in R — and adds a
RISK-REDUCER verdict (flat mean-R but std down >=5% AND Sharpe up AND drawdown
shallower). scripts/overnight_research.py evaluate() + findings table; tests added.

HONEST RE-GRADE (the discipline working a 2nd time — prevented over-claiming):
the hypothesis "we wrongly rejected variance-reducers on mean-R" did NOT survive
the proper risk-adjusted test:
  voltarget_size:    dR -0.052, dSharpe -0.010 (per-trade std 1.63->1.24, DD
                     -24.8->-20.1) — DD better but Sharpe flat-negative; NOT a win.
  exit_showme:       dR -0.060, dSharpe -0.025, DD -24.8->-30.9 (WORSE) — trades
                     more often, so cumulative drawdown deepens. NOT a clean reducer.
  exit_tight_showme: ~flat mean/Sharpe, DD -37.8 (worse).
LESSON: per-trade std reduction does NOT automatically improve Sharpe or cumulative
drawdown, because exits change trade FREQUENCY/sequence. CAVEAT (next step): true
vol-targeting's benefit appears in COMPOUNDED equity with position sizing, which a
per-trade-R harness can't fully capture — to test it properly, evaluate on the
sequenced/compounded equity curve (backtest/money.py simulate_account), not pooled
per-trade R. That is the honest next build.

## 24. KudbeeX weekly-cycle + NY-reversal market model (recorded) — 2026-06-09

Live read while the NY session opened (SOL ~65.8, −1.5% on the day; his short from
§20 @66.43 working, grinding toward 64.5). Recording his DISCRETIONARY market model
(this is the reasoning layer — the project's stated edge, §3):

THE MODEL (his words, distilled):
- NY session is "picking up the trend" BUT "New York is good for rehearsals — the
  NY reversal": the NY open often FAKES the prior direction then reverses. Don't
  assume the first NY move is the real move ("the fast move is the false move", §4).
- WEEKLY MARKET-MAKER CYCLE (classic Steve Mauro / BTMM, §4): "Mondays are always a
  false move"; a MIDWEEK REVERSAL is common (down day midweek, up the next); Fridays
  are often profit-running OR a managed price-increase into the close.
- Net live thesis: possible down day today, bounce tomorrow, Friday resolves
  (profit-take or markup).

CROSS-REFERENCE TO WHAT WE'VE MEASURED (honest, so we don't re-chase noise):
- Day-of-week (§16, edge-lab): SUGGESTIVE — Mon worst (−0.217R), Thu/Tue best
  (+0.24–0.26R) — but flagged DATA-MINING RISK; needs walk-forward before trusting.
- NY / Tuesday daily-open slices (§2): came back NOISE (too few events) as raw
  mechanical filters. The KILLZONE/session filter (§16) DID help (+0.144R, London/
  NY-brinks/macro) — so SESSION TIMING carries signal even though calendar slices
  don't.
- His model is a SEQUENCE/regime (Mon-false → midweek-reversal → Fri-resolve), not a
  raw day dummy — that's a DIFFERENT, untested framing. The causal features already
  exist to test it: build_levels computes `week_phase`, `cycle_phase` (MM weekly
  template), `day_of_week`, `killzone`, `in_ny`, `minutes_into_ny`.

STATUS: recorded as an OPEN HYPOTHESIS (not a believed rule). To test honestly would
require a walk-forward "week-phase reversal" study (does fading the Mon/early-week
move, or the first NY thrust, pay OOS?) run through the significance-gated harness
(§23) — NOT a hard-coded calendar rule (§16/§2 caution). Offered; do on request.
Meanwhile it stays in the HUMAN read layer: his live calls are scored via
source='human' (journal), which is the rigorous test of whether the READ has edge.

## 25. REAL-EXECUTION confirmation of the §20/§24 SOL short + measured FEE rate (cost-model calibration) — 2026-06-09

The §20/§24 SOL short was NOT paper — it was a REAL live position, and we now have
the broker contract details (BTCC SOLUSD Perp, 9x, all Market Orders = TAKER).
This closes the loop: the discretionary read (§20 BB-upper rejection short @66.43)
was executed, scaled out into the 64.50 tap, then FLIPPED LONG at the lows — the
exact "green-vector reclaim of the low" bounce play discussed live.

LIVE FILLS (broker truth, not the journal estimate):
- SHORT, position #32007241, opened 06/08 22:10:13 @ avg **66.43** (matches journal
  84dcb6ce / §20 to the cent). Closed in two green tranches INTO the 64.50 tap:
    · 1.98 SOL @ 64.98 — 06/09 09:32:58 — P/L +0.04419 SOL — fee 0.000891 — o/n 0
    · 1.79 SOL @ 65.19 — 06/09 10:21:11 — P/L +0.03406 SOL — fee 0.0008055 — o/n 0
  Gross realized ≈ **+0.0782 SOL (~$5.1 @ ~$65)**, zero overnight/funding fees.
- LONG flip, position #32015403 (catching the bounce off Psy-Lo 64.50):
    · 1.15 SOL @ 65.19 — 06/09 10:19:43 — fee 0.0005175
    · 1.01 SOL @ 64.70 — 06/09 10:34:16 — fee 0.0004545
    · 1.03 SOL @ 64.72 — 06/09 10:36:07 — fee 0.0004635
  (Scaled out of short and into long around the SAME 64.7–65.2 zone — textbook
  "test the low, reclaim, ride back up". Longs left OPEN at log; not yet a tracked
  bracket because no stop/target was set — offer stands to log a resolvable one.)

MEASURED FEE RATE (the calibration that matters):
- **Taker = 0.045% per side (4.5 bps).** Verified on ALL 5 fills: fee(SOL) =
  amount(SOL) × 0.00045 exactly (e.g. 1.98 × 0.00045 = 0.000891 ✓). Margin(SOL) =
  amount / 9 (9x), also exact — so these screens are internally consistent.
- **Round-trip taker ≈ 0.09%.**
- Code currently assumes `FEE_PCT = 0.0004` (config/validated_defaults.py) =
  0.04% round-trip MAKER. Real TAKER is **2.25× that**. The strategy's edge depends
  on MAKER (limit-retrace) fills; any time a leg fills via market/stop (taker), use
  0.09% round-trip, not 0.04%. This especially threatens the cost-sensitive 5m/15m
  forward scalps — a market-order stop-out costs more than the model books.
- OPEN ITEM: we do NOT yet have the exchange's MAKER rate (all 5 fills were Market
  Orders). Need ONE limit-order fill screenshot to confirm whether FEE_PCT=0.0004
  is right for the maker leg, or whether it should move. Until then 0.0004 is an
  ASSUMPTION, 0.00045/side taker is a MEASURED FACT.

FEE BUDGET (his question — keeping costs low / vouchers):
- These 5 transactions cost **0.003132 SOL total ≈ $0.20** @ ~$65. A **$20 voucher
  ≈ 100× that batch ≈ hundreds of fills of runway** at this size. Fees are NOT the
  bottleneck at current size; SLIPPAGE + taker-vs-maker discipline is. The cheapest
  fee saving is structural: prefer LIMIT (maker) entries — already what the
  validated strategy (§1) does — and avoid market-order exits where possible.

## 26. ZERO-FEE TradFi campaign = a strategic unlock for the validated edge — 2026-06-09

Signed up to BTCC's promo: **0 fees on ALL TradFi perpetual-futures pairs**, start
**June 1 2026 (UTC+8)**, end date TBD (announced separately). Eligible: metals
(Gold XAUUSD, Silver, Platinum, Palladium, Aluminum), energy (Brent UKOIL, WTI
USOIL, NatGas), **global indices (S&P 500, Nasdaq 100, Dow, Nikkei, DAX, FTSE)**,
forex (EUR/GBP/AUD/NZD-USD), and US stock tokens (NVDA, TSLA, AAPL, MSFT, etc.).
NOT crypto — SOL/BTC perps still pay the 0.045%/side measured in §25.

WHY THIS IS BIG (not hype — it resolves the project's central fragility):
- §1's verdict is blunt: the edge IS the execution, and **market-order/taker cost
  turns the strategy NEGATIVE.** Fees aren't a tax on the edge; near the cost line
  they ARE the difference between + and −. §25 then measured real taker = 0.09%
  round-trip on crypto.
- The validated walk-forward (§1) was run on 6 assets **including GOLD and S&P 500**
  (corr 0.00 to crypto — genuine diversification). Those are EXACTLY the instruments
  the campaign zeroes out.
- So: the campaign offers a venue where the validated strategy runs at **0 cost on
  assets it's already proven on.** That flips the §1/§25 cost fragility from a
  liability into a tailwind — and the maker-vs-taker discipline stops mattering on
  those pairs (even a market exit is free during the promo).

ALREADY-PRESENT ENABLER: the ingest layer has a **`YahooClient`** (ingest/yahoo.py)
that fetches these instruments TODAY — `GC=F`/`GLD` (gold), `^GSPC`/`SPY` (S&P),
`USO`/`CL=F` (oil), `EURUSD=X` (forex). No new data vendor needed to forward-test.

HONEST CAVEATS (so we don't over-rotate on a promo):
- The fee waiver is TEMPORARY (end date unknown). Treat it as a forward-test window
  and an edge while it lasts, NOT a permanent assumption baked into the model.
- BTCC's TradFi perp price ≠ the Yahoo underlying exactly (SP500 token vs ^GSPC,
  XAUUSD vs GC=F): use Yahoo for SIGNAL/LEVELS, execute on BTCC; expect basis.
- TradFi has SESSION GAPS / RTH hours (unlike 24/7 crypto) — the level/range logic
  (NY-date ranges, killzones) must be checked against equity/futures sessions before
  trusting it there.

BUILT (2026-06-09) — zero-fee TradFi forward-scan is LIVE:
- `RouterClient` (ingest/router.py) gives the journal + paper loop ONE client that
  routes by spec: bare/`binance:` -> Binance, `yahoo:` -> Yahoo. `TradeJournal` and
  `paper_scan` now default to it, so a `yahoo:GC=F` trade RESOLVES against Yahoo, not
  Binance (backward-compatible: bare crypto symbols unchanged).
- `paper_scan` tags TradFi trades `*_tradfi` (setup label) + "[TradFi 0-fee venue]"
  in the note, so the cost-free book scores SEPARATELY from the fee-paying crypto one.
- The hourly Action (paper-trade.yml) now runs a 2nd scan after crypto: gold (GC=F),
  silver (SI=F), S&P (^GSPC), Nasdaq (^NDX), Dow (^DJI), WTI (CL=F), Brent (BZ=F),
  nat-gas (NG=F), EUR/GBP-USD — **1h only** (validated TF, Yahoo-supported, dodges
  session-gap noise on sub-hourly bars), trend-filtered, one commit for both books.
- Seeded live: first scan logged 4 shorts (GC=F/SI=F/CL=F/BZ=F, ~50% conf, with-trend).
- Tests: `test_router_client_dispatches_by_spec`, `test_paper_scan_tags_tradfi_venue`.
NET-OF-FEE SCORING (BUILT 2026-06-09, follow-up now CLOSED): the journal scores
per-venue NET of fees. `venue_of(p)` routes by symbol spec (`yahoo:` -> tradfi 0-fee,
else crypto), `fee_r_of(p)` converts the round-trip fee to R via the SAME cost model
as backtest/bracket.py (`fee_pct * entry / risk`, +½ round-trip if TP1 banked), and
`net_outcome_r = outcome_r − fee_r`. Fee rates live in config (`VENUE_FEE_PCT`):
crypto = `TAKER_FEE_PCT` 0.0009 (the MEASURED §25 taker — conservative/honest),
TradFi = 0. `scorecard()` gained `net_expectancy_r`/`net_total_r`; new `venue_record()`
splits gross→net by venue; surfaced in `cli journal-score` + `/api/journal` (`by_venue`).
Tests: 6 in test_journal.py. NOTE: as of build, ALL 14 resolved trades are crypto
(net −1.015R vs gross −0.846R; fee 0.169R/trade) — the TradFi book is still OPEN, so
the "TradFi net≈gross" contrast can't be SHOWN until those resolve. The censoring-bias
caveat below still applies: these resolved crypto trades are fast stop-outs, NOT an edge
readout.
STILL OPEN (honest): TradFi session/RTH handling in build_levels is unverified
(NY-range logic assumes 24/7) — watch the `_tradfi` record for level-quality artifacts
before trusting it.

## 27. Session Relay Protocol — one chat = one audited PR, with a handoff baton — 2026-06-09

Adopted a development PROCESS spine to match the memory spine. The container is
ephemeral, so we now treat each chat as ONE reviewed unit of work and make the
handoff an audited artifact, not trust. Full spec: `docs/SESSION_PROTOCOL.md`.

THE LOOP (human-triggered, auditor-GATED merge):
- New chat: SessionStart hook surfaces the baton (`docs/HANDOFF.md`) → `/handoff-audit`
  spawns an INDEPENDENT auditor subagent that reviews the PREVIOUS chat's PR diff
  vs. its claims (over-claiming, scope creep, untested assertions, security), runs
  tests, writes `docs/audits/<branch>.md`, and emits PASS/CONCERNS/FAIL.
- Merge of chat N's PR is GATED on chat N+1's audit (PASS → merge → sync main →
  start next branch). Nothing lands on `main` unreviewed.
- Chat end: `/closeout` asks the handoff questions, updates memory, opens exactly
  ONE PR, and writes the baton for the next chat (next branch + scope + risks).

WHY (the thesis applied to process): the significance gate + multiple-testing
ledger exist so we never mistake luck for edge. This is the SAME instinct applied
to CODE — an independent auditor on every handoff is the significance gate for the
dev process. CI (`ci.yml` tests) is the floor; the audit is the ceiling.

DECISIONS (his calls): auditor-GATED merge; auditor = in-SESSION subagent (no
API-key secret needed — recommended for the human-triggered, non-autonomous flow);
codified protocol he triggers (skills + hook), not a fully autonomous worker. A
CI-based audit Action (needs ANTHROPIC_API_KEY) was deliberately deferred — only
worth it if we later go autonomous.

INVARIANTS: one open PR at a time (don't start the next branch until the prior PR
merges + main syncs — prevents conflicting branch stacks); the baton is the single
source of truth for "what's next"; memory is read first, every session.

BOOTSTRAP NOTE: work BEFORE the introducing PR (§24–§26) was merged direct to
`main` pre-protocol; the one-PR-per-chat + audit-gate rules apply from that PR on.

STANDING REPLY FORMAT (his ask, now in `CLAUDE.md`): every working reply ends with
a **Summary** (what was actually done — honest, with test/commit state and anything
skipped) and a **Next** (the exact concrete action he should take next, recommended
default first). Honesty over optimism — surface failures in the Summary, don't bury.

## 28. A stale baton causes DUPLICATE builds — keep the baton current — 2026-06-10

Two parallel chats BOTH built net-of-fee scoring (§26 follow-up): an earlier chat in
PR #3 (`claude/handoff-audit-fee-scoring-p0yg4n`, fee constants `CRYPTO_FEE_ROUNDTRIP
=0.0008` assumed maker, logic in a new `journal/fees.py`) and this chat in PR #4
(`venue_of`/`fee_r_of`/`venue_record` in `journal.py`, crypto = MEASURED §25 taker
`0.0009`). PR #4 merged first; PR #3 was closed as superseded. ROOT CAUSE: the baton
(`docs/HANDOFF.md`) still listed net-of-fee as the open NEXT scope after PR #3 had
already built it — so a second chat picked up the same scope. This is the exact
"branch-stack tangle" §27's invariant warns about, realized.

LESSON (process): the baton is only useful if it's CURRENT. `/closeout` MUST flip the
scope the moment work lands; a chat that merges its own PR (as PR #4 did, user-
authorized) must update the baton in the SAME turn, or the next chat re-does the work.
When two PRs target one scope, prefer the one with the MEASURED input (taker 0.0009 is
a §25 fact; 0.0008 maker was an assumption) and the wider surface, close the other with
a comment, don't silently abandon it.

BUILT (net-of-fee, §26 now CLOSED): `VENUE_FEE_PCT` in config (crypto taker 0.0009 /
TradFi 0); journal `scorecard()` net columns + `venue_record()`; `/api/journal`
`by_venue`; `cli journal-score` per-venue gross→net line. 6 tests. STILL OPEN: all 14
resolved trades are crypto (TradFi book open) so the "TradFi net≈gross" contrast can't
be SHOWN yet; and the `FEE_PCT 0.0004` maker vs `0.0009` measured taker contradiction
needs one real limit fill to settle (net-crypto is conservative until then).

---

## 29. TradFi session/RTH audit: stub-day levels WERE artifacts (now fixed) + the false-fill journal bug — 2026-06-10

The §26 watch-item ("does `build_levels` survive TradFi session gaps?") is now
VERIFIED — the suspicion was CORRECT, on three fronts. All three fixed, 183 tests.

**1. Stub-day level poisoning (TradFi-only, CONFIRMED + FIXED).** Globex futures
days group on NY/UTC calendar dates, so the Sunday-evening reopen forms a ~6-bar
"day" (holidays similar). Measured on CL=F 1h: ADR depressed **17%** (4.08 vs 4.89
honest), and Monday's floor pivots + PDH/PDL derived from the Sunday stub — feeding
the LIVE confluence votes `v_pivot` and (via sweeps) `v_sweep`. FIX:
`complete_period_mask()` (context/calendar.py) — a day informs prior-day levels
(ADR `_per_date_range_avg`, floor pivots in `levels/builder.py`, PDH/PDL in
`context/mm_cycle.py`) only if its bar count ≥ 0.5×median; stub-day bars inherit
the last FULL day's levels. **Provably a no-op on 24/7 crypto** (test pins exact
equality with the naive computation), so the validated §1 behavior is untouched.
Verified on real CL=F: ADR 4.08→4.81; Monday pp == Friday (H+L+C)/3 exactly.

**2. Yahoo synthetic "tick row" (TradFi-only, FIXED).** While the market is open,
Yahoo's chart API appends a last-quote pseudo-bar (o=h=l=c=last trade, timestamped
at the last TRADE time, off the interval grid). It flowed into `build_levels` as a
real bar — the live signal was computed ON it (degenerate range → slightly
depressed ATR → tighter stops than validated). FIX: `YahooClient._parse` drops a
trailing row whose spacing from the previous bar is sub-interval (granularity from
the payload's `dataGranularity`; unknown granularity = conservative no-drop).

**3. Pending-limit FALSE-FILL bug (ALL venues, FIXED).** Seconds after a scan logs
a pending limit, no completed bar ≥ `created_at` exists, `_evaluate` returned
"open" for the empty window, and `check_open` stamped `filled_at` — a fictitious
instant fill. **24 of the journal's bracket trades carry such stamps** (filled_at
within ~seconds of created_at), including 2 in the contradictory state
`status=pending` + `filled_at` set (pending↔open oscillation). Because the fill is
RE-derived from bars on every later run, final hit/miss outcomes self-corrected —
the rot was state/timestamps, not R. FIX: empty window + pending → stays pending
(or **cancelled**, not "miss", if the fill window lapses bar-less — matters for
TradFi limits logged into a closed session); fills now stamp the fill BAR's
timestamp, not wall-clock. DATA CAVEAT: pre-fix `filled_at` values in
`data/journal.json` (≤ 2026-06-10) are unreliable as fill TIMES; statuses are
fine. Do not "clean" the journal manually — the hourly bot owns it.

**Still OPEN / known limitations (documented, NOT fixed — judged minor):**
- Wall-clock horizons: `deadline_days` / `fill_deadline_days` tick through closed
  TradFi sessions (a Friday-evening limit can cancel over a weekend unfilled).
  Shrinks the TradFi sample; doesn't corrupt outcomes.
- Weekly levels: builder's `_week_id` uses W-SUN periods, so Sunday-evening Globex
  bars count into the PRIOR week's AWR/PWH/PWL (features.py's `weekly_open` uses
  the Sun-18:00-ET anchor and is already correct). Small effect (6 bars vs ~115).
- FVG votes can form across session gaps (a weekend gap looks like a giant FVG);
  ATR spikes on the first bar after a gap (true-range vs Friday close) → wider
  stops on Sunday/Monday entries. Both are "real price gap" judgement calls.
- GitHub cron throttling: the "hourly" paper Action actually fires every ~2-4h
  (all runs succeed; GitHub schedule delay). Resolution latency only — the bar
  replay re-derives everything — but stale marks persist between runs.

## 30. §28 RECURRED — parallel chats built the same scope again; gate held this time + complementary TradFi findings — 2026-06-10

THE RECURRENCE: two parallel chats both worked the baton's "TradFi session/RTH"
scope. One shipped PR #5 (`complete_period_mask` + Yahoo tick row + false-fill
fix, 3 defects); this chat (`claude/handoff-audit-hvuuab`) independently verified
the same artifacts on live data and built an ALTERNATIVE fix (exchange trade-date
regrouping, NY+6h Globex boundary, opt-in flag). Difference from §28: the
duplicate was caught BEFORE this chat opened its PR — PR #5 was independently
audited (PASS, incl. live-data cross-validation of all four measured artifacts)
and merged through the gate; the trade-date alternative was REVERTED (preserved
in git history, commit `ae9463b`) — one mechanism on main, not two. Per §28:
wider surface won.
LESSON (new, beyond §28): check `list_pull_requests` for an open PR covering your
scope BEFORE building, not at closeout — this chat only discovered PR #5 when
`/closeout` listed open PRs. The baton can't warn about a chat that hasn't closed
out yet; the open-PR list can.

COMPLEMENTARY MEASUREMENTS (this chat's verification, beyond §29's; full report
`docs/research/tradfi_session_levels.md`):
- Monday stub pivots were off by **0.15-4.0 ATR** vs Friday-based (GC/SI/CL/EUR/GBP);
  re-scoring with the two stub-fed votes zeroed flipped **40-75% of Monday
  `_tradfi` signals** (GC=F 16/40, GBPUSD 6/8) — Mondays ≈20% of signal days. So
  pre-fix Monday `_tradfi` journal entries are the taint hotspot.
- **FX dead votes (still OPEN, not in §29):** Yahoo FX 1h volume is ALL ZERO →
  session VWAP is NaN and PVSRA can never fire → `v_vwap`/`v_vector` are silent
  0s for EURUSD/GBPUSD. FX confluence is capped at 8/10, so the 50% gate is
  effectively stricter for FX. Conservative skew; fix = per-venue n_factors or
  accept.
- **Stale-cache transient (from the PR #5 audit):** `~/.cache/kudbee_quant`
  (TTL 86400s) can serve PRE-fix frames up to a day after the fix merged. CI
  runners are fresh → live bot unaffected; local runs may briefly disagree.
- Indices (^GSPC/^NDX/^DJI) were verified CLEAN pre-fix (no stubs; asian/brinks
  NaN degrade to zero votes) — the artifact was futures+FX only.

## 31. Taint audit VERDICT: the pre-fix `_tradfi` book is CLEAN at the signal level + 11-symbol universe expansion — 2026-06-11

The §30 "pre-fix Monday entries are the taint hotspot" worry RESOLVED by replay
(`scripts/taint_audit.py`, report `docs/research/tradfi_taint_audit.md`): all 8
pre-fix `_tradfi` entries (created ≤ PR #5 merge, 2026-06-10T14:59Z) re-scored on
their signal bars under fixed vs pre-fix levels (mask monkeypatched off at both
import sites; patch verified to bite — 92/600 GC=F Monday bars shift pivots, ADR
−2.1%). **Result: 0 TAINTED — vote-for-vote identical both ways on all 8.**
Mechanism: the TradFi book only started Tuesday 06-09; all 8 entries are Tue/Wed,
whose prior-day pivots/PDH-PDL come from FULL sessions — the Monday hotspot never
coincided with a logged trade. ADR bias couldn't flip signals (ADR feeds
`adr_high/low`, which carry no confluence vote). The one profitable pre-fix trade
(SI=F +3R) is CLEAN; the forward record needs NO exclusions.

CAVEAT (recorded, not actioned): 3 of the 8 (all −1R misses) score 40% < the 50%
gate on completed bars under BOTH variants — their signals existed only in the
bot's live view (§29 tick row, since fixed, and/or legitimate mid-hour bar state,
which is still today's behavior). Replay cannot separate the two. They stay in
the record — excising reproducible losses would be survivorship cleanup.

UNIVERSE +11 (user-approved, §30 probe): `HG=F PL=F PA=F ZW=F ZC=F ZS=F ZN=F
ZB=F SB=F KC=F CC=F` added to the hourly 1h TradFi scan (CT=F excluded — broken
feed). All 11 smoke-tested end-to-end (600×1h fetch → build_levels →
confluence_score). UNPROVEN forward — softs (SB/KC/CC) are RTH-like with bigger
session gaps; expect more §29-style edge cases there. Watch, don't trust.

Protocol note: the audit gate has now held TWO PRs in a row (#5, #6 — reports in
`docs/audits/`). §30's blemish corrected in passing: the Monday-flip range's
honest lower bound is ~33% (SI=F 13/39), not 40%.

## 32. Branch-sweep verdict: no journal data lives outside `main` + the salvage lesson — 2026-06-12

User worry ("trades are out there on other branches") DISPROVED by ID-level
check: every remote branch's `data/journal.json` is a strict, stale SUBSET of
main's (0 unique trade IDs across all 11 `claude/*` branches). The bot pushes
only to main; branch copies are snapshots from their fork point. Don't re-check
journals on branches — check main.

SALVAGE LESSON (tested): the zcash branch's "finished" dashboard (commit
`6632c48`, claimed working + "183 tests pass") was wired to IMAGINED API field
names — scorecard `n_resolved`/`n_wins` (real: `n`/`hits`), counts `win`/`loss`
(real: `hit`/`miss`), `resolved_series` as numbers (real: dicts with `.r`) —
and had zero HTML escaping. It would have rendered zeros/NaN in 3 of 6 panels.
Its tests passed because it ADDED none. Rule: salvaged work from a parallel
chat gets re-verified against the live API contract before shipping; "tests
pass" means nothing if the diff has no tests. (Fixed version shipped with a
regression guard pinning the real field names: `tests/test_dashboard.py`.)

Branch hygiene facts: this remote-exec environment CANNOT delete branches
(403 — push scoped to the session branch; GitHub MCP has no ref-delete).
Deletions must be done from the GitHub UI. Verified safe to delete (merged or
content-confirmed-in-main): handoff-audit-hvuuab, hello-1lje1b,
overnight-algo-research-plan-hyqzf6, sol-short-position-0eytax,
fable-5-release-review-mow58s, handoff-audit-fee-scoring-p0yg4n,
handoff-audit-xtn2bz. Held for salvage: zcash-backtest-orderbook-shjg5o
(dashboard source — delete after the salvage PR merges),
crypto-confluences-research-cxrtp3 (research Vols 7–10),
website-design-seo-067ci3 (site pages),
market-trading-tools-analysis-l2rnr1 (29 ahead; headline content in main but
not commit-by-commit verified).

## 33. Per-factor trace/replay layer exists — and replay pct ≠ live-edge pct, now visibly — 2026-06-12

The confluence stack is now introspectable without forking it:
`confluence/trace.py` decorates `factor_votes()` with per-factor labels /
human-readable details (parity with `factor_votes`/`confluence_score` is
pinned by test — `tests/test_trace.py`), `replay.py` replays any journal
bracket bar-by-bar (read-only, 600-bar warmup matching the live scan), and
they're surfaced three ways: `GET /api/trace/{spec}`, `POST /api/sandbox/trace`
(UNVALIDATED what-if: EMA spans 2..2000 + factor subset + display gate — pure
compute, never journals), `GET /api/replay/{trade_id}`, the `trade-flow.html`
node-graph page, and the `trade-trace` CLI. `safe_spec()` was added because
`safe_symbol()` drops the `yahoo:` prefix — meaning **`/api/signal` was always
crypto-only** (left unchanged deliberately; use `/api/trace` for TradFi).

LESSON (the §29/§31 recompute gap is now per-trade visible): replaying
0bee2b4a (YAHOO:CL=F, logged at ≥50% confluence live) recomputes to **20% at
the SIGNAL bar** from refetched Yahoo data. Replay output is for studying
factor EVOLUTION around a trade, not for re-verifying the entry gate — never
read a replay pct as the live-edge pct. The caveat ships in every replay
response/CLI footer; keep it there.

## 34. Hosting architecture: the host is a disposable MIRROR; the repo journal stays the record; alerts travel via a create-only inbox — 2026-06-12

> **SUPERSEDED on hosting (§80, 2026-07-02):** the host is now **Fly.io**; Render was
> retired and `render.yaml` deleted. The mirror/inbox architecture below still stands.

DECIDED (user, 2026-06-12): Render **Starter** ($7/mo, `render.yaml`) hosts the
FastAPI app. Free tier was rejected for a measured reason: 15-min idle
spin-down + 30-60s cold start would drop TradingView webhook POSTs (TV doesn't
retry). Verified pricing 2026-06-12, not assumed.

THE ARCHITECTURE FACT (honor this; don't "improve" it):
- The hosted app's checkout is **ephemeral and disposable** — auto-deploy on
  every push means every hourly journal commit redeploys it. That is the
  *feature* that keeps the dashboard fresh: the checkout IS the data store.
- Therefore the host must NEVER be treated as a source of journal truth, and
  must never push `data/journal.json` (bot-owned, §29-era rule stands).
- TV alerts reach the scored record via `data/alert_inbox/` (alert_inbox.py):
  the host commits one **create-only, content-hash-named** file per alert via
  a Contents-RW-this-repo-only PAT — unique paths can't race the bot — and the
  hourly Action's `ingest-alerts` step drains them into the journal
  (`source="human"`, `inbox=<id>` note marker = idempotency). `"inbox": false`
  in the `/api/alert` response means the alert is host-local only and WILL be
  lost on the next redeploy.
- The Action's commit step now stages `data/alert_inbox` too and does
  `git pull --rebase` before push (an alert landing mid-run would otherwise
  bounce the push).

Verified locally (200/200 tests; uvicorn live: fail-closed 503 / 401 / logged
pending; ingest CLI idempotent end-to-end from a temp dir; repo journal
untouched). UNPROVEN as a live deployment until the Render service exists —
the smoke-test for that is in `docs/HOSTING.md`.

## 35. Execution-sweep over the first 102 live signals: NO entry tweak rescues this week's signal; fees poison the 5m book — 2026-06-12


Research (chat artifact, read-only; refetched bars + the shared
`backtest/resolver.py`, journal semantics mirrored exactly — sanity check:
**81/81 resolved+cancelled trades reproduced their logged outcome**, zero §33
drift this time). Sample: 102 brackets, 2026-06-09 → 06-12. CAVEATS FIRST:
3.5 days, ONE regime (June-9 alt-short wave then reversal), trades heavily
correlated, all in-sample — this is hypothesis-generation, NOT validation.

- **Miss autopsy (61 misses):** 38 were simply wrong (never +0.5R). But 13 ran
  ≥+1R unbanked (7 of them ≥+2R with a 3R target), and **19 hit the stop and
  then ran to the original 3R target anyway**. The pain is exit/banking, not
  entry timing.
- **Entry-slider sweep** (retrace 0→0.60 ATR, market entry, stop 1.0→3.0 ATR,
  layered halves): EVERY variant is net-negative. Filling MORE (market,
  retrace 0/0.10 — the "layer in sooner" idea) is monotonically WORSE
  (−51R net at retrace 0 vs −34R current); only a DEEPER pullback gate
  (0.60 ATR: −7R net, +2.4R gross on 79 fills) approaches breakeven. Wider
  stops also did NOT pay despite the 19 stop-then-ran trades (3R target moves
  away faster than the stop saves). Execution tweaks shuffle the loss; they
  cannot manufacture edge the signal doesn't have this week.
- **Attribution:** 5m crypto book −18.6R net over 31 fills with **~0.24R/trade
  burned in fees alone** (tiny 5m ATR ⇒ huge fee in R) — structurally
  fee-poisoned at FEE_PCT 0.04%/side. TradFi 1h −10.0R (June-11 FX/grain
  shorts). Confluence level did NOT rank edge (60% bucket WORSE than 50%;
  70/80 n too small to read).
- **Unbuilt but proven feasible:** the "sliders → instant re-backtest over
  saved live trades" loop the user wants — this analysis IS that engine
  (recover ATR from `|signal−entry|/0.25`, rebuild brackets, shared resolver).
  Queued as the Execution Lab scope; TP1 partial-banking is the variant the
  autopsy says to test first.

## 36. REGISTERED HYPOTHESIS — fading the signal was net-positive this week, but NOT significant — 2026-06-12


User's idea (the right way around): if "layering in sooner makes it worse,"
the signal may be marking exhaustion — confluence clusters where the crowd
decides price is shifting, and in a macro uptrend those counter-moves are
continuation fuel. Tested on the same 102-signal engine as §35 (flip
direction, identical 0.25-ATR-retrace/1.5-ATR-stop/3R bracket, same fees):

- **FADE everything: +8.7R net (88 fills, +0.10R/trade)** vs −34.3R as traded.
  Robust to execution choice in-sample (market entry +7.5R, 2.5-ATR stop
  +9.3R, fade-only-5m +0.22R/trade, fade-only-60%-bucket +0.18R/trade).
- **Asymmetry lesson:** a −34R book inverts to only +9R, not +34R — the
  3R:1R bracket geometry doesn't mirror and fees hit both sides. "It's
  losing" does NOT mean "the inverse wins big."
- **Significance — the gate FAILS:** naive t=0.55; clustered by 6h scan
  window (simultaneous signals = one market bet) only **12 independent-ish
  bets**, t=0.73, cluster bootstrap **P(no edge) ≈ 23%**. One regime (the
  June-9 alt flush → V-reversal). And inversion-after-seeing-the-loss is the
  textbook in-sample trap.
- **Honest test = forward, not backward:** run a SHADOW FADE BOOK — the
  hourly scan also logs the mirrored bracket of every signal under its own
  setup tag (paper, journal-scored like everything else) and let live data
  accumulate. Sharper variant worth tagging: fade only signals OPPOSING the
  macro (HTF) trend. Needs a small bot change ⇒ its own PR + user sign-off;
  queued with the Execution Lab.

**§36 ADDENDUM — OUT-OF-SAMPLE VERDICT (same day): the blanket fade FAILS.**
Re-ran the journal test (reproduces exactly: orig −34.3R / fade +8.7R), then
took the fade rule to data it had never seen — history strictly BEFORE
2026-06-09 (15m ~31d, 1h ~4mo, 4h ~8mo), 10 journaled coins + 6 never-traded
coins (LTC/BCH/TRX/NEAR/ATOM/UNI) + 4 TradFi, same gate
(`confluence_position(min_pct=.5, trend_align=True)`) and same execution via
`bracket_backtest` (0.25-ATR limit/12-bar window/1.5-ATR stop/3R/72-bar
time-stop, fee_pct 2×FEE_PCT): **fade positive in only 16/52 symbol-TF cells
(pooled ≈ −500R); the ORIGINAL is positive in 39/52** — consistent with its
§1 validation. Last week's fade win was the June-9 V-reversal regime, not an
edge. HYPOTHESIS REJECTED as a blanket rule; shadow fade book is now
OPTIONAL/low-priority. Real watch-item found instead: **journaled crypto on
1h was orig −91.9R / fade +89.8R over the recent ~4 months** — possible edge
DECAY on the 1h crypto book recently (regime-dependence, §22-style honesty:
n large but one window; check again as forward data accrues). Full grid:
chat artifact `oos_fade_test.csv`.

## 37. 5m crypto book PAUSED — forward-confirmed fee drag — 2026-06-13

Live-trades check since the §35/§36 review (journal grew 102 → 143). The
**clean, mechanical** finding repeated forward: over the 35 resolutions on/after
2026-06-12 the **5m crypto book was gross-FLAT (+0.0R over 16 trades, 4/16 wins)
but net −3.2R** — losing only to fees, not direction (~0.20R/trade fee bite at
the measured 0.045%/side taker; tiny 5m ATR ⇒ huge fee in R, exactly the §35
attribution). The book is structurally fee-poisoned: it cannot win net at taker
cost because the per-trade fee in R is on the order of its edge.

DECISION (user-approved 2026-06-13): **dropped `5m` from the crypto
`--intervals` in `.github/workflows/paper-trade.yml`** (now `15m 1h 2h 4h`).
TradFi was already 1h-only. Open 5m trades are left to resolve naturally on the
next hourly runs; only NEW 5m signals stop. This is an EXECUTION/cost change, not
a strategy-default change (§1 untouched). Re-enable only if a structurally
cheaper fill (real maker/limit, or a 0-fee venue) changes the math — one real
LIMIT fill would also settle the standing maker-vs-taker fee question (§25).

Other deltas from the same check (context, NOT validation — ~5-day, one-regime,
correlated sample): since-06-12 was −15.0R gross / ≈−21.2R net, 5/35 wins (14%),
all bot. 1h since 06-12 was −6R but mostly TradFi grains (ZW/ZC/ZS/ZB); 1h-crypto
was only −2R (2 trades) — too small to confirm or refute the §36 1h-decay
watch-item either way, so it stays a watch-item. Whole-book record now: crypto
n=89 hit 20% exp −0.212R→net −0.411R; tradfi n=18 hit 6% −0.778R. Open book had 0
trades past deadline (resolver keeping up); 5 aging 06-09 alt-shorts still inside
their 6–12d windows. Journal left untouched/uncommitted during the check.

## 38. Live order-placement subsystem BUILT — maker-only, double-gated (untested live) — 2026-06-14

The real order path behind `require_live_enabled()` now exists (PR #14 shipped
only the stub that raised). It is **logic-complete and hermetically tested, but
has NEVER placed a real order in production** — treat as unproven live.

- **`execution/exchange.py`** — `ExchangeClient` Protocol + native HMAC-SHA256
  signed `BinanceBrokerClient` (plain `requests`, matching `ingest/binance.py`;
  ccxt deliberately NOT taken — it can slot behind the Protocol later). Keys read
  from env only (`BINANCE_API_KEY/SECRET`, `BINANCE_TESTNET`), never logged;
  construction is lazy so a missing key only fails at call time. Symbols pass the
  same SSRF-safe `parse_spec` whitelist before any URL use.
- **MAKER-ONLY by construction.** The order primitive is Binance `LIMIT_MAKER`;
  there is intentionally **no** market-order method. This is the §25/§1 discipline
  enforced in code: the venue rejects rather than fills as a taker if the limit
  would cross, so the bot can never accidentally pay taker. (This is also the path
  that, on a first real fill, finally settles the standing maker-rate open item
  from §25 — `FEE_PCT 0.0004` maker assumption vs `0.0009` measured taker.)
- **`execution/killswitch.py`** — `MAX_DAILY_LOSS_USD` checked before every live
  submit; sums only TODAY's (UTC) realized **live** losses via an honest R→USD
  bridge (`net_outcome_r × position_size_usd × |entry−stop|/entry`). Paper/legacy
  trades (no `position_size_usd`) value at $0 and don't move it.
- **`execution/live.py`** — `submit()` = gate → kill-switch → concurrency cap →
  size (`min(req, MAX_POSITION_SIZE_USD)`) → rest maker limit → journal as
  `mode="live"`, `status="pending"`, with `exchange_order_id`. `poll()` stamps
  `filled_at` from the **venue clock, not bar time** (avoids the §29 fictitious
  fill); `cancel()`/`reconcile()` round it out. Stop/target *resolution* still
  flows through the shared OHLCV resolver, so live and backtest never disagree.
- Paper remains the default; `build_executor()` returns live only when both flags
  are set AND (at submit) real keys exist. 24 new no-network tests (fake exchange);
  suite 259 passed / 5 skipped; ruff clean. §1 / `FEE_PCT` untouched; no
  journal/alert_inbox edits; no secrets. NOT wired into the hourly Action (that
  stays the documented opt-in). Doc: `docs/LIVE_TRADING_SETUP.md` (rewritten;
  testnet smoke-test runbook included).

## 39. New-signals audit — 3 signals built opt-in & validated; meta-gate lift is near the noise floor — 2026-06-14

Extended the entry system with genuinely-missing signals (NOT re-adding the 5
removed votes), each opt-in/OFF and validated on real 1h data (top-10 majors,
8000 bars, canonical bracket). Branch `claude/confluence-new-signals-audit`.
Honest, mixed-to-negative outcome — kept as infrastructure, NOT enabled live.

- **Signal #1 taker delta / CVD / delta-divergence** (`levels/delta.py`, derived
  from `taker_buy_base` which `ingest/binance.py` parsed then DROPPED — now kept).
  As a `confluence_position(delta_align=)` FILTER it **fails OOS** (+0.019R→−0.009R,
  helps in-sample only — same failure mode as the 5 removed votes). As meta-model
  FEATURES it **passes** the GBT expectancy-gate (flips to significant p=0.0073,
  +0.094R best-threshold). Linear model sees nothing → nonlinear/tail-only.
- **Signal #2 per-session volume profile** POC/VAH/VAL/naked POC
  (`levels/volume_profile.py`, opt-in in `LEVEL_COLUMNS` via `OPTIONAL_LEVEL_COLUMNS`).
  Proximity FILTER is **inconclusive** (lifts OOS +0.057R but DEGRADES in-sample and
  halves trades — regime-dependent). FEATURES pass the gate but **near-boundary**.
- **Signal #3 killzone gate** (`confluence_position(killzone_gate=)`): **FAILS OOS**
  (+0.019R→−0.067R). The hour map is the real find: **in-killzone hours +0.021R vs
  OFF-hours +0.102R (~5×)** — 16h UTC is one of the best hours and is OFF-killzone;
  06h is a weak killzone hour. The FX London/NY/Brinks folklore does NOT hold on a
  24/7 crypto book. (Engine walk_forward disagreed — killzone helped the always-in
  Sharpe — but the bracket is what we trade; resolved to the bracket = discard.)
- **KEY meta-lesson:** the GBT expectancy-gate baseline sits at p≈0.064 (right at the
  boundary), and BOTH Signal #1's delta features AND Signal #2's vp features tip it to
  ~p=0.005 with a near-identical best gated expectancy (~0.329R). Two unrelated feature
  sets landing in the same place = the marginal lift is **small and near the noise
  floor**, not a banked edge. Don't enable in live gating on one window — forward-test.
- **60% confluence band:** the stale −31R figure does NOT reproduce — OOS the ~0.60
  band is **+0.25R (net-positive)**, one of the better bands; `delta_align`/killzone
  do not rescue it (they hurt it). This independently **corroborates PR #17's
  near-miss autopsy** (don't drop the 60% band — it's net-positive OOS).
- Files: 3 opt-in modules behind `config/features.py` flags (default OFF) + 3
  `confluence_position` filter params (default OFF); validation scripts under
  `scripts/validate_*`; per-signal reports under `docs/research/signal-{1,2,3}-*.md`.
  No live-config change. Defaults §1 / `FEE_PCT` untouched.

## 40. Admin/investor dashboard overhaul — login gate + Tailwind + curated runner — 2026-06-15

Front-end re-haul (this chat's PR, branch `homepage-admin-dashboard-redesign`).
User-confirmed scope: shared-password login now (no email/DB yet), a curated
(non-RCE) test runner, and Tailwind via a compiled build step.

- **Auth (`kudbee_quant/api_auth.py`):** ONE shared password
  (`KUDBEE_DASHBOARD_PASSWORD`) → a stateless, HMAC-signed session cookie
  (`kudbee_session`, HttpOnly/Secure/SameSite=Lax, 12h; key `KUDBEE_SESSION_SECRET`).
  Hand-rolled (native `hmac`, no new dep), **fail-closed** like `check_token`
  (unset ⇒ 503/locked; wrong ⇒ 401; constant-time). `/` and `/dashboard` redirect
  to `/login` without a session; gated APIs return 401. Payload dict shape leaves
  room for `sub`/`role` when real accounts land. Login limiter 5/min.
- **Curated runner (`kudbee_quant/api_runner.py`):** fixed-dict whitelist of
  ENGINE actions (signal/backtest/validate/sweep/bracket-sweep/paper-scan), every
  param Pydantic-bounded + symbol-whitelisted; async in-memory jobs on a 2-worker
  pool (429 when busy), `POST /api/run/{action}` → poll `GET /api/run/{id}`.
  **NOT a code executor.** **NEVER writes the journal:** paper-scan uses the NEW
  `paper_scan(dry_run=True)` seam (the only change to `paper/paper.py`) — guarded
  by `test_paper_scan_dry_run_never_writes_journal`. Results are EPHEMERAL
  (in-memory; gone on redeploy) — surfaced honestly in the UI.
- **New gated read endpoints:** `/api/open-trades`, `/api/trade-history`,
  `/api/research` (wrap `review.py` + research JSON/`family_ledger`). Public
  marketing reads unchanged.
- **Tailwind (compiled + committed):** `package.json`/`tailwind.config.js`/
  `assets/css/tailwind.css` → `npm run build` writes `assets/css/app.css` and
  copies to `kudbee_quant/static/app.css`. Both compiled files committed so
  Netlify (`command=""`) and the Render `pip install` build need no Node.
  `node_modules/` gitignored.
- **CSP — now THREE sources of truth** *(superseded by §80: the live pair is
  `_headers` (Cloudflare Pages) + the FastAPI header on Fly; `netlify.toml` is an
  inert fallback)*: `netlify.toml` + `_headers` (static host)
  and a NEW strict FastAPI response header in `api.py` (`script-src 'self'`, no
  inline) for the Render-served dashboard/login (which had NO CSP before). That's
  why dashboard/login JS is external (`static/app.js`, `static/login.js`).
  `netlify.toml` CSP left as-is (still `style-src 'unsafe-inline'`) — NOT tightened,
  because the marketing pages still use inline styles; do that audit before dropping it.
- **SEO:** dashboard/login carry `noindex` meta + `X-Robots-Tag`, and robots.txt
  disallows them. `llms.txt`/sitemap already current (no new public pages added).
- **Status:** 301 passed (was 259+5 skipped; +17 new auth/runner tests, skips now
  run with deps installed); new files ruff-clean (pre-existing api.py B904/E402 left
  as the file's style). Smoke-tested locally end-to-end (login→cookie→dashboard,
  static assets, gating, headers). §1 / `FEE_PCT` / journal / alert_inbox untouched;
  no secrets committed.
- **UNVERIFIED in production:** never deployed to the real Render host (no service
  exists yet — see HOSTING.md). Email-verified self-serve accounts + captcha + API
  keys are a deliberate later phase (need an email provider + persistent store).

## 41. Cycle-aware OOS backtest — the live 1h config survives the regime; min_pct 0.6 refuted OOS — 2026-06-15

Ran the EXACT live rules (`confluence_position(min_pct=0.5, trend_align=True)` +
`bracket_backtest(stop_atr=1.5, target_r=3.0, limit_retrace_atr=0.25, max_bars=24)`,
the canonical `BRACKET_KW`) over two prior-cycle CHOP analogs (2018-07/10 and
2022-05/08 — the equivalent ~786-day-post-halving phase we are in now) plus a broad
recent span (2024-06→now), at 5m/15m/1h. **137,326 resolved OOS trades** (params
frozen at validated defaults, never refit; all three regimes unseen). Fees modeled
gross→full-taker (0.09% round-trip, §25). Code: `scripts/cycle_backtest.py` +
`scripts/cycle_backtest_matrix.py`; report `docs/research/cycle_backtest.md`; new
`BinanceClient.klines_range()` (forward-paging date-window fetch, disk-cached).

FINDINGS (net-of-fees, the honest lens):
- **Timeframe is decisive (this is the headline).** 1h: **+0.096R net-maker /
  +0.060R net-FULL-taker**, n=8,124, bootstrap p<0.001 — positive and taker-survived.
  15m: +0.037R maker but NEGATIVE at taker in every regime (maker-only / cost-fragile).
  5m: −0.046R maker, −0.19R taker — DEAD in every regime (vindicates the §37 pause).
- **Do NOT quote the pooled "overall" (−0.019R, p=1.000) without context** — it is
  71% 5m trades, i.e. a book the live bot doesn't trade. Restricted to the validated
  1h TF the edge is clean and >1,000 OOS trades (8,124).
- **Survives the CURRENT regime:** recent 1h is the STRONGEST (+0.102/+0.064, n=6723,
  p<0.001). **Survives the CHOP analogs but thinner & low-confidence:** 2018 1h
  +0.121/+0.085 (n=450), 2022 1h +0.043/+0.019 (n=951, weakest, not individually
  significant). Regime-DAMPENED, not regime-broken — consistent with §1 "thinner in
  chop". CAVEAT: the chop samples are small; treat "survives chop" as positive-but-
  low-confidence, not proven.
- **min_pct 0.5→0.6 is REFUTED OOS — in every regime.** On 1h the 50% band is the
  BEST band (+0.103R) and per-R expectancy FALLS as the floor rises (ALL: 0.5 +0.096
  → 0.6 +0.040 → 0.7 +0.005); at 0.6 the **2022 chop analog flips NEGATIVE**
  (+0.043→−0.020). This closes the long-pending `--min-pct 0.6` question (PR #17/#20
  baton): the OOS answer is **NO — keep 0.5.** Corroborates the autopsy OVERFIT verdict.
- High-confluence 1h bands (70/80+) go NEGATIVE in both chop analogs — "more
  confluence = safer" is itself regime-fragile.

ACTION: **affirm the live config exactly (1h, 0.5, trend-on, 3R, 1.5-ATR, 0.25
maker) — no change.** Keep 5m paused, do not add 15m at size, keep min_pct at 0.5,
size conservatively in the current chop regime (1h net-taker cushion is thin,
~+0.02–0.06R). Method note: prior OOS scripts (`near_miss_oos.py`) ran the engine
with DEFAULT bracket args (market entry, 1.0 stop, flat fee) — NOT the live
execution; this run uses the exact live bracket so costs/fills match production.


## 42. Execution head-to-head — maker-retrace WINS net-of-fees on every TF; market entry never wins; cancels ARE the runners but aren't harvestable by blanket market — 2026-06-15

OFFLINE research (TASK 2026-06-15). Tested whether entering at the signal with a
MARKET order beats the live 0.25-ATR maker retrace, on the SAME OOS sample. Live
path untouched. Harness: `kudbee_quant/backtest/execution_modes.py` (+6 tests),
`scripts/execution_backtest.py`; full results `data/execution_backtest_results.json`;
writeup `docs/EXECUTION_BACKTEST.md`. Signal = the real production
`confluence_position(min_pct=0.50, trend_align=True)`; geometry = validated §1
(1.5-ATR stop, 3R, retrace 0.25, entry_window 6). **Per-leg honest fees** (§25):
taker 0.00045/side IN and on every stop/time-stop (market out), maker 0.0002/side
on resting limit fills and targets. OOS = 2018_chop (5 majors), 2022_chop (10),
recent (10); 5m fetched + resampled to 15m/1h so all TFs share the same bars.

VERDICT (decisive metric = net-of-fees expectancy/trade, pooled): **the CURRENT
maker retrace (A) wins on all three timeframes and in all 9 regime cells.**
- 1h: A **+0.1265R** (p=0.000) > C hybrid +0.065 > B market +0.055. A survives both
  chop windows (2018 +0.249, 2022 +0.087, recent +0.109). This is the winning
  execution; honestly-costed number **+0.1265R/trade** (legacy round-trip-maker
  costing: +0.1397R). Lower than the §1 ~+0.19-0.24R headline because 2/3 windows
  are chop/bear AND stops now pay taker (more conservative than the old model).
- 15m: A ≈ breakeven +0.0014R (p=0.45, NOT significant) but still beats B (−0.096).
- 5m: ALL lose; **market makes 5m WORSE** (B −0.204 vs A −0.100). §37 reinforced —
  no execution change rescues the fee-poisoned 5m book (hypothesis tested, not
  assumed). Maker beats market by ~+0.07–0.10R/trade on every TF; hybrid always
  sits between (pays taker on the chase).

ADVERSE SELECTION (STEP 3, the key one): the ~14-15% of signals the retrace CANCELS,
re-resolved as market entries, are **strong net winners every regime** (1h +1.22R
69.9% win, 15m +1.11R, 5m +1.10R; all p=0.000, large n). So the retrace IS
anti-selecting — a long is "cancelled" precisely when price never pulled back, i.e.
it ran immediately; the book fills pullbacks/reversals and skips the runners.
**BUT this is NOT a reason to switch to market entry**, for two honest reasons:
(1) you can't isolate the cancels in real time — the only tradeable version is
"take every signal at market" = variant B, which LOSES on every TF (the reversals
cost more than the runners gain); (2) the +1.1R is UPWARD-BIASED by selection
conditioning (cancellation = no 0.25-ATR pullback in 6 bars correlates with not
being stopped, since the stop is 1.5 ATR away). Treat +1.1R as a *diagnostic that
cancels lean to runners*, not as harvestable edge.

DEAD END logged (so we don't re-test): blanket market / next-bar-open entry, and
limit-then-market hybrid, both LOSE vs the maker retrace on 5m/15m/1h. NO live
change. The only open follow-up (future research, forward-test first): a SELECTIVE
chase that market-fills a cancelled signal ONLY under a momentum/trend gate — the
seam exists (`run_variant` + `adverse_selection`). §1 / FEE_PCT / journal / live
path all untouched.

## 43. Hourly scan flipped to TOP-100 + 5m RE-ENABLED — user-directed forward experiment (against §37/§31) — 2026-06-14 (merged 2026-06-15)

> Originally drafted as "§39" in PR #18; renumbered to §43 on merge (§39 was taken by
> the new-signals audit). Merged 2026-06-15 via the `/handoff-audit` chat at the user's
> explicit direction ("merge it as a paper experiment").

The user directed the hourly paper Action to scan the **full top-100 universe**
(`config/crypto_universe.yaml`, ~101 pairs via `universe_loader.universe_specs()`)
and to **re-enable the 5m timeframe** — `--intervals 5m 15m 1h 2h 4h`. This is the
config the user originally expected ("5m across the top 100"); the bot had been
running top-10 on 15m/1h/2h/4h with 5m paused.

HONESTY — this runs AGAINST our own evidence, and the user confirmed (twice when the
PR was drafted, and again on the merge decision):
- **5m is fee-poisoned (§37):** forward-confirmed gross-flat / net-negative purely
  on fees (tiny 5m ATR ⇒ huge fee in R). The near-miss autopsy (PR #17) re-confirmed
  no R:R tweak rescues the low/sub-hourly book at taker cost. The cycle backtest (§41)
  and execution head-to-head (§42) both re-confirm 5m is net-dead.
- **Top-100 long tail is UNPROVEN forward (§31):** only the top-10 majors are
  walk-forward validated; the tail is a static snapshot, thinner/wider-spread.

WHY it's still defensible: this is **PAPER**, so it is a forward EXPERIMENT that
GENERATES the data to confirm/refute the fee concern on the wider book — consistent
with the project thesis (honest forward validation, let the data speak). It is NOT a
validated config and must not be cited as edge.

OPERATIONAL WATCH-ITEMS (the real risks): ~100 symbols × 5 timeframes per hourly run
is ~50× the prior API/build_levels load — watch for Action runtime/timeout and
Binance rate-limits (mirror `data-api.binance.vision`); the bot-owned
`data/journal.json` will grow much faster. If the Action times out or the 5m book
re-confirms §37, REVERT to the top-10 / no-5m config. Change shipped in
`.github/workflows/paper-trade.yml` (the §37 pause comment replaced with the §43
forward-experiment note). §1 defaults / `FEE_PCT` untouched.

---

## 44. VWAP factor flipped to ROTATION (mean-reversion) — user-directed, NOT OOS-validated, now LIVE — 2026-06-16 (PR #31, merged)

The user directed the **VWAP confluence vote to flip from momentum to rotation
(mean-reversion):** `v_vwap = −sign(close − vwap)` — price stretched ABOVE the
session VWAP now votes SHORT (fade back into it), BELOW votes LONG. VWAP was already
a live vote (built by default in `levels/builder.py`), so this is a **polarity flip,
not a new factor** — two opposite VWAP votes would just cancel in the sum-of-votes
engine, so polarity is the only coherent way to express "rotation." Code:
`kudbee_quant/confluence/stack.py` (`v_vwap`), with an in-code NOTE flagging it for
OOS re-validation.

HONESTY — this **changes a previously-validated live default and is NOT validated as
better than the momentum sign.** The one-off A/B screen (`scripts/compare_vwap_rotation.py`,
1h, 10 majors, §1 gate, per-bar model, zero-fee) recovered both nets from one vote
pass and found the blanket flip **HURTS on majors**: momentum 47.26% win / +197%
gross / 13,175 trades vs rotation 47.76% win / −51% gross / 2,165 trades. PR #31 was
opened DRAFT for exactly this reason, then **merged by the user** — so the rotation
sign is now LIVE in the hourly paper bot. **Open risk for the next chat:** this is an
unvalidated change to a §1-validated default. The narrower conditional the user
actually described — *daily-open read AND price below VWAP → 2× long size* — was NOT
tested on the bracket model and is the more faithful version of the idea than the
blanket per-bar flip. Revisit: either OOS-validate the flip on the bracket harness or
test the conditional-size rule; don't treat rotation as settled.

Also shipped this session (PR #31): `docs/OPEN_SETUPS.md` — a **manual** discretionary
trade-tracking board (GOOGL / HYPE / COMP / DEGEN / ETH longs, $100 = 1R, TP1 1.5R /
TP2 2.8926R). It is NOT read by the bot and is separate from `data/journal.json`.

### Assessment of the shared "Crawlee + latency + cluster" PDF (Perplexity thread)
The user shared a long external thread proposing (a) a Crawlee news-sentiment worker
pool feeding source-aware scores, (b) a fast-path/batch-path latency overhaul to cure
a "1–1.5 hour signal→entry delay," and (c) a data-feed benchmark harness. **Most of
it does NOT apply to THIS bot:** we are pure price-action on **bar-close** signals via
an hourly GitHub Action — there is no scraper on the hot path, no news layer, and no
1.5h execution delay to fix. Do not build the Crawlee/latency/feed-benchmark stack
here on the strength of that thread. **The ONE applicable idea** is its "losing
trades arrive in clusters → are they regime-driven or just variance?" question — which
maps cleanly onto our existing significance-gated study harness
(`confluence_directional_study`, Wilson CIs + FDR) over the live `data/journal.json`.
That is the next unit (the "Cluster Analyzer"), and it directly answers Tino's
"increase sample size, study the losers" point.

## 45. Losing-cluster analyzer — built (read-only, significance-gated) — 2026-06-19 (PR #35)

Built the §44 "next unit." `kudbee_quant/cluster.py` + CLI `kud losing-clusters`
(+ `tests/test_cluster.py`, 88 lines). Read-only over `data/journal.json`, **no
network, no journal writes.** For each context dimension (time-of-day, day-of-week,
confluence-gate strength, ATR/vol regime *proxy* = stop-distance-%, timeframe,
direction) it asks whether a bucket's **net-of-fee** win rate is significantly
*below the book's own baseline* — reusing the confluence study's harness
(`conditional_table`: Wilson CIs + Benjamini-Hochberg FDR). Key honesty choices,
do not regress them: **null = the book's unconditional win rate, NOT 0.5** (this
book wins ~1-in-5 by asymmetric design; testing vs a coin flip flags everything);
a bucket is a "losing cluster" only if `sufficient` AND `significant_fdr` AND below
baseline; **if nothing survives FDR the honest read is "variance, not regime."**
ATR regime is a labelled proxy (offline by design). Re-run for the current verdict;
the framework — not a frozen result — is the durable asset.

## 46. Micro-stake / high-leverage / break-even viability — DISPROVEN at high lev; marginal-only at maker/≤10x; forward-test framework + hosted report — 2026-06-19 (PR #35)

Tested the "tiny stake + high leverage + move stop to break-even once it proves
direction" idea over **497 of 498 resolved bracket paths** (`scripts/leverage_be_study.py`,
read-only, re-fetches each post-fill bar path). Durable findings (all reproducible):
- **"Goes green" is real (95% touch profit) but mostly inside the friction band.**
  Favourable move is near-immediate (median time-to-first-green ≈ 0h), so the BE
  trigger must be EARLY — `lock+0.1R@first_green` tops every friction column; later
  triggers (+0.5R/+1R) are WORSE than original (give the move back).
- **Fees decide it.** Best variant: gross **+0.077R** → maker/zero-fee **+0.038R**
  → realistic taker **−0.219R** → harsh **−0.518R**. `cost_R = roundtrip%/stop%`, so
  tight stops (median 0.74%) amplify fees. The edge exists ONLY at ~0 fee.
- **High leverage backfires — it's a liability, not a multiplier.** Liquidation band
  ≈ 1/L−MMR; ordinary adverse wiggle (median MAE 1.62%, p90 3.87%) breaches it.
  **50x liquidates ~55% of trades (RoR 100% by 500); 25x ~12% (RoR 92%); only 10x
  survives (~1% liq, RoR 0%)** — and 10x is "best" only because it doesn't liquidate,
  EV still ~breakeven-negative. **50x is a ruin machine — settled.**
- Short-side less-bad than long (consistent with §44); tradfi/zero-fee venue least-bad.

**Recommended candidate (paper only, NOT validated):** `lock+0.1R@first_green`, **≤10x**,
**zero-fee/maker venue**, prefer short-side + stop>0.5%. Never taker-side, never >10x.

**Paper-forward-test framework** (`docs/research/leverage_be_forward_test.md`): two
gated tiers. **Tier 1 = shadow overlay** (`scripts/leverage_be_shadow.py`, BUILT,
read-only, writes only to gitignored `data/shadow/`, never the journal) replays the
rule OOS with PRE-REGISTERED thresholds (n≥150 gate; 90% bootstrap CIs; kill if
rolling-100 net<−0.10R or liq>2% at ≤10x — the >2% reconciles with the study's ~1%
baseline, NOT "any liq=0"). Current Tier-1 read: **zero-fee primary lane n=25 →
INCONCLUSIVE** (below gate, mildly negative); **crypto maker-ASSUMED lane n=314 →
PASS** (+0.106R net, 90% CI excludes 0; +0.427R vs original) **but it assumes maker
fills we have NOT proven.** So the make-or-break is **maker-fill feasibility (§42)** —
that is **Tier 2** (an isolated, default-OFF paper book that actually places the maker
limits and measures fill rate; kill if <60%). A Tier-1 pass is necessary-not-sufficient.

**Deliverable:** `leverage-report.html` — an investor-grade, CSS-only (CSP-safe)
research brief on the existing Cloudflare Pages site; canonical/OG set to
**report.kudbeequant.com**, indexable, featured from `lab.html`, in `sitemap.xml`.
No live-edge claims. Going live on the custom domain needs (user-side) a `main` merge
+ a Cloudflare custom-domain attach.

## 47. Tier-2 maker ENTRY fill feasibility — PASS (~87%) from existing journal data, read-only — 2026-06-19 (PR after #35)

The §42 "can we get maker fills?" make-or-break is **partly answerable now without any
new infra**: the live paper engine already enters with a 0.25-ATR maker-retrace LIMIT and
the journal records FILLED vs CANCELLED. `scripts/leverage_be_tier2_fills.py` (read-only,
no orders/writes) measures it: **overall maker ENTRY fill rate 86.6% (557 filled / 643
decided; 86 cancelled), median time-to-fill 0.22h** — well clear of the pre-registered
<60% kill. By venue: **crypto 87.6%** (major 88.3 / alt 87.2), **tradfi/zero-fee 76.4%
(n=55)** — the zero-fee venue (the leverage rule's primary target) is the *weakest* but
still passes. **Verdict: §42's ENTRY leg is de-risked.**
HONEST LIMITS (do not over-quote): this is the **entry** maker fill only. The break-even
**EXIT** (stop-to-BE trigger) is typically a **taker on crypto** — only the zero-fee TradFi
venue is fee-free both sides — so the crypto net still carries an exit-side fee the study's
"low/maker" model under-charges. And paper fills ≠ guaranteed real-exchange fills at micro
size. Evidence, not proof. **Remaining Tier-2 work:** (a) model the BE-exit taker fee
explicitly (re-rate the candidate net with maker-entry + taker-exit, not both-maker);
(b) a live `BINANCE_TESTNET` micro-stake confirmation. The report (`leverage-report.html`)
now carries this as "Finding 4."

## 48. Live paper book is NET-NEGATIVE — diagnosed (§45 tool) + reverted to validated config — 2026-06-19 (PR #39)

**The honest live state:** the hourly paper book is **−0.295R/trade, 18% win, −149R over
506 resolved** (needs ~26% win for a 3R system; it's at 18%). This was masked by all the
research side-work; surfaced via `review-trade-history` + the §45 cluster analyzer.

**Diagnosis (live, net of fees) — the validated CORE is ~fine; the EXPERIMENTS bled:**
- **Top-10 majors / 1h ≈ breakeven** (−0.03R gross). The §1 core is not broken.
- **Top-100 alt expansion (§31) = the biggest 1h drag: −0.496R** (XRP −16R, DOT −13R, SNX…).
- **Every crypto TF is net-negative:** 5m −0.63R (§37), 15m −0.36, 1h −0.29 (least bad),
  2h −0.38, 4h −0.55. → 1h is the only defensible TF.
- **Longs collapsed: 7% win, −0.80R** on 1h (regime; a *significant* FDR cluster).
- **§45 cluster analyzer (FDR-gated) flagged real losing clusters:** hour **18h = 2% win,
  p<0.001 (n=80)**, 06h = 0% (n=27), Mon/Wed, direction=long. Losses CONCENTRATE in
  specific windows — regime/timing structure, not pure variance. (This validated the §45
  tool: it earned its keep.)

**Action (PR #39):** reverted `.github/workflows/paper-trade.yml` crypto scan to the §1
forward set — **`TOP_10_CRYPTO`, `--intervals 1h`** (was top-100 via `universe_specs` on
5m/15m/1h/2h/4h). TradFi book unchanged. **VWAP rotation flip (§44) deliberately KEPT** —
live data does NOT condemn it (majors *post*-flip were small-n POSITIVE: n=7 +1.22R), so
the §44 open-risk lean ("revert the flip") is now SOFTENED to "keep observing" by live data.
No change to §1 geometry / `FEE_PCT` / `bracket.py` / `resolver.py`.

**Next edge-builder (not done):** a **killzone/hour gate** (PR #20's gate, currently OFF) to
cut the 18h/06h toxic clusters — forward-validate before enabling. Watch the reverted book:
does top-10/1h turn positive once the alt+5m drag is gone? Even majors/1h is only ~breakeven
live vs ~+0.2R backtested, so a real backtest→live gap (regime/decay) may still remain.

## 49. Pay-yourself (breakeven) exit ARMED on the hourly bot — config-premise was wrong; needed CLI wiring — 2026-06-21 (PR #47)

**The bug (confirmed):** the hourly Action had **never** armed the breakeven exit — `0 of 701`
journal trades had `tp1` set. The cron ran `paper-scan` with no TP1 flag, so every prediction
got `tp1=None` and the "stop→breakeven at +1R" logic in `resolver.py` could never fire; deep-
in-profit trades took full −1R stops.
**The premise that it was config-only was FALSE:** `paper-scan` exposed only `--tp1-r`, NOT
`--tp1-frac`/`--no-be` (those were on the *backtest* parser), and `_paper_scan` never threaded
`tp1_frac`/`be_after_tp1`. Adding `--tp1-frac 0.0` to the cron as-specified would have errored
(`unrecognized arguments`), been swallowed by the trailing `|| true`, and **silently stopped
both books from logging any trades.** Caught it audit-first before shipping.
**Fix (minimal wiring, mirrors the tested backtest parser):** `cli.py` — add `--tp1-frac`
(default 0.5 = prior `paper_scan` default, backward-compatible) + `--no-be` to the paper-scan
parser, thread both into `_paper_scan`. `paper.py` — `paper_scan` accepts `be_after_tp1`, passes
to `Prediction`. `paper-trade.yml` — both 1h scans now pass `--tp1-r 1.0 --tp1-frac 0.0`
(**breakeven-only**: bank nothing at +1R, stop→breakeven, ride full size to +3R). Three
adversarial resolver tests added (runner→+3R, **breakeven-save→0R not −1R**, clean-stop→−1R).
`378 passed`. **LIVE now** — new 1h predictions stamp `tp1=entry+1R`; forward-only (the 701
historical trades stay `tp1=None`). Note: `paper-scan --help` still crashes on a PRE-EXISTING
bare-`%` argparse bug (`1%)` in help strings) — cosmetic, cron-irrelevant, left untouched.

## 50. Flattened 40 stale-timeframe (2h/4h) zombie positions in the journal — honest retirement — 2026-06-21 (PR #48)

The 2026-06-19 §1 revert (§48 / PR #39 → 1h-only) left **40 filled positions open on retired
TFs (26× 4h, 14× 2h)**, predating the §49 breakeven fix (`tp1=None`), re-managed into stop/
target every hour. **KEY AUDIT FINDING:** `journal-score`'s `scorecard()` buckets by **`setup`
only**, and the setup label is **timeframe-agnostic** (`confluence_r_50pct_tf` is the same on 1h
and 4h) — so once these resolved they'd have **dragged the 1h-only record**. Corollary used:
`scorecard`/`venue_record`/`source_record`/`resolved_series` all filter to `status in (hit,miss)`
and `check_open` only touches `open`/`pending`, so a non-scoring status both hides them from every
record surface AND stops them being re-managed. **Mechanism (B):** `scripts/flatten_stale_tf.py`
(idempotent) sets the 40 → `status="flattened"` (truthful — they filled; *not* `cancelled`,
*not* hit/miss), `reason_closed` carries the read-only at-mark R snapshot, `outcome_r` stays
`None` (no mark figure can leak into a bucket). Raw-JSON targeted edit (NOT via `TradeJournal.save`)
so every non-target record stays byte-for-byte identical; only 3 fields × 40 change; count stays
703; idempotent (2nd run = 0 changes). The 6→5 open 1h positions and all resolved records
untouched. Most of the 40 were *in profit* at flatten (would have given it back with no BE).

## 51. Exit-geometry sweep (5m) — NO geometry rescues 5m; quarter-Kelly says DO NOT BET — 2026-06-22 (PR #49)

Extended `scripts/leverage_be_study.py` with `--exit-geometry` (read-only, offline): on **5m
only**, sweep **stop width** (0.5/1.0/1.5/2.0× today's stop) × **BE trigger**, target held at 3R
of the scaled stop, re-walking each path **adverse-first** via the existing tested `sim_policy`
(R arrays rescaled so 1 NEW-R = w×original stop → widths compare directly; friction maps as
`friction_r/w`). **Honest result: ALL 24 combos net-negative.** Least-bad = **2.0× stop /
BE@first_green / 3R = −0.243R/trade (real), −0.476 (harsh), 3% win, n=182**; tightening (0.5×) is
worst (−0.96…−1.18R). Sizing the −0.243R edge over 100 trades / $1,000: 2% risk → $610 (−40% DD),
3% → $475 (−53%), **5% → $283 (−72% DD)**; **quarter-Kelly ≤ 0 → DO NOT BET.** Corroborates §37/§48
— 5m has no exit-geometry rescue. Outputs `data/exit_geometry_5m.json` + `reports/exit_geometry_5m.md`
(committed). Also added `1` (no-lev) to `LEVERAGES`. Journal/engine/workflow untouched; `378 passed`.

## 52. Experiment §A — 5m long-only book + long_only/killzone_gate flags (FORWARD-TEST, not validated) — 2026-06-22 (PR #50)

User-directed forward experiment, separately tagged so it never touches the validated 1h book.
`paper.py`/`cli.py` gain `long_only` (skip shorts) + `killzone_gate` (keep only London/NY/Brinks
windows, reuses `KILLZONE_GATE_FLAGS`, no-op without the columns); setup tags gain `_lo`/`_kz`.
`paper-trade.yml` adds an **Experiment §A** step: **5m, `--long-only`, pay-yourself
(`--tp1-r 1.0 --tp1-frac 0.0`), `--trend-filter`**, run after the 1h scan so the net-exposure
guard sees open positions. **HONESTY (the reason I paused mid-task):** the commit's original
"longs 32% vs shorts 14%" is a **subset** figure — VERIFIED against `excursion_audit.json`
(n=48, Jun 9-13: longs 11/34=32%, shorts 2/14=14%) — but the **full-journal 5m sample (n=182)
reads ~16%/17%**, so long-only is a **HYPOTHESIS being forward-tested, NOT a validated edge.**
**Killzone gate ships UNARMED:** the same audit shows it HURTS 5m (20% win *inside* sessions vs
28% *outside*); the flag is there for future **1h** validation only. The "18h-UTC toxic" claim is
from **1h** cluster analysis (§48), not 5m. `380 passed` (+2 flag tests). **WATCH:** after ≥30
forward `_lo` trades, `journal-score` filtered to `timeframe=5m` — net-negative → **revert the §A
step** (same trigger as §37). Both flags default-off → no change to the validated path.

## 53. Experiment §C — clean_trend_stack (1h) + PER-BOOK dedup (UNVERIFIED claim) — 2026-06-22 (PR #55)

Owner-directed forward experiment from an external overnight harness (owner reports n=804,
+0.1152R — **NOT verified in this repo**; shipped as an UNVERIFIED, separately-tagged paper book).
`paper.py`/`cli.py` gain `--clean-trend-stack`: gate to 13/50/800-EMA cleanly stacked one
direction for 10 bars AND a **widening** 13/50 gap (a separating trend; skips braided ones).
Setup tags gain `_cts`. **Key structural change — PER-BOOK dedup:** the one-open-trade key went
from `(symbol, timeframe)` to `(symbol, timeframe, book)` where `book` = the flag/venue suffix
(`_book_of()` strips the `…pct` prefix → `_tf_cts` etc.). WITHOUT this, §C (a strict subset of the
baseline 1h signals) collides with the baseline on `(symbol, 1h)` and logs NOTHING. The net-exposure
guard still caps COMBINED per-coin risk. Backward-compatible (baseline-vs-baseline behavior
unchanged). `385 passed`. **WATCH:** forward `_cts` record; revert §C step if net-negative.

## 54. Per-book Telegram summary + :35 read-only status heartbeat — 2026-06-22 (PR #56)

Enriched `format_summary` (3 gated blocks, message only grows when there's something to say,
back-compat tested): **per-book breakdown** (open count + unrealized R split core/trend/longs/tradfi,
validated `core` first), **best & worst** open by unrealized R, **today** = fee-net R closed since
00:00 UTC (`net_outcome_r`, so it matches the honest record). `review.open_trades_report` trades now
carry `setup` (book derived from it). **New workflow `paper-status.yml`:** `cron "35 * * * *"`,
`permissions: contents: read`, runs `notify-summary` ONLY — no scan, no journal write, no commit —
so it can't race the bot or trade a half-formed 1h bar. The 1h SCAN cadence is deliberately
untouched (validated book needs closed bars). Silent no-op without `TELEGRAM_*`. `390 passed`.

## 55. Deadline/stale-trade alert + de-flaked auth test — 2026-06-22 (PR #57)

4th summary block: `⏰ Expiring: SOL 2.1h • overdue: XRP` — open trades within 6h of (or past)
their deadline, via `hours_to_deadline` on the report (off `p.deadline()`), gated/omitted when
nothing's close. **Also fixed a PRE-EXISTING flaky test** (`test_tampered_cookie_is_rejected`):
it tampered the LAST 2 base64 chars of the 32-byte HMAC signature, but those carry padding
('don't care') bits, so the mutation sometimes decoded UNCHANGED → the "tampered" token stayed
validly signed → intermittent CI failure (keyed off the time-based `exp`). Fix: flip the FIRST
signature char (always 6 meaningful bits of byte 0). Stress-ran 40/40. Auth logic untouched.
`391 passed`.

## 56. §B dynamic volume universe — opt-in, OFF the validated path (NET-NEW, may differ from owner's spec) — 2026-06-22 (PR #58)

`universe_rank.py`: `rank_by_volume()` / `volume_ranked_universe()` rank a candidate pool by mean
`quote_volume` (exchange USD volume) over a lookback; unfetchable/delisted symbols skipped (never
fatal); `min_quote_volume` floor. `universe.CRYPTO_CANDIDATES` = broader liquid-major pool. CLI
`universe-rank` (read-only — ranks + prints, never trades). **HONESTY:** built from the descriptive
NAME; the owner's external §B spec is **not in this repo** (searched prior sessions), so this does
NOT claim to be it and may differ — structured to reconcile easily. **OFF by default, NOT wired into
`paper-trade.yml`** — the validated book still trades the static `TOP_10_CRYPTO`. Stub-tested (no
network) + live-smoked (BTC>ETH>DOGE by USD vol). `396 passed`. **NEXT:** owner confirms whether
this matches the intended §B or supplies the real spec to reconcile.

## 57. Traders-Reality M-level system — BUILT + measured; NO edge (do not ship) — 2026-06-22 (PR feat/tr-mlevel-system)

Built the full TR M-level grid (floor-pivot midpoints M0–M5 + R3/S3), prior-day color, and AMR band
in `build_levels` (lookahead-audited; kept OUT of the live-scored `LEVEL_COLUMNS` so the live
`factor_votes` stack is untouched), plus a per-bar `target_price` option in `bracket_backtest`
(scalar path byte-identical) so the harness can target specific levels. Then ran **6 candidates** that
test whether Tino's actual method adds edge, pooled across the top-10 majors (1h, ~4000 bars,
split-half + bootstrap p), baseline +0.081R:

| candidate | ΔR | n | p | h1/h2 | verdict |
|---|---|---|---|---|---|
| mlevel_reject (level-rejection vote) | −0.006 | 293 | 0.52 | −/+ | INCONCLUSIVE (neutral) |
| brinks_window (killzone-only entries) | +0.030 | 338 | 0.40 | +/− | INCONCLUSIVE (not robust, p≫0.05) |
| daycolor_target (M3/M1, M4/M2 targets) | −0.093 | 613 | 0.88 | −/− | HURTS |
| session_return (prior-session/Asian targets) | −0.139 | 561 | 0.97 | −/− | HURTS |
| mlevel_magnet (nearest-M-level target) | −0.132 | 765 | 0.97 | −/− | HURTS |
| daycolor_filter (fade extremes) | −0.290 | 140 | 0.98 | −/− | HURTS |

**NO WINNERS.** The dynamic-target ideas (magnet/day-color/session) HURT hardest — capping winners at
a nearby level forfeits the 3R right-tail the edge depends on (cand win-rate rises but mean-R falls).
Consistent with §2 (the confluence stack is saturated; price-derived structure doesn't add edge).
**Do not re-test these.** Levels remain available as frame columns for charts/other uses; nothing was
wired into the live stack or workflow. `415 passed`.

## 58. TR/BTMM weekly-cycle confluence layer — BUILT + measured; still NO edge — 2026-06-22 (PR feat/tr-confluence-candidates)

Extended §57 with the weekly-cycle features (`day_of_week`, `level_day`, `week_ib_high/low` [Mon+Tue IB,
NaN until Wed], `consec_run_len/dir` [completed bars only]) — all on the existing NY-day anchor,
lookahead-audited — and ran **all 12** TR/BTMM candidates pooled across the top-10 majors (1h, baseline
+0.0555R, split-half + bootstrap p). Spec gate: WINNER = Δ≥+0.015 ∧ both halves +ve ∧ p<0.05.

| candidate | ΔR | n | p | both+ | verdict |
|---|---|---|---|---|---|
| three_push_stophunt (fade a ≥3 run) | +0.144 | 122 | 0.19 | YES | INCONCLUSIVE (p≫0.05, n thin) |
| mlevel_reject | +0.029 | 289 | 0.40 | YES | INCONCLUSIVE |
| weekly_ib (fade into Mon+Tue box) | +0.025 | 539 | 0.39 | no | INCONCLUSIVE |
| brinks_window | +0.022 | 334 | 0.41 | no | INCONCLUSIVE |
| monday_skip | −0.035 | 583 | — | — | HURTS |
| monday_fade | −0.040 | 597 | — | — | HURTS |
| daycolor_target | −0.097 | 612 | — | — | HURTS |
| level_count_3day | −0.117 | 289 | — | — | HURTS |
| mlevel_magnet | −0.118 | 759 | — | — | HURTS |
| session_return | −0.131 | 560 | — | — | HURTS |
| daycolor_filter | −0.248 | 142 | — | — | HURTS |
| midweek_reversal | −0.380 | 74 | — | — | INCONCLUSIVE (thin, n<120) |

**WON: 0 · HURT: 7 · INCONCLUSIVE: 5.** No candidate clears the full luck-proof gate.
`monday_skip`/`monday_fade` HURT → Monday trades are NOT the drag (removing them removes good trades).
The only leads worth a *future* deeper look (NOT a ship): `three_push_stophunt` (Δ+0.144, both halves
strongly +ve, but n=122 ≈ floor and p=0.19) and `mlevel_reject` (robust both-halves but p=0.40). Same
verdict as §57/§2: this layer doesn't add a significant edge. Nothing wired live. `419 passed`.

## 59. three_push lead chased on 3x history — it EVAPORATED (TR/BTMM experiment CLOSED) — 2026-06-22 (PR feat/three-push-deepdive)

Followed up the only §58 lead (`three_push_stophunt`, Δ+0.144 / both halves +ve / n=122 / p=0.19) by
re-running it + 4 variants on **3x the history (12000 1h bars, 499 days vs the prior 4000)**, where the
baseline is a much harder +0.0068R (the 2025 window was leaner):

| variant | ΔR | n | h1/h2 | verdict |
|---|---|---|---|---|
| three_push_stophunt (the lead) | −0.031 | 392 | −0.136 / +0.081 | HURTS (no longer both-halves +ve) |
| three_push_pure (raw confluence, bigger n) | −0.040 | 476 | −/+ | HURTS |
| three_push_2r (nearer target) | −0.003 | 395 | −/+ | NEUTRAL |
| three_push_4 (>=4 run) | −0.139 | 116 | −/− | THIN |
| three_push_kz (killzone-gated) | −0.257 | 175 | −/− | HURTS |

**The lead was a small-sample artifact** — tripling the data flipped Δ+0.144 → −0.031 and broke the
both-halves robustness. This is the gate working as designed: the p<0.05 + both-halves requirement is
exactly what stops a lucky n=122 from being shipped. **TR/BTMM experiment is now CLOSED — 0 winners
across §57–§59 (28 candidate evaluations). Do not re-chase three_push.** The lesson (re-confirms §2):
the confluence edge is saturated and structural; more signals/structure don't add a luck-proof edge.
Nothing wired live; the M-level/weekly columns remain available for charts.

## 60. "Scan the top 30-40 most-liquid pairs" — BACKTESTED, REJECTED for live (HOLD) — 2026-06-22 (PR claude/arm-pay-yourself-exit)

The owner asked to widen the live scan to the top 30-40 most-liquid pairs. Instead of wiring it
(against §48), I backtested it: expanded `universe.CRYPTO_CANDIDATES` to ~40 liquid USDT pairs,
ranked by mean quote-volume, and ran the **canonical validated confluence bracket net of fees**
(`scripts/validate_volume_universe.py`, real Binance 1h, ~8000 bars). Split CORE (top-10 by vol)
vs TAIL (ranks 11-40):

| split | IS exp | OOS exp | OOS n |
|---|---|---|---|
| CORE (top-10) | −0.0125R | −0.0072R | 368 |
| TAIL (11-40) | −0.0251R | **+0.0373R** | 1087 |
| ALL (top-40) | −0.0219R | +0.0260R | 1455 |

The pooled OOS number for the tail looked *marginally positive* (+0.037R, > core) — **but the
significance-gated harness REJECTED it**: profitable OOS on only **3% of 30 assets**, median OOS
Sharpe **−2.60**, **effective-N 1.3** (median ρ=0.79 — the alts all move together), worst DD −62%.
The positive pooled blip is a **single-regime artifact**: 30 correlated alts riding one up-move in
the recent 30% OOS window, not a stable cross-asset edge. **RECONCILED VERDICT = HOLD / DO NOT WIRE**
(pooled-R and the harness must agree before even paper-trading; they don't). Re-confirms §48 (the
long tail bled). The expanded candidate pool + `volume_ranked_universe` stay OFF the validated path;
the live book remains **top-10 only**. `reconcile_verdict()` is unit-tested. Revisit only on more
history / across regimes, or as a separately-tagged paper book if the owner still wants forward data.

## 61. Dropped-run problem: it's the TRIGGER, not storage — heartbeat + denser cron + (owner) external trigger — 2026-06-22 (PR claude/arm-pay-yourself-exit)

Owner's pain: ~70% of scheduled runs drop, so Telegram goes quiet and trades are missed. He asked if a
**database** would fix it. **It would not** — the drops are GitHub Actions' best-effort `schedule:` cron
silently skipping runs (a *trigger* problem), not a storage problem. Three honest layers, in order of power:
1. **External reliable trigger → `workflow_dispatch`** — the bulletproof fix. **OWNER-ONLY to deploy**
   (needs his login + a fine-grained GitHub PAT with Actions:write; my integration token gets 403 on
   dispatch). Two equivalent options, both documented in **`docs/RELIABLE_TRIGGER.md`**: (A) **cron-job.org**
   — free website, no CLI, the owner's chosen path (POST the dispatches endpoint with the PAT in an
   Authorization header, body `{"ref":"main"}`, every 15 min); (B) the **Cloudflare Worker**
   (`cloudflare/trade-bot-cron`, PR #66) for those who prefer wrangler. Only one is needed.
2. **Denser in-repo cron** — bumped `paper-trade.yml` from 2→**4 attempts/hour** (`5,20,35,50`). Idempotent
   per-(symbol,tf,book) dedup makes re-scans safe (no dup OPENS); more independent attempts ⇒ higher chance
   one lands each hour. Costs only Action minutes.
3. **Run heartbeat / gap detector (NEW, this PR)** — `notifications/heartbeat.py`: `record-run` CLI stamps
   `data/heartbeat.json` each scan (bot-written, like the journal; committed by the scan). The Telegram
   summary now carries a health line: `⏱ Runs: last 8m ago • 22/24h covered`, or when dropping
   `⚠️ Scheduler gap 3h10m • only 9/24h covered (62% dropped) — deploy the external trigger`. `runs_24h`
   counts DISTINCT covered clock-hours (dense retries don't inflate it). This makes a silent scheduler
   VISIBLE — answers "I'd rather have accurate info than 70% dropped." Read-only in the summary; gated so
   absent heartbeat ⇒ no line (back-compat). 9 unit tests; `450 passed`.

**Answer to "slow down trades?"** — no; trade cadence isn't the cause, the hourly scan is fine and the
dedup already makes re-runs safe. The fix is reliability of the trigger + visibility, not fewer trades.
**The one thing still on the owner: deploy layer 1** (Cloudflare Worker) for a true fix; layers 2–3 are
shipped and reduce/expose drops in the meantime.

## 62. Owner's indicator suite (Bollinger/RSI+KDJ div/Fibonacci/spider/M-zone) — MEASURED — 2026-06-22 (PR claude/confluence-indicators-lab)

Owner asked to add Bollinger Bands (paired with RSI + KDJ divergence), Fibonacci-confluence, "spider"
(angled/Gann) lines, and M-zone/day-color gating to "build more confluence." Instead of bolting them
on (the stack is saturated, §2), built each as a causal indicator (`scripts/lab_indicators.py`:
bollinger, kdj, kdj_divergence, fib_confluence, spider_touch — no-lookahead, unit-tested) and as
GATE candidates in `scripts/overnight_candidates.py`, then ran the significance-gated harness
(baseline pooled +0.075R / 645 trades, top-10 1h). Verdicts (ΔR vs baseline; MIN_TRADES=120):

| candidate | verdict | ΔR | n | note |
|---|---|---|---|---|
| **bb_squeeze** | **SUGGESTIVE** | **+0.060** | 288 | both halves + (+0.033/+0.077). Bollinger SQUEEZE as a regime filter — the one real lead. Not a WINNER (didn't clear p<0.05). |
| osc_div_combo | THIN | +0.415 | 30 | both halves strongly + but n far below 120 — intriguing, unprovable yet |
| kdj_div_confirm | THIN | +0.247 | 25 | both halves + but thin |
| rsi_div_confirm | THIN | +0.066 | 18 | thin |
| spider_touch | THIN | +0.032 | 50 | not robust (h1 +0.38 / h2 −0.25) |
| bb_fade | THIN | — | 3 | no sample |
| bb_div_combo | THIN | — | 0 | combo too restrictive — zero trades |
| **fib_confluence** | **NEUTRAL** | +0.010 | 622 | fibs clustering with EMAs/pivots/opens = NO measurable edge |
| fib_at_price | HURTS | −0.057 | 377 | entering AT fibs hurts |
| mzone_band | HURTS | −0.033 | 473 | restricting to the M2–M4 band hurts |
| mzone_daycolor | HURTS | −0.132 | 357 | the day-color zone rule HURTS the validated book |

**Honest bottom line:** most of the suite washes out or hurts (re-confirms §2/§48 — more indicators
≠ more edge). The single survivor is **Bollinger SQUEEZE as a REGIME filter** (SUGGESTIVE, +0.06R,
both halves positive, n=288) — worth a confirmation run on 3× history before any paper book. The
oscillator-divergence combos look strong (+0.25–0.42R, both halves +) but are THIN (n=25–30): they
filter so hard there aren't enough trades to trust — need much more history/symbols to judge. Nothing
wired live; all gates stay in the candidate harness (off the validated path). `455 passed`.

### §62 addendum — LEVEL-CLUSTER ("magnet") is the real lead (2026-06-22)

Follow-up to the owner's question "what about when M2 lines up with a prior-day/weekly level or a
3-day-old daily open — they always come back to these areas, especially with vector candles." Built
`level_cluster()` (scripts/lab_indicators.py): counts INDEPENDENT levels stacking within 0.20 ATR of
the close — M-grid + pivots + session opens + prior day/week H/L + ADR/AWR + VWAP + round numbers +
**the last 6 days' daily opens** (causal, via daily_open day-grouping). Verdicts vs baseline +0.075R:

| candidate | verdict | ΔR | n | halves |
|---|---|---|---|---|
| **level_cluster (>=3 stacked)** | **SUGGESTIVE** | **+0.110** | 230 | +0.097 / +0.138 |
| level_cluster_strong (>=4 stacked) | THIN | +0.239 | 91 | +0.203 / +0.283 |
| level_cluster_vector (cluster + climax) | THIN | −0.185 | 46 | −/− |
| level_cluster_magnet (cluster as target) | HURTS | −0.076 | 495 | −/− |

**The owner's clustering intuition is VALIDATED** — entering only where ≥3 independent levels stack
roughly TRIPLES per-trade expectancy (+0.075→+0.185R) with both halves positive, and there's a clean
DOSE-RESPONSE (≥4 → +0.24R). This is the strongest forward-looking lead in the project so far (better
than bb_squeeze). NOT yet a confirmed WINNER (SUGGESTIVE, didn't clear p<0.05) — needs a confirmation
run on 3× history before a tagged paper book. **Honest counter-finding:** the vector-candle pairing
HURT (−0.185R) and using clusters as profit TARGETS hurt — the cluster is an ENTRY-LOCATION filter,
not a target or a vector-candle combo. Nothing wired live; stays in the candidate harness.

## 63. Level-cluster CONFIRMATION deep-dive — promising near-miss, NOT confirmed — 2026-06-22 (PR claude/level-cluster-confirm)

Chased the §62 level-cluster lead (3-pass `scripts/validate_level_cluster.py` on 3× history, 12000
bars top-10, + a 22-symbol power test). Findings:
- **PASS 1 (threshold×tolerance grid):** OOS-positive across nearly the whole grid; tol=0.20/K≥3 →
  +0.18R OOS (ΔR +0.12); dose-response holds (K=2→3→4 climbs). Robust to tolerance choice.
- **PASS 2 (ablation):** no single source group is essential — dropping any one keeps 87–136% of the
  edge (round-numbers most load-bearing at 66% when dropped). It's the STACKING, not one level type.
- **PASS 3 (robustness):** 8/10 symbols beat baseline OOS, but bootstrap **OOS p=0.18 / IS p=0.34** —
  not significant; IS half only +0.03R on top-10.
- **Power test (22 symbols, 8000 bars):** BOTH halves clearly positive (IS ΔR +0.093, OOS +0.081),
  IS p→0.07, **OOS p=0.22** — still not <0.05.

**Verdict: PROMISING NEAR-MISS, NOT CONFIRMED.** The cluster effect is consistently positive, dose-
responsive, cross-symbol and ablation-robust — but never clears p<0.05 OOS. The best near-miss in the
project (most leads fail sign/both-halves; this fails only statistical power). Per the honesty
contract: **NOT wired live, NOT claimed validated.** Defensible next step = a separately-tagged PAPER
book (like §C) to accrue forward trades and settle significance over time — owner's call. Do not
re-bolt the vector-candle pairing (HURT) or cluster-as-target (HURT); the edge is ENTRY-LOCATION only.
`level_cluster()` gained an `exclude_groups` ablation param. Nothing wired live; tests still green.

## 64. L7 — the self-improving loop agent (decision loop that grades its own calls) — 2026-06-23 (PR feat/loop-engineering-intelligence)

The 6-layer memory OBSERVES and JUDGES a snapshot but is STATELESS: `scorecard.py`
says a book is REVERT *today*, `reflection.py` names the regime *today* — neither remembers
what it said last cycle, so neither can learn which of its signals actually predict anything.
`memory/loop_agent.py` adds **L7 — the decision loop**. Each cycle it:
1. **OBSERVE** — snapshot per-book KEEP/REVERT/WAIT verdicts (`book_scorecard`) + optional
   injected regime/overfit (`reflection`).
2. **GRADE** — re-judge the PREVIOUS cycle's predictive proposals against what happened since
   (did the flagged book keep bleeding → *vindicated*, recover → *false_alarm*, or see no new
   trades → *pending*), folding terminal verdicts into a per-signal-type CALIBRATION.
3. **DETECT** — emit concrete proposals (`book_negative`/act, `book_decay`/watch,
   `book_proven`, `regime_shift`, `overfit`), each annotated with that signal type's learned
   reliability (vindicated/decided).
4. **PERSIST** — append the cycle + calibration to `data/loop_agent.json` (survives the
   ephemeral container — the whole point of git-versioned memory).

Only `book_negative`/`book_decay` are CALIBRATED (they make falsifiable predictions); the rest
are observations. **Strictly read-only over the journal**; writes only its own ledger. NOT wired
into the scan — runs on its own cadence (`/loop` skill or cron) via `kudbee loop-agent`
(`--mode/--since/--dry-run/--notify/--json`). 9 tests; full suite 474 green. On the live journal
it already flags `core` (-0.49R/t, 525) and `tradfi` (-0.29R/t, 46) as REVERT.

> _Numbering note: a parked, unmerged PR (Cloudflare D1 persistence) also drafted a "§64" on its
> own branch; when that reopens it renumbers to the next free section so main stays contiguous._

## 65. "Cancelled" = an unfilled limit, NOT a trade — a DISPLAY bug, not a P&L bug — 2026-06-23 (PR #82)

A scoped task arrived claiming trades were being "cancelled at 0.00R instead of closed at
current price," corrupting the record, and asked for a close-at-price fix + a backfill. **The
audit overturned the premise.** A `cancelled` journal row is a **pending LIMIT order that never
filled** — no position opened, so there is no entry fill, no exit, and no R (`outcome_r` is
`None`, never `0.0`). All three cancel paths in `journal.py` (`:161`, `:200`, `:218`) are
unfilled-limit cases; once a limit fills, the resolver can only return hit/miss/open — **there is
no code path that cancels a FILLED position.** Of 98 cancels in 732 rows: 96 never filled
(correct); **2** carry `filled_at` stamps from the already-fixed **§29 fictitious-fill** bug
(both 2026-06-09, ~7-20s after creation, `pending_limit` still true) — pre-2026-06-10 artifacts
that §29 says NOT to hand-clean.

**The record was never corrupted.** Cancels contribute zero to every R/expectancy surface because
`outcome_r is None`: `journal.scorecard` filters to `("hit","miss")`; `review.py` only tallies R
when `outcome_r is not None`. So the proposed "close at current price + backfill R" would have
**FABRICATED P&L on positions that never opened** — the opposite of a fix. It was NOT done; no
`scripts/backfill_cancelled.py` exists and there is no `exit_price` to backfill from.

**The real bug was display-only.** `review.py:_CLOSED` and the `journal-check` summary grouped
`cancelled` under "closed"/"resolved", padding `total_trades` with non-trades. FIX (PR #82,
merged): dropped `cancelled` from `_CLOSED` (default closed-history counts only opened trades;
cancels still reachable via `--status cancelled`) and gave cancelled its own line in the
`journal-check` summary. **No R math changed.** Live-journal header went **687 → "589 trades,
588 resolved"**; win rate & expectancy unchanged. 475 tests (474 + 1 new).

**STILL OPEN (data quirk surfaced, NOT fixed):** the 589-vs-588 gap means **1 `hit`/`miss` row
has `outcome_r=None`** — a resolved trade with no R booked. Out of scope for #82; next chat should
locate that row and decide resolver-fix vs. single-row backfill. → **RESOLVED in §66** (it was a
non-bracket directional CALL, not a trade with a missing R — same display-classification family as
this section, not a resolver bug).
LESSON: audit before you "fix." When a task hands you both the diagnosis AND the remedy, the
honest move is to verify the diagnosis against the data/code first — here the remedy would have
manufactured the very corruption it claimed to cure.

## 66. The 589-vs-588 null-R row = a reach CALL, not a missing-R trade — DISPLAY fix (§65 sequel) — 2026-06-23

Located the single `hit`/`miss` row with `outcome_r=None` flagged by §65. It is **`7e0d2e94`**:
a **`reach_below` directional CALL** (KudbeeX SOL 1h, level 64.5, 2026-06-09) — `kind != "bracket"`,
`entry`/`stop`/`target` all `None`, `direction 0.0`. It resolved `hit` because price reached 64.5;
there is **no bracket, so there is legitimately no R** (`outcome_r=None` is CORRECT, not a defect).
It is the **only** non-bracket row in the journal (731 `bracket` + 1 `reach_below`). So this was
**not a resolver bug and not a missing-R trade** — and a single-row "backfill" would again have
FABRICATED P&L on a position that never existed (no entry, no exit). **No backfill done;
`data/journal.json` untouched.**

Same family as §65: `review.py` and the `journal-check` summary counted a resolved non-trade under
"closed"/"resolved", padding `total_trades` (the 589). FIX (display-only): the closed-*trades* view
and the CLI summary now require `p.kind == "bracket"` in addition to `hit`/`miss`
(`review.py:_passes` `:172`, `cli.py:_journal_check`). reach/touch/stay CALLS stay reachable via an
explicit `--status hit`/`miss` filter (the SOL call still shows there with `realized_r=None`), and
get their own "directional call(s)" line in the summary. **No R math changed**; win rate &
expectancy were always computed on `outcome_r is not None` rows only. Live header is now a
consistent **588 / 588**. 1 new test (`test_reach_call_is_not_a_closed_trade`); review suite 12/12,
full suite green except pre-existing missing-optional-dep collection errors (fastapi / sklearn /
pyarrow — not introduced here). The two pre-existing `cli.py` ruff findings remain on untouched
lines; no new ones.

## 67. TR Level Intelligence — D1 persistence layer (REOPENED as PR #78; D1 still UNVERIFIED end-to-end) — 2026-06-23

> _Renumber note: this was drafted as "§64" on the parked branch; §64 is now the L7 loop agent and
> §65/§66 are the cancel/reach display fixes, so the D1 layer takes the next free section, §67._

A NON-CRITICAL side-channel that records what the bot already computes — it adds NO signal and
touches NO trading logic. New `kudbee_quant/intelligence/` package:
- **d1_client.py** — thin Cloudflare D1 REST client (`d1_query` / `d1_execute`).
- **level_recorder.py** — writes the LAST bar's full TR grid (M0–M5, pivots, opens, Asia/Brinks,
  ADR/AWR/AMR, EMA stack, week-IB, range-used, DOW/level-day) to `daily_levels` via INSERT OR
  REPLACE → idempotent per (date, symbol, timeframe). All 54 LEVEL_FIELDS verified present in
  `build_levels()` output.
- **vector_tracker.py** — upserts PVSRA `bull_climax`/`bear_climax` bars to `unrecovered_vectors`
  (INSERT OR IGNORE), then marks recovery within 0.3% tolerance (bull→low zone, bear→high zone) and
  updates `days_open`.

Wiring: `cli._record_intelligence()` runs AFTER `paper_scan()` (NOT inside paper.py — trading logic
left byte-identical), fetches a fresh 1h frame per symbol, and is gated on `D1_DATABASE_ID` +
wrapped in try/except per-symbol AND overall → a D1 outage can never block a scan or an alert.
Telegram: `/levels` `/history` `/vectors` (read-only; D1 errors degrade to friendly text).
Schema in `cloudflare/trade-bot-cron/migrations/0001_tr_levels.sql` (3 tables; `session_analytics`
defined but not yet populated). 9 new tests over an in-memory sqlite D1 proxy; full suite green after
merging current `main` (§64 loop agent + §65/§66 display fixes folded in cleanly).

**HONESTY CAVEAT — D1 is UNVERIFIED end-to-end.** No Cloudflare creds/network in the build sandbox,
so: (a) `wrangler d1 create` + migration were NOT run (owner must, with their CF account);
(b) `wrangler.toml` `database_id` is a `REPLACE_WITH_DATABASE_ID` placeholder; (c) `/levels`
`/vectors` `/history` were rendered against an in-memory sqlite D1 (faithful proxy), NOT real D1.
The recorder only sees the scan's loaded window — a vector older than ~600 bars can't be re-checked
for price recovery (its `days_open` still ticks via SQL). Layer is OFF until the three CF_*/D1 env
vars are set; default path is a silent no-op. **Reopened on PR #78 (2026-06-23): code synced to
`main`, "§64"→§67 renumber applied — the remaining work is owner-side provisioning + forward
verification on real D1.**

## 68. Time-exit (max_bars) sweep — SHORTER exits HURT; keep max_bars=24 — 2026-06-23 (PR #88, research-only)

Tested `max_bars` ∈ {12,18,24,36,48,72} against the validated 1h baseline (top-10 crypto, ~4000 1h
bars, pooled + split-half, 2000-resample bootstrap; `data-api.binance.vision` mirror since
`api.binance.com` is 451 in CI). Baseline (max_bars=24) = **+0.072R / 653 trades / 34.3% win**;
the `max_bars_24` candidate matched it exactly (ΔR=0 — harness sanity check). Result:

| max_bars | expR | ΔR | bootstrap p | verdict |
|---|---|---|---|---|
| 12 | −0.032 | **−0.104** | 0.92 | HURTS |
| 18 | +0.048 | −0.024 | 0.62 | HURTS |
| 24 | +0.072 | 0.000 | — | baseline |
| 36 | +0.112 | +0.040 (both halves +) | 0.34 | SUGGESTIVE |
| 48 | +0.112 | +0.040 | 0.35 | SUGGESTIVE |
| 72 | +0.092 | +0.020 | 0.42 | SUGGESTIVE |

**Hypothesis REFUTED:** the "faster exit = better" (Tino session) prediction is wrong on this data —
shorter exits (12/18h) *hurt*; expectancy *rises* with longer holds, peaking 36–48h, then tapers at
72h. Win rate falls as the hold lengthens (fewer time-stop-outs, more 3R targets fill). **No candidate
clears the WINNER gate** (best p=0.34, needs <0.05), so 36–48h is a SUGGESTIVE-not-luck-proof lead, not
a deploy. **DECISION: keep `max_bars=24`** (validated default untouched). DON'T re-run this exact sweep;
the only open follow-up is a separately-tagged forward `_late` (36–48h) paper book to settle
significance over time. Added six `max_bars_*` candidates to the research harness; `data/journal.json`
and the live config UNTOUCHED.

## 69. Psych-level + PVSRA-absorption REVERSAL — HARD NEGATIVE (the SOL $70 bounce was an anecdote) — 2026-06-23 (research-only)

Live anecdote (2026-06-23): SOL short → price hit $70 (round level) → green PVSRA vector (bull
absorption) → reversed up, quick scalp. Tested as a counter-trend candidate: enter at a round
psychological level (`_near_round_level`, scales with price) on a PVSRA absorption climax, **no trend
gate** (raw reversal). PVSRA has no "bull_surge" — the live green vector == `bull_climax`, so
long=round+`bull_climax`, short=round+`bear_climax`. Result (top-10, 1h, ~4000 bars; trend baseline
**+0.067R/663**):

| candidate | n | expR | ΔR | p | verdict |
|---|---|---|---|---|---|
| round_level_vector_long (8h) | 862 | −0.034 | −0.101 | 0.92 | HURTS |
| round_level_vector_long_4 | 911 | −0.032 | −0.099 | 0.93 | HURTS |
| round_level_vector_long_24 | 728 | −0.039 | −0.106 | 0.90 | HURTS |
| round_level_vector_short (8h) | 948 | +0.032 | −0.035 | 0.70 | HURTS |

Per-symbol (long 8h): XRP/SOL/ETH/LINK mildly + (SOL +0.038/134), AVAX flat, BTC/BNB/DOT/DOGE/ADA
negative (ADA −0.26). **Inconsistent, NOT SOL-specific, every variant below the trend baseline, none
significant.** VERDICT: **hard_negative** (`psych_level_reversal_1h_8bar`) — the live SOL win was luck,
not a repeatable edge. **Do NOT deploy; do NOT re-test this config.** `validated_defaults`/`paper.py`/
`cli.py`/`data/journal.json` UNTOUCHED — research-harness candidates only.

## 70. Live 1h resolve deadline shortened 3.0d → 1.0d (_DEADLINE_BARS 72→24) — 2026-06-24 (PR #96, owner-directed)

Owner-directed config change to the live paper book: `_DEADLINE_BARS` in `kudbee_quant/paper/paper.py`
**72 → 24**. The deadline is timeframe-scaled (`_bars_to_days(interval, _DEADLINE_BARS)`), so 1h now
force-resolves at market after **24 bars = 24h (1.0 day)** instead of 72h. Only 1h is scanned today.
Rationale: align the live resolve window with the **validated `max_bars=24`** backtest horizon (the
137K-trade study that validated the edge). Net diff was a single constant — the original ask was framed
as workflow find-replaces, but no `--deadline-days` flag existed and the 3.0d came from this code default;
a CLI-flag route was built then reverted in favor of the one-liner.

**TENSION with §68 (do not conflate):** §68 found shorter time-exits HURT expectancy — but that was the
in-bracket `max_bars` stop, a DISTINCT lever from this live resolution deadline. Live read on the day
(2026-06-24): 6 trades held >24h closed +11.55R combined; owner shortened anyway to match the backtest
condition. **WATCH:** if forward `_cts`/core expectancy drops below the pre-#96 baseline after 50+ trades,
revisit. **HARD NEGATIVE:** do NOT re-open the deadline as a backtest candidate without ≥30 forward
trades under the new 24h window. Full decision log: `docs/decisions/deadline_bars.md` (PR #97).
Companion display-only change this session: `/summary` Telegram voice wording aligned to owner spec
(PR #98) — no R math, no journal write.

## 71. Binary-event filter — no NEW entries near scheduled events (Tino's rule) — 2026-06-25 (PR #102)

`kudbee_quant/intelligence/event_calendar.py` (new) is a **pure, read-only gate** consulted at the TOP of
`paper_scan`, before any signal evaluation. Tino's rule: don't open NEW positions into a known high-impact
scheduled event (earnings, PCE, NFP, FOMC) — a binary move invalidates the technical setup. On a block:
log + Telegram ping (`notify.notify_scan_blocked`) + `return []`. **Blocks NEW entries ONLY** — existing
open/pending trades are untouched, and `data/journal.json` is never written by the gate.
- API: `get_blocking_event(hours_before=4.0, hours_after=1.0)` over an owner-maintained `UPCOMING_EVENTS`
  list + `RECURRING_EVENTS`; `is_friday_close_window()` (≤2h before Fri 20:00 UTC),
  `is_monday_open_window()` (≤2h after Mon 00:00 UTC), `hours_until_event()`. Every fn takes an injectable
  `now` for deterministic tests.
- **Two settled design decisions (don't re-litigate):** (1) the gate is **always-on, no on/off flag**
  (per owner spec — unlike the repo's other gates which default `False`); to keep the existing wall-clock
  `paper_scan` tests deterministic, `tests/conftest.py` has an autouse fixture that **pins the gate open**
  for the general suite, while the gate's own logic is fully covered in `tests/test_event_calendar.py`.
  (2) In `dry_run` the gate still BLOCKS (faithful dashboard preview) but **suppresses the Telegram ping**
  — same side-effect-free invariant as never writing the journal. 511 tests green, ruff clean.
- **MAINTENANCE:** `UPCOMING_EVENTS` is hand-curated — stale entries silently stop gating. Keep it current.


## 72. Chandelier trailing stop — HARD NEGATIVE vs the live rule; do NOT enable `--trailing-atr` — 2026-06-25 (PR #103, research-only)

Backtested the EXISTING chandelier trail (already implemented + OFF in live) head-to-head against the
live bank-half / ride-to-3R rule, over the SAME §41 universe + **1h** TF (10 majors, 2018/2022 analog +
recent windows, `BinanceClient.klines_range`), all **net of maker fees** (0.0004). Harness:
`research/trailing_sweep.py` (imports `bracket_backtest` + the shared `resolve_bracket`; reimplements
nothing) + `tests/test_trailing_sweep.py`; results `research/trailing_sweep_results.md` + 2 CSVs.

STEP-0 gate confirmed real: `resolver.py:137-165` trails at `trailing_atr*atr_at_entry` behind the
favorable extreme and **never loosens** (`max`/`min` ratchet; extreme updated after the stop check → no
look-ahead). The trail lives ONLY on the non-partial path, so "trail WITH the 1R partial" is unsupported
without new resolver logic (NOT tested).

FINDINGS (n≈3,730 baseline trades, net-maker):
- **NO trail multiple clears the bootstrap significance gate** (§19/§23). Best `boot_p(net≤0)` = **0.293**
  at atr=1.0 — i.e. NOT significant. Treat any positive trail number as noise.
- Net R/trade: BASELINE (live bank-half) **−0.0549** (boot_p 1.000, maxDD −216R); atr=1.0 **+0.0064**
  (maxDD −32R); 1.5 −0.008; 2.0 −0.023; 2.5 −0.021; 3.0 −0.019.
- **Runner-capture is the killer (the key risk).** The only net-positive variant, atr=1.0, **cuts 393 of
  479 former +3R runners short (82%), −479.8R on that cohort.** Its slim positivity is pure
  drawdown-collapse, not a new edge — it converts the asymmetric-runner strategy into a flat scalp. Wider
  trails (2.5/3.0) PRESERVE runners (+388/+452R on the cohort) but are net-negative overall.
- **ACTION: keep `--trailing-atr` OFF.** This is now a SETTLED HARD NEGATIVE — do NOT re-test trailing
  without a genuinely new rationale (e.g. a different entry/management pairing), same bar as the §69/§70
  negatives.

CAVEATS (honest):
- **§41 not reproduced in absolute terms.** My ride-3R reproduction here was −0.0151R / n=3540 vs §41's
  reported +0.096R / n=8124 on 1h. The trade-count and sign gap is **UNRECONCILED** (likely evolved
  features/signal or a different cached span). The RELATIVE head-to-head over one identical population is
  internally valid; the absolute R levels are NOT VERIFIED against §41.
- **Secondary, OUT-OF-SCOPE observation (NOT acted on):** over this population the *current live*
  bank-half/BE/ride-3R rule was the **worst** variant (−0.0549R, −216R DD, boot_p 1.000) — materially
  worse than plain ride-3R. That points at the **`be_after_tp1` management**, not the trail, and warrants
  its OWN research before any conclusion. No live change is implied; flagged for a future chat.

## 73. Management geometry settled BACKWARD (A>B), live book runs measured-worst B via PR #94 — plus the 24h-deadline checkpoint verdict — 2026-07-01 (reconciliation, PRs #127/#128)

Reconciles two undocumented sessions (this section was written by the audit chat; sources:
`research/management_geometry_results.md`, `studies/management_shadow_results.md`,
`docs/audits/claude-kudbee-quant-audit-v1-is91p2.md`, PR #94/#116/#118 on GitHub).

**(a) Study #116 — management-geometry backtest (paired, pre-registered).** One common entry
set (validated top-10/1h, net maker, n=3,730 paired) resolved under three geometries via the
shared resolver: **A ride-3R −0.007R** / **B bank-half+BE (live) −0.055R** / **C partial
no-BE −0.042R**. Paired deltas: **A−B = +0.048R (boot_p 0.000)**, A−C +0.035R, C−B +0.013R.
Backward verdict: the partial close is the larger drag, the BE slide the smaller. Research
only — no live change was made or proposed.

**(b) Forward shadow corroboration (shipped inside PR #118 — see its post-hoc audit).**
Re-scoring 112 REAL resolved validated 1h journal trades under A/B/C: A −0.053R / B (live)
−0.155R / C −0.062R → **A−B forward = +0.102R**, corroborating #116's sign. Mechanism
DIFFERS from backtest: forward, the **BE slide** dominates (C−B=+0.093R; the slide
scratches would-be runners); backtest, the **partial close** dominates (A−C=+0.035R).
Small retrospective sample — directional corroboration, not fresh significance.

**(c) Provenance of the live geometry (the audit's finding #1, now traced).** The live
book's `--tp1-frac 0.5` came from **PR #94** (2026-06-24, "bank 50% at TP1, 0.0→0.5",
commit `8f3b7f14`, opened and merged by the OWNER account ~3 minutes apart, same session
as the owner-directed #96/#98). **Deliberate owner-merged change, NOT drift or a merge
artifact** — but it skipped MEMORY/baton/decision-log entirely (this section closes that
gap), and its rationale ("every TP1 touch locks ≥+0.5R") predates the #116/shadow evidence
that ranks bank-half/BE the WORST of the three variants measured. **Standing state: the
live 1h book runs measured-worst geometry B.** Any change to it is a live-management
decision gated on (1) the §41 gap investigation explaining the −0.10R backtest-vs-now
discrepancy and (2) explicit owner sign-off. Do NOT flip `--tp1-frac` on the strength of
this section alone.

**(d) §70 24h-deadline checkpoint — trigger MET, verdict KEEP.** The decision log
(`docs/decisions/deadline_bars.md`) said: revisit if forward core/_cts expectancy drops
below the pre-#96 baseline after 50+ trades. Measured 2026-07-01 (net of venue fees,
1h crypto brackets, resolved_at split at 2026-06-24): **core pre-#96 −0.245R (n=97) →
post-#96 +0.227R (n=56)**; **_cts post-#96 +0.379R (n=36)** (pre-#96 n=1). Post-window
expectancy is far ABOVE baseline → **keep `_DEADLINE_BARS=24`**, nothing to revisit.
Honest caveats: 56 trades is still a small window, the split is not regime-controlled,
and the post period was crypto-friendly — re-check at ~150 trades; the §70 hard negative
(no deadline re-backtest without ≥30 forward 24h trades) is now satisfied on n alone,
but there is no reason to re-open it.

## 74. §41 GAP SOLVED: the §44 VWAP rotation flip erased the validated OOS edge — the live signal has been UNVALIDATED since 2026-06-16 — 2026-07-01 (PR #129, pre-registered, read-only)

Ran `studies/section41_gap_preregistration.md` (PR #117) via `research/section41_gap.py`
(+ 3 regression-lock tests). Results: `studies/section41_gap_results.md` + CSV.

**The reconstruction is EXACT.** Flipping the v_vwap factor back to the §41-era MOMENTUM
sign (the ONLY signal-affecting code change since the §41 run — commit `be69b36`, PR #31,
§44, merged ONE DAY after §41) reproduces the §41 anchor perfectly on today's code + data:
**n=8,124 (identical), +0.0958R (vs reported +0.096), total +778.5R (identical)**, per-window
slices identical (2018 +0.121/n=450; 2022 +0.043/n=951; recent +0.102/n=6,723, p<0.001).
The CURRENT (rotation) signal on the SAME frames: **n=3,540, −0.0151R, boot_p 0.738**.
Residual vs the anchor: **+0.0002R / 0 trades** — inside the pre-registered bar. H2–H5
(geometry/fees/gate/period) all settled NOT-the-gap by inspection/construction.

**What this means (the big one):**
- The "validated +0.096R" belongs to the MOMENTUM-sign signal. **The signal the live bot
  has actually traded since 2026-06-16 has NO validated OOS edge** on this population
  (−0.015R, not significant) and trades a 56%-smaller population. The §44 flip was
  user-directed, shipped LIVE + UNVALIDATED with an explicit "be ready to revert" flag —
  the OOS evidence is now in, and it condemns the rotation sign.
- The long-standing "backtest→live gap" puzzle (§48 note: majors/1h ~breakeven live vs
  ~+0.2R backtested) is largely dissolved: since 06-16 the live book was never trading
  the validated signal in the first place.
- The management studies (#116, shadow, §72 trailing) all ran on the CURRENT-signal
  population — their RELATIVE verdicts (ride-3R > bank-half/BE; trailing dead) stand on
  their own paired pools, but their absolute R levels describe the unvalidated signal.
- Secondary wrinkle (flagged, not chased): #116's n=3,730 vs §72's/this run's n=3,540 is
  an inter-study difference between two current-signal runs, out of prereg scope.

**DECISION REQUIRED (owner's, explicitly NOT taken this run — hard stop honored):**
whether to revert v_vwap to the momentum sign (restores the only signal configuration
with a validated, significant, fee-survived OOS edge) — a live signal change needing its
own PR + owner sign-off. Until then the standing fact is: live book = unvalidated signal
+ measured-worst management geometry (§73). NO change was made to stack.py, the workflow,
tp1-frac, or any live parameter in this unit.

## 75. v_vwap REVERTED to the §41-validated MOMENTUM sign (owner-approved live signal change) — 2026-07-01 (PR #130)

Owner one-tap approval (2026-07-01, this session) acting on §74's evidence: `stack.py`
`v_vwap` restored to `+sign(close − vwap)` — close above session VWAP votes long. This is
the ONLY signal configuration with a validated, significant, fee-survived OOS edge
(**+0.096R net-maker, n=8,124, p<0.001**, reproduced exactly in §74); the §44 rotation
sign (live 2026-06-16 → 2026-07-01) measured **−0.015R / n=3,540 / p=0.74** on the same
frames. Side alignment: the Pine indicator (`kudbee_confluence.pine`, `sign(close−vwap)`)
and the site explainer were NEVER flipped — Python had disagreed with both for 15 days;
the revert re-aligns all three surfaces.

- **New test `tests/test_vwap_sign.py`** pins the momentum sign (and the Pine parity) so
  any future re-flip is a deliberate test-breaking act, not silent drift. (§44 had
  shipped with NO sign-pinning test — that's how it went unvalidated for 15 days.)
- **§74 HARD NEGATIVE re-affirmed:** do NOT re-flip to rotation without fresh OOS
  evidence clearing the significance gate.
- **Forward-scoring note:** journal setups are not tagged by signal version, so score the
  live 1h book in three eras — pre-2026-06-16 (momentum), 06-16→07-01 (rotation,
  unvalidated), post-07-01 (momentum restored). Do not pool across 06-16→07-01 when
  judging the validated config forward.
- **`research/section41_gap.py` flag semantics inverted by this revert** — header note
  added; the committed §74 results/CSV remain the historical record of the pre-registered
  run against rotation-sign code.
- Scope: ONE line in `stack.py` + tests + docs. `--tp1-frac`/management geometry
  UNTOUCHED (still measured-worst B, §73 — a separate owner decision).

## 76. Contamination audit of study #116 → CLEAN RERUN on the momentum population → RIDE-3R SHIPPED to the paper book — 2026-07-01 (PR #131, owner-authorized paper change)

Owner directive: before acting on #116's Ride-3R finding, check whether its data overlapped
the 06-16→07-01 rotation-signal window (§74/§75), then act on the finding same-pass
(paper-only; bounded, reversible).

**(a) Contamination check — the literal answer and the real one.**
- *Bar windows:* CLEAN. `cycle_backtest.WINDOWS` end 2026-06-14, two days before the flip
  went live — no study bar comes from the bad window.
- *Entry population:* CONTAMINATED. `load_cells()` computes entries with
  `confluence_position` as of the RUN date; #116 ran 2026-06-26 on ROTATION-sign code, so
  its n=3,730 population was selected by the signal §74 refuted. Internally-valid pairing,
  wrong population.
- *Forward shadow (§73b):* LITERALLY contaminated — **86% (131/153)** of the resolved
  validated-1h journal trades it drew from were opened in the rotation era. Its
  A−B=+0.102R corroboration is downgraded to anecdotal for the momentum book.

**(b) Clean rerun (same pre-registered script, unchanged; momentum signal via PR #130;
n=8,935 paired — the §41-scale population).** A ride-3R **+0.090R** (boot_p 0.000, and
independently re-confirming the §41 +0.096R anchor) / B bank-half+BE **+0.048R** / C
partial-no-BE **+0.054R**. **A−B = +0.041R, paired boot_p 0.000** — pre-registered gate
passed. Mechanism confirmed: the PARTIAL CLOSE is the drag (A−C=+0.035R); the BE slide is
minor and not significant alone (C−B=+0.006R, p=0.068). Key population insight: on the
healthy momentum population B is *positive* (+0.048R) — the rotation population made B
look like a money-loser (−0.055R) when it was mostly the signal, not the management,
bleeding; but A still beats B by +0.041R/trade with certainty.

**(c) SHIPPED (paper book only, PR #131):** both `paper-scan` steps in `paper-trade.yml`
drop `--tp1-r 1.0 --tp1-frac 0.5` → tp1 unset = **ride-3R, full size to the 3R target**.
Combined with §75, the live paper book now runs the EXACT §41-validated configuration
(momentum signal + geometry A) for the first time since 2026-06-16. Open/pending trades
keep their stamped tp1 and resolve under their entry-time rules; only NEW opens change.
- **Era ledger for forward scoring (supersedes §75's three-era note):** (1) pre-06-16
  momentum+bank-half…(mixed tp1 history, see §49/§94-era); (2) 06-16→07-01 rotation era —
  NEVER pool; (3) post-07-01T21:10 momentum+ride-3R = the validated config. Judge the
  validated config forward on era 3 only.
- **REVERT TRIGGER:** if the era-3 book after 50+ resolved trades runs materially below
  the pre-#96-era baseline, revisit geometry as its own question (same bar as §70's
  deadline watch; don't churn before n=50).

**(d) 🔒 PERMANENT FORWARD RULE — CONTAMINATION-WINDOW CHECK (owner-set, 2026-07-01):**
before shipping ANY change justified by a prior study, verify the study's data window —
BOTH its raw-data span AND the code-era that *selected/generated* its population (signal
version, features, resolver) — does not overlap a since-confirmed bad-data/bad-code
period. If it does: quantify the overlap; if the clean subset still supports the
conclusion at reasonable confidence, proceed with the downgraded evidence noted; if not,
RERUN on clean data before shipping, and ship what the clean data supports — never the
prior conclusion by default. (Also recorded in STANDING USER PREFERENCES.)

## 77. Live bot was scanning a HALF-FORMED candle — fixed to read CLOSED bars only — 2026-07-02 (PR #136, owner-directed)

Found by the 2026-07-02 engine review (`docs/audits/security-review-2026-07-02.md`, finding E3).
Binance `/klines` returns the currently-forming candle as its last row; `paper_scan`
evaluates the signal on `confluence_score(f).iloc[-1]` (`paper/paper.py:264`). The hourly
cron fires ~5 min into a 1h bar, so the "current" bar's close/ATR/EMA/VWAP were all
PROVISIONAL — the bot was reading a candle that was ~8% formed. A bar-close strategy must
read the last CLOSED bar. (Yahoo ingest already dropped its partial tick-row, §29 — the two
paths had silently disagreed since inception.)

**Fix:** `BinanceClient._drop_forming_bar(rows, now_ms)` drops the final row when its
`close_time` is still in the future; wired into both `klines()` and `klines_range()`. It is a
**no-op for historical windows** (a past window's last bar is already closed), so backtest
frames — including the §41 windows — are byte-identical and reproducibility holds. `now_ms`
injectable for deterministic tests (`tests/test_ingest.py`: unit + e2e klines drop).

**Impact (measured live at fix time):** 1/10 top-10 1h signals differed between the forming
bar and the last closed bar — SOL showed +1 long at 60% confluence on the forming bar but
only 30% on the closed bar (i.e. the bot would have opened a trade a completed candle does
NOT support). Varies hourly; the point is the bot no longer acts on provisional data.
**This is a genuine live-path behavior change** (which signals fire) and a plausible partial
explanation of the long-standing live-vs-backtest execution gap (§48/§41): the backtest
resolves on closed bars, but the live scan had been reading forming ones. **WATCH the
post-fix forward record** as a new sub-era on top of the §75/§76 momentum+ride-3R config.
731 tests. E2 (binance.us cross-venue mislabel) remains FLAGGED, not fixed.

## 78. binance.us cross-venue data honesty — silent mislabel guarded + tested (N1) — 2026-07-02

Second instance of the class "provisional/wrong data flows in unnoticed" (the first was
§77's forming candle). Per the standing rule (same mistake twice → guard + test), this is
now permanently guarded.

**The risk (E2):** `BinanceClient`'s endpoint fallback ends at `api.binance.us` — a SEPARATE
exchange with a different order book, liquidity, and prints. On a runner where the global
endpoints (`.com` 451-geo-blocked, `data-api.binance.vision` mirror) both fail, `.us` candles
were returned labeled as the same symbol, silently. Silence was the bug.

**The guard (loud + traceable, never silent):**
- Endpoints split into `_SAME_BOOK_BASES` (`.com` + `.vision`, one book) and
  `_DIFFERENT_BOOK_BASES` (`.us`). `.us` stays a genuine last resort (some regions reach only it).
- Every frame is tagged `df.attrs["source_venues"]`; a fetch that touches `.us` warns loudly
  (`warnings.warn` + a `!! DATA-HONESTY` print visible in Action logs); mixing same+different
  book WITHIN one history escalates.
- **Cache-honesty (caught by /code-review):** parquet drops `df.attrs`, and a cache HIT skipped
  tagging — so on reuse (300s/7-day TTL) a `.us` frame lost its tag+warning, the exact gap the
  guard exists to close. Fix: `DataCache` now persists JSON-safe `df.attrs` into the meta and
  restores them on read; `klines`/`klines_range` re-warn on every cache hit. General fix (any
  frame metadata survives the cache), not a venue special-case.
- Tests (`tests/test_ingest.py`): `.us` fallback tagged+warns; global path not flagged; and the
  reuse path (fetch→cache→hit) keeps the tag AND re-warns.

**Pine parity (N2):** `pinescript/kudbee_confluence.pine` synced to the current engine — VWAP
votes momentum (§75, was already correct), ride-3R default (§76), and signals gated on
`barstate.isconfirmed` (bracket + webhook + both alertconditions) so the indicator never fires
on a forming bar — the §77 closed-bar rule applied to the TradingView surface too.

Not fixed (accepted): a shared `BinanceClient` across threads could race the per-fetch venue set,
but no caller shares one (each builds its own), so it's latent-not-reachable; documented in code.
734 tests. Reviewed via `/code-review` (3 finder angles → the HIGH double-confirmed + fixed).

## 79. DMN open-ended idea generator — the candidate registry becomes generative (N3) — 2026-07-02

`scripts/idea_generator.py` (BRAIN.md Part II, the Default Mode Network) turns the fixed
hand-written candidate `REGISTRY` into a GENERATIVE layer: it composes new candidates by
combining primitives — a regime GATE (vol bands, clean-trend, pullback, not-overextended,
participation) × an execution OVERRIDE (4R/2R target, deep/shallow retrace, wider stop) —
producing dozens of `gen__<gate>__<override>` combos the registry never enumerated.

Honesty rails (unchanged philosophy, §2/§19): it INVENTS NO EDGE — every combo is a
hypothesis fed to the SAME significance-gated harness (`overnight_research.py`; bootstrap
p<0.05 + both-halves-robust before "WINNER"); and it NEVER re-proposes a dead end (skips
anything already in `data/overnight_results.json`). Generated names are namespaced `gen__`
so they can't collide with hand-written candidates; `register_generated(REGISTRY)` merges
them deterministically at harness startup so a queued `gen__*` name resolves to the same
callable. Reuses `overnight_candidates` helpers (`_gate`, `_atr_pct`, `_rolling_pctrank`) —
no reimplementation. CLI: `--list` / `--emit N [--dry-run]`. Tests in `tests/test_overnight.py`
(contract = subset of baseline; deterministic; dedup vs tested + hand-written; resolvable
after register). 737 tests. Direct commit to main (streaming workflow).

## 80. Backend host = Fly.io (Render retired) + two live-wiring fixes — 2026-07-02
Owner asked to "verify the wiring." The marketing site is **live + hardened** on
Cloudflare Pages (`kudbeex.xyz` → 200, full CSP/HSTS/COOP; sitemap/robots/llms 200),
but the **application layer was not wired end-to-end**. Three findings, recorded in
`docs/wiring-verification-2026-07-02.md`:

1. **API never deployed.** `kudbee-quant-api.onrender.com` answered `404 /
   x-render-routing: no-server`. Owner then stated plainly: **not using Render.**
   → Host decision: **Fly.io.** `render.yaml` retired; added `Dockerfile`, `fly.toml`
   (one always-on machine — `min_machines_running=1`, `auto_stop_machines=false` — so
   the TradingView webhook POST is never dropped), and `.github/workflows/fly-deploy.yml`
   (redeploys on code push + hourly for journal freshness; **inert until the
   `FLY_API_TOKEN` repo secret is set** — a green no-op otherwise). Runbook rewritten
   in `docs/HOSTING.md` (Fly `fly secrets set …` replaces Render env vars).
2. **The `/api/*` proxy was Netlify-only.** The site calls same-origin `/api/*` to keep
   CSP `connect-src 'self'`; that rewrite lived in `netlify.toml`, which **Cloudflare
   Pages never reads** → every dynamic call 404'd at the static layer. Fix: Pages
   Function `functions/api/[[path]].js` proxies `/api/*` → the Fly app same-origin
   (`API_ORIGIN` Pages env var overrides the default `kudbee-quant-api.fly.dev`).
3. **PRIVACY LEAK (found + fixed).** Cloudflare Pages publishes the repo root
   (`publish = "."`), so `kudbeex.xyz/data/journal.json` (and every other `data/*.json`)
   was publicly downloadable in full — **including the exact entry/stop/target on OPEN
   positions that `/api/journal` deliberately strips** (the documented stop-hunt /
   front-running vector). Fix: Pages Function `functions/data/[[path]].js` 404s the
   whole `/data/*` tree at the edge. The site only ever calls `/api/*`, so nothing
   legitimate breaks.

HARD-NEGATIVE / permanent rule: **when a static host publishes the repo root, the repo's
`data/` (and any internal JSON) is on the public internet by default.** Privacy stripping in
an API endpoint is worthless if the raw file is also served next to it. Any new deploy target
that serves the repo root must block `data/` (and re-verify with
`curl -o /dev/null -w '%{http_code}' https://<host>/data/journal.json` → 404).

Blocker (owner-side): `fly launch --no-deploy` → `fly secrets set …` → `fly deploy`
(`docs/HOSTING.md`). Also confirm `www` alongside the apex on the Pages custom domain
(the agent proxy couldn't reach `www` to verify — X2). Fixes committed to `main` (streaming).

## 81. `tp-backtest` footgun (wrong-timeframe default) + reconfirmed §10: tighter R:R still loses — 2026-07-03

Owner asked to backtest a tighter exit (1.2R target / 0.5-ATR stop, derived from this
week's average win) after a ~$1400 historical loss. First pass looked great (ADA
+27.5R, SOL +19.8R, ETH +14.5R…) — **it was wrong.** `tp-backtest`'s `--interval`
flag **defaults to `1d`**, not the bot's actual `1h`, and `--oos-frac` defaults to
`0.0` (full-sample, which the tool's own footer admits "flatters"). Re-run correctly
(`--interval 1h --oos-frac 0.3`, same 6 coins) reversed the verdict completely:

| coin | current (3.0R / 1.5-ATR, 1h OOS) | tight (1.2R / 0.5-ATR, 1h OOS) |
|---|---|---|
| ETH | +6.3R (47% WR) | -27.9R (37% WR) |
| SOL | -3.2R | -27.6R |
| AVAX | -12.1R | -23.1R |
| ADA | +20.5R (62% WR) | +5.2R |
| LINK | -7.2R | -7.2R |
| BTC | +5.4R | -13.6R |
| **total** | **+9.7R** | **-94.2R** |

Tighter stops did **not** raise win rate either (more whipsaw stop-outs, not fewer).
This reconfirms the already-settled §10 finding (2026-06-09, proper 1h walk-forward):
widening stop+target together beat tightening them; tightening R:R hurts expectancy.
**No code, Telegram, or workflow changes were made** — the proposed change was caught
before deployment.

HARD-NEGATIVE / permanent rule: **any `tp-backtest` / strategy-geometry result run
without explicit `--interval 1h --oos-frac 0.3+` is not evidence** — the tool's
defaults (`1d`, full-sample) silently produce numbers on a timeframe the bot doesn't
trade, optimistically biased. Always pass both flags explicitly when evaluating a
change to §1's defaults. §1 / `STOP_ATR=1.5` / `TARGET_R=3.0` remain untouched and
validated; do not re-test the "tighten R:R" hypothesis again without a genuinely new
angle (e.g. per-symbol geometry).

## 82. Post-TP1 "stop-to-TP1" management tested — also a loser (new negative, different mechanism than §81) — 2026-07-03

Follow-up to §81: the untested idea flagged there (after TP1 banks, move the
runner's stop to the TP1 PRICE instead of breakeven) was implemented properly —
`resolve_bracket`/`bracket_backtest` gained a new `stop_to_tp1` kwarg (default
`False`, byte-identical to existing behaviour when omitted — same additive pattern
as `trailing_atr`/`mae_giveup`/`time_decay`), exposed via `tp-backtest --stop-to-tp1`
— then backtested correctly from the start (1h, 30% OOS) against the exact
validated baseline (`target_r=3.0 stop_atr=1.5`, same 6 coins as §81):

| coin | baseline (stop→breakeven) | stop→TP1 price |
|---|---|---|
| ETH | +6.0R (46% WR) | -3.1R (40% WR) |
| SOL | -2.0R | -1.6R |
| AVAX | -11.5R | -7.5R |
| ADA | +20.9R (63% WR) | +13.6R (51% WR) |
| LINK | -6.7R | -7.9R |
| BTC | +2.3R | -4.4R |
| **total** | **+9.0R** | **-10.9R** |

**Loses on every single coin.** Mechanism: raising the runner's stop above
breakeven makes it trigger earlier and more often on ordinary pullbacks, killing
runs that would have continued to the full 3R target — worse expectancy per trade,
*and* it exits sooner, freeing the position slot for more (average-quality) entries
(275 vs 222 trades across the same 6 coins/window), diluting further. Keep
`be_after_tp1` = breakeven (the current live behaviour, `stop_to_tp1` stays
`False`). The new kwarg itself is harmless (default-off, tested in
`tests/test_resolver_exits.py`) and can stay in the codebase as a research knob —
just don't arm it. **No live config changed.**

HARD-NEGATIVE: post-TP1 stop-to-TP1 is settled negative on this 6-coin OOS sample;
don't re-test without a materially different angle (e.g. only raising the stop
partway to TP1, not all the way).

## 83. Fable-5 full-codebase review — every subsystem re-read with fresh eyes; findings triaged, docs reconciled — 2026-07-05

Owner directive: with Fable 5 released, sweep the ENTIRE codebase (anything a prior
model wrote) and reconcile every doc/memory layer. Five independent reviewer agents
covered (1) the analytical core, (2) the money-adjacent operational layer, (3) the
research/intelligence layers, (4) infra/deploy, (5) docs+website drift. PR #137 was
also post-hoc audited (**PASS**, `docs/audits/claude-weekly-trades-status-z8thda.md`;
suite 740/740 green). Nothing found invalidates §1's validated defaults. Full triage
lives on the CROSSROADS board (X3, N4–N6); the load-bearing findings:

**Core engine (owner sign-off needed — levels/backtest core is change-gated):**
- **London Brinks box is lookahead** (`levels/builder.py:140-144`): box high/low is
  broadcast to ALL bars of the NY date, including pre-08:00 bars — the NY box right
  below it is correctly `formed`-gated, this one isn't. Contaminates the BTMM
  scenario backtests + research confluence proximity. Same class: `ny_open` leaks to
  pre-08:00 bars (builder.py:129); AWR/AMR lack the §29 stub-period guard.
- **Maker-entry backtests never simulate the fill bar's remaining range**
  (`backtest/bracket.py:148-173` + money.py/execution_modes.py): entry-bar stop-outs
  are impossible by construction, systematically flattering limit-entry expectancy.
  Affects the flagship validated-entry harness; direction of bias is known (optimistic).
- `bracket_excursions` credits the stop bar's favorable extreme to MFE (its own
  docstring's TP-hit-rate equivalence is broken); FVG zones never clear (contradicts
  docstring; skews the live `v_fvg` vote semantics vs what was validated).

**Operational durability (paper book — the "silently stopped trading" class):**
- `journal.save()` is a **non-atomic write** to the canonical money file, and
  `paper-trade.yml` `|| true`s every step, so a mid-write kill commits a truncated
  journal to main and every later run silently no-ops (journal.py:134).
- `check_open()` has **no per-symbol error isolation** — one dead feed blocks the
  entire book's resolution forever, masked by `|| true` (journal.py:252-277).
- **NaN passes the paper-path guards** (`sd <= 0` is False for NaN, paper.py:356) →
  an unresolvable NaN bracket poisons scorecards/API/Telegram totals.

**Research honesty machinery (fix before the next campaign leans on it):**
- `ml/cv.py` purge is entry-time-only — label windows leak across fold boundaries
  (~24-30 bars), inflating the OOS gate the project treats as its honesty check.
- Meta-label features are sampled at the *fill* bar's completed OHLC, not
  decision time (ml/labels.py:128) — train/serve mismatch if ever wired live.
- `scenarios/audit.py` reports `clean=True` on zero checks (vacuous pass of the
  anti-lookahead auditor); overnight harness silently reuses an unbounded-age data
  cache and records verdicts as if fresh (overnight_research.py:122).
- `resample_ohlcv` emits the trailing partial bucket — the §77 forming-candle bug
  one level up (research-only consumers today).

**Infra:** `telegram-register.yml` still self-healed against the retired Render host
daily (FIXED this session → Fly URL); `fly-deploy.yml` pins `flyctl-actions@master`
(mutable) with `FLY_API_TOKEN` and no `permissions:` block — armed the moment the
token is set (X2 step 3); no dependency lockfile + hourly rebuild = unreviewed env
drift; Kestra flows scan top-100 while claiming to mirror the top-10 Action.
**Repo is PUBLIC on GitHub** — so Pages serving the repo root (docs/, research/,
engine source) adds little *new* exposure, but the transparency-vs-privacy posture
is inconsistent (we block `/data/*` on the site while the same file is public on
GitHub) → owner fork X3.

**Docs reconciled this session:** README (Netlify→Cloudflare Pages/Fly),
telegram-setup runbook (fully Render→Fly), telegram-register.yml (Render→Fly),
HANDOFF baton (§82 + merged #137 + stop-to-TP1 no longer "untested"),
AGENT_ORCHESTRATION_LEDGER (serial agreement marked RETIRED + streaming-era gap row
+ REC-014), MEMORY §34/§40 supersession pointers, PHILOSOPHY roadmap checkboxes,
LIVE_TRADING_SETUP walk-forward wording (6-asset validation ≠ top-10 forward book),
EXECUTION_BACKTEST citation, wiring-verification + vector_candle_tracker Render
residue, OPEN_SETUPS historical banner, qa.md phrasing, BRAIN path cites,
site.webmanifest description (was "AI trade signals…" — off-thesis).

**Verified clean (for the record):** resolver stop-first ordering, §75 VWAP sign
pin, §77 closed-bar gating (Python + all Pine firing surfaces), §78 venue tagging,
auth surfaces (fail-closed, constant-time), the paper/live double gate, alert-inbox
idempotency, no public performance claims anywhere on the site.

LESSON (process): a full-codebase re-read by a stronger model is cheap relative to
what it surfaces — but the highest-value findings were all in the SEAMS (atomicity,
error isolation, NaN semantics, fold boundaries, forming buckets), not in the
much-audited strategy math. When auditing again, start at the seams.

## 84. N4 shipped + Branch Execution Ledger + the shallow-clone trap — 2026-07-06 (PRs #140/#138 + streaming)

**N4 journal durability is DONE** (PR #140, owner-authorized merge, 746/746 with 6 new
regression tests): `TradeJournal.save()` / `ChartReviewJournal.save()` / `control.set_paused()`
are atomic (tmp + `Path.replace()`, the DataCache pattern); `check_open()` evaluates each
prediction in its own try/except (one dead feed logs loudly and skips — the book keeps
resolving, partial save beats none); the paper path rejects NaN `atr`/`confluence_pct`/
`direction` (`not (sd > 0)` + `x != x` self-inequality — remember: EVERY comparison except
`!=` is False against NaN, so `sd <= 0` silently passed NaN); `commit_journal.sh` refuses
to commit a `data/journal.json` that doesn't parse. Closes §83's "bot silently stopped
trading" failure class.

**Branch Execution Ledger stood up** (owner-greenlit, `docs/AGENT_ORCHESTRATION_LEDGER.md`
bottom section): all 135 remote branches classified — 102 dead (66 merged + 36
patch-equivalent), 16 superseded, 12 with unique value each carrying a recommended action.
Deletions are gated on CROSSROADS **X5** (owner chose: ledger first, then approve).
Unrecorded findings surfaced by the sweep → CROSSROADS **N7** harvests: conf_70
high-conviction gate (Δ+0.195R p=0.035, `handoff-audit-rk3gn7`, predates §75-§77 — re-verify
before use), psych-1h reversal HARD NEGATIVE, VAH-trap REJECT, missing #102/#14 audit
reports, a possibly-still-real no-JS white-screen site fix.

**HARD LESSON (tooling): the agent container clones this repo SHALLOW.** Against a shallow
clone, `git merge-base` returns nothing for older branches and every branch looks like
"no common ancestor / 1,697 commits ahead" — which pattern-matches to "main history was
rewritten" and is FALSE. `git rev-parse --is-shallow-repository` first; `git fetch
--unshallow origin main` before ANY branch archaeology. (This session nearly reported a
history rewrite that never happened.)

**Process note:** PR #137 was audited TWICE by two parallel 2026-07-05 sessions (both PASS
— `pr-137.md` + `claude-weekly-trades-status-z8thda.md`); their baton writes collided in
`docs/HANDOFF.md`. Same parallel-chat drift class as 2026-06-15; recorded in the ledger's
deviations log. Redundant audits are wasteful but safe; colliding batons are the real cost.

## 85. N5 deploy/CI hardening shipped — 2026-07-06 (streaming, direct-to-main)

All remaining §83 infra items: **flyctl action SHA-pinned** (`ed8efb3` = tag 1.6 — a
moving `@master` in a job with repo-secret access was the §83 supply-chain finding) and
`permissions: contents: read` on `fly-deploy.yml`/`telegram-scheduled.yml`;
**`requirements.lock`** added (full transitive pin, resolved in a clean python:3.11 venv
— the SAME base as the Dockerfile, which now installs from the lock, so the HOURLY
journal-freshness rebuild can't ship unreviewed dependency drift; CI still installs
`requirements.txt` ranges on purpose, to catch upstream breakage early — regenerate the
lock deliberately per its header); **`api.py` webhook self-register base-URL** is now
`?url=` → `API_ORIGIN` (same var the Pages proxy uses) → `https://$FLY_APP_NAME.fly.dev`
→ request base, with uvicorn `--proxy-headers` in the Dockerfile so `request.base_url`
is honest behind Fly's TLS-terminating edge (dead `RENDER_EXTERNAL_URL` removed, §80);
**MATIC dropped** from `config/crypto_universe.yaml` (delisted pair, top-100 loader now
99); **Kestra flows aligned** — they claimed to mirror the proven Action but scanned
top-100 via `universe_specs()`; now `TOP_10_CRYPTO` exactly like `paper-trade.yml`
(§45: the top-100 tail bled -0.50R — a stood-up Kestra would have silently re-run the
refuted experiment); **`/summary` copy fix** — the all-time record sums BOTH venues, so
it now says "across all books", not "on the crypto book". Suite: **747/747** (1 new
`API_ORIGIN`/`FLY_APP_NAME` fallback test). Live path untouched; Fly deploy itself is
still owner-side X2 step 3.

## 86. Telegram full audit — what actually works, why slash commands are dead, fixes shipped — 2026-07-06

Owner: "I still can't use slash commands; I don't think everything's working 100%."
Audited every pathway with LIVE evidence (Actions run logs, `getWebhookInfo`, state files
— not the code's claims). Verdict:

**WORKING (verified in the 2026-07-06 01:18 run log):** the hourly summary ("Summary
sent."), trade-open/resolved pings (paper-scan/journal-check), session-crossover alerts
(correctly skip non-session hours), the failure alert, the :35 `--only-if-open` status
ping, and the heartbeat coverage line (25/24h). `TELEGRAM_BOT_TOKEN`/`CHAT_ID` secrets are
set and sends succeed. (Correction logged: `feat/session-crossover-alerts` IS live on main
— the ledger's B-row was wrong, now fixed.)

**DEAD — slash commands (root cause, 3 stacked):** Telegram has **NO webhook registered**
(`getWebhookInfo` → `url: (empty)`, seen in the 07-05 register-run log). (1) The API the
webhook must point at isn't deployed anywhere — Fly deploy is still owner-side X2 step 3
(Render is retired/dead); (2) the `KUDBEE_API_TOKEN` repo secret is MISSING, so
`telegram-register.yml` skips self-registration even once the API exists; (3) until 07-05
that workflow still pointed at dead Render (already re-pointed to Fly, §83). Cruelly,
`setMyCommands` SUCCEEDS (bot token present), so the command menu shows in the app while
every command goes nowhere — that mismatch is exactly the owner's complaint.

**DEAD — the whole scheduled suite** (live tracker ×48/day, London/NY briefs, daily/weekly
recaps): every feature defaults OFF; `data/feature_flags.json` didn't exist; and
`telegram-scheduled.yml` never forwarded any `TELEGRAM_*_ENABLED` env — so there was **no
working path to enable them at all** (the `/enable` command path needs the dead webhook,
and a flag flipped on the API host wouldn't reach the Actions cron anyway until committed).
Worse, `... || true` + "0 update(s)" made the disabled state look like a healthy quiet run.

**Fixes shipped (this commit):** (i) `telegram-scheduled.yml` now forwards the four
switches from **repo Variables** (`vars.TELEGRAM_*_ENABLED`) — phone-doable enable TODAY:
Settings → Secrets and variables → Actions → Variables → e.g.
`TELEGRAM_DAILY_RECAP_ENABLED=true`; (ii) `data/feature_flags.json` committed (all false,
visible, editable from the GitHub app — second phone path; the cron checks out the repo so
it reads this file); (iii) emitters now SAY WHY they sent zero ("feature 'live_tracker' is
OFF — set repo variable …"), test-pinned (4 new tests); (iv) `telegram-register.yml` names
the real blockers when the API is unreachable. Suite 751/751.

**Slash commands revived WITHOUT a server (owner-approved, same day):**
`kudbee_quant/telegram_poll.py` + `.github/workflows/telegram-poll.yml` — a */10 cron
does getUpdates → the SAME `handle_update` gate/dispatch the webhook uses → replies;
acks server-side via the offset call (stateless, no offset file); **stands down
automatically** the moment a real webhook is registered (Telegram forbids both), so the
Fly deploy just takes over when it lands. Admin commands now actually WORK end-to-end:
the workflow commits `data/control.json`/`data/feature_flags.json` after processing
(`[skip ci]`, rebase+retry) — which the Fly-webhook path can't do (its file writes never
reach the Actions cron); and `/scan` fires `workflow_dispatch` with the job's own
GITHUB_TOKEN (`actions: write`). Expect ~10-20 min reply latency (GitHub cron is
best-effort). Instant replies still arrive with X2 steps 3+6 (deploy + KUDBEE_API_TOKEN).

**Also shipped (owner picks):** entry-fill event — the `pending→open` edge now pings
("📥 Entry Filled") in the hourly event layer; before, a resting limit filling later had
NO ping at all (open ping fires at bracket creation, close ping at resolution). The
"near-miss" pings the owner asked for mostly already existed (tp1_touched,
approaching_stop, deadline_soon, recovered/flipped — events.py, live on the hourly read);
only the fill edge was missing. **`daily_recap` switched ON** via the committed
`data/feature_flags.json` (owner one-tap) — first message ~13:05 UTC daily. Suite
756/756 (5 new tests).

**Process lesion (§86 addendum, guard immediately):** the `cf45aff4` upgrade commit
itself was silently SKIPPED by CI — its commit body contained the literal token
"[skip ci]" in a sentence *describing* the poll workflow's commit behavior, and GitHub
honors skip directives anywhere in the message. Rule: **never write the bracketed skip
tokens verbatim in a commit message unless you mean them** — spell it "skip-ci" when
referring to the mechanism. This commit exists partly to run CI over the skipped tree.

## 87. N6 research-honesty fixes shipped — 2026-07-06 (streaming, direct-to-main)

Closes CROSSROADS N6, the last of the §83-review agent queue. All five items, each
guarded by a new test:

- **`ml/cv.py` purge was entry-time-only, leaking label-end overlap across fold
  boundaries.** A training row entered just before a test fold can still RESOLVE
  (its label finalizes) up to `max_bars` later — possibly inside the test fold's own
  span — so purging only by `entry_time` let that row's label quietly incorporate
  test-span data. Fixed: `purged_walk_forward_splits`/`cross_val_oos` now accept a
  `horizon` (a `pd.Timedelta`) and additionally purge the `[test_start - horizon,
  test_start)` zone. `ml/labels.py::build_dataset` computes it automatically —
  `bar_interval * max_bars`, from each frame's own timestamp spacing — and stores it
  on `meta.attrs["label_horizon"]`, so every existing caller (`meta_model.evaluate`,
  the three `scripts/validate_*.py` campaigns) gets the fix for free with no call-site
  changes required.
- **`scenarios/audit.py` could report `clean=True` on ZERO checks** — either the
  input series was too short (`n <= min_history + 5`, previously returned
  `AuditResult(name, 0, 0, True)`) or every candidate bar raised inside
  `scenario_fn`/`build_fn` (silently `continue`d, `checks` stayed 0). Since
  `mismatches == 0` is trivially true over an empty set, a scenario that literally
  never got tested could sail through `audit_all`'s table as "clean." Fixed both call
  sites (`clean = checks > 0 and mismatches == 0` at the end; the short-series early
  return now returns `False`) AND added a hard guard in `AuditResult.__post_init__`
  that raises if ever constructed with `clean=True, checks=0` again — the invariant
  no longer depends on every call site remembering it.
- **`scripts/overnight_research.py`'s parquet cache had no staleness check** — a
  network blip on `load_ohlcv` fell back to whatever cache existed, however old,
  forever, while the findings report's "Last run" timestamp implied current data.
  Fixed: the cache file's own mtime is the stamp (no new file needed); a fallback
  older than `MAX_CACHE_AGE_HOURS` (72h) is refused and the symbol skipped, same as
  "no cache at all."
- **`ingest/resample.py` could hand a PARTIAL trailing bucket downstream** looking
  like a normal closed bar — e.g. resampling 1h data to 3h buckets when only 2 of the
  3 constituent hours have arrived yet. Same failure class as the §77 forming-candle
  bug, one level up. Fixed: a bucket only counts as closed once the source data
  reaches (or passes) its END boundary (`agg.index[-1] + to_offset(rule)`); otherwise
  it's dropped. Deliberately conservative — a historical slice that happens to end
  exactly on a bucket boundary loses one trailing row too, an inconsequential cost
  next to trading a partial bar as if it were closed.
- **`memory/registry.py`'s `overnight_candidates` import swallowed ALL exceptions**
  silently, leaving a broken import indistinguishable from "no candidates exist yet"
  (`validated()`/`by_status()` would just look thin). Fixed: logs a loud warning
  naming the gap (`logger.warning(..., exc_info=True)`) before falling back to
  `REGISTRY = {}` — still non-fatal (the registry still constructs with the
  baseline), but no longer silent.

None of these touch the live/paper execution path or change any validated strategy
default — purely measurement/tooling honesty, per the §83 review's original framing.
Suite: 772/772 (756 baseline + 16 new tests across `test_ml_cv.py`, `test_ml_labels.py`,
`test_btmm_audit.py`, `test_overnight.py`, new `test_resample.py`, new
`test_memory_registry.py`).

## 88. N7 ledger harvests — three unrecorded verdicts, two audit reports, one already-fixed site bug — 2026-07-06 (streaming, direct-to-main)

Closes CROSSROADS N7, the last item in the §83-review agent queue. All content pulled
directly from the source branch commits (not re-derived), each landed with a provenance
note. No code changed except where noted.

**Unrecorded research verdicts, now in MEMORY (all historical — none re-run this session):**

- **conf_70 high-conviction gate** (`claude/handoff-audit-rk3gn7`, 2026-06-12): harness
  WINNER over full history — Δ+0.195R vs baseline (+0.353 vs +0.158), **both halves
  positive** (+0.151/+0.227), bootstrap p=0.0355, keeps 18% of trades, Sharpe 0.10→0.20,
  maxDD −25.5R→−9.5R. Corroborated live at the time (5 forward trades, 3 wins, +1.40R/
  trade) and by a separate lab slice (§16). `conf_60` HURTS both backward and forward —
  the conviction signal lives at the TOP of the scale, not the middle; `conf_80` was THIN
  (n=50). Under family-wide BH-FDR (41 candidates that pass) it did **not** survive as a
  family-wide winner, only as the top candidate with out-of-family corroboration — never
  "proven," per the harness's own honesty rule. **RE-VERIFY CAVEAT: this measurement
  predates §75 (VWAP momentum revert), §76 (ride-3R), and §77 (forming-candle fix) — the
  live signal has changed underneath it since. Do not treat as current; re-run before
  acting on it.**
- **psych-level + PVSRA-absorption reversal** (`research/psych-level-reversal-1h`,
  2026-06-24): **HARD NEGATIVE.** Every variant (long 8/4/24-bar hold, short) HURT vs the
  +0.067R trend baseline over ~4000 bars/top-10 crypto; per-symbol effect was inconsistent
  (not SOL-specific despite the live anecdote that inspired it — SOL was actually one of
  the mildly positive ones, ADA the worst at −0.26R). Do NOT deploy, do NOT re-test this
  exact config (round-level + PVSRA climax, no trend gate) without a genuinely new angle.
- **VAH trap-reversal** (`claude/vah-trap-reversal-study`, 2026-06-26): **REJECT**,
  pre-registered gate failed on significance. Qualifying signals (within 0.5·ATR of prior-
  session VAH + a rejection candle): n=101, mean −0.033R, boot_p=0.634 (need <0.05) — fails
  outright despite a directionally-better mean than the −0.055R full-population baseline.
  Secondary/descriptive-only split (shorts n=31, +0.132R, boot_p=0.268) leans the thesis
  direction but is far too small and non-significant to rescue — per the pre-registration's
  own hard rule, not wired, no post-hoc exception.

**Audit reports landed** (`docs/audits/pr-14-audit.md`, `docs/audits/feat-binary-event-filter.md`
— both existed only on branches that never reached `main`; copied verbatim with a
provenance note, not re-verified against current code): PR #14 (top-100 foundation +
review skills, 2026-06-14, PASS, 254/254) and PR #102 (binary-event filter, 2026-06-25,
post-hoc PASS, 520/520).

**No-JS white-screen site fix — CHECKED, already live, no action needed.** The ledger
flagged this as "looks still-applicable, re-test." Verified against current `main`:
`assets/css/style.css:517-525` already carries the exact fix from
`claude/kudbeex-blank-page-q6pdql` (`.reveal` visible by default, fade-in gated under
`.js-anim` which `assets/js/main.js:43` only adds once JS is confirmed running) — it must
have been carried forward through a later merge. All three affected pages (`index.html`,
`compare.html`, `blog/index.html`) still use `.reveal`. Confirmed the two other unscoped
`opacity: 0` rules in `style.css` (lines ~310, ~808) are unrelated `:hover`-only decorative
pseudo-elements, not a repeat of this bug class. Nothing to ship here.

This clears CROSSROADS N7 to zero — the agent-side queue from the §83 review is now
fully done (N4-N7 all shipped). It also unblocks the Branch Execution Ledger's section-C
deletions (the two branches carrying real value — `handoff-audit-rk3gn7` and
`handoff-audit-8aps4t` — have now had their value harvested and can move to the delete
list; `vah-trap-reversal-study`, `psych-level-reversal-1h`, and `kudbeex-blank-page-q6pdql`
were already section-B branches whose content is now fully captured here too).

## 89. Fly deploy deliberately deferred by the owner + a one-shot bootstrap script to minimize the remaining friction — 2026-07-06

The owner was asked directly (`AskUserQuestion`) how to close the last gap between this
repo and what's live: deploy the API/dashboard/Telegram-webhook backend to Fly.io (X2
step 3), which structurally requires `flyctl` authenticated to the owner's own Fly
account — no agent can do this on the owner's behalf. **Owner chose to self-serve it
later via `docs/HOSTING.md`.** This is a deliberate deferral, confirmed via live job logs
(not assumption): `fly-deploy.yml`'s "Set up flyctl"/"Deploy" steps skip on every single
run because `FLY_API_TOKEN` is genuinely unset. Do not re-raise this unprompted in a
future session — only act on it if the owner brings it up.

**What IS in sync regardless:** the marketing site (Cloudflare Pages) auto-deploys from
`main` on every push — confirmed green on every commit this session. Only the API
backend/Telegram webhook piece is missing; the static site content is never stale.

**To shrink the remaining friction as much as possible without the owner's live
participation**, added `scripts/fly_bootstrap.sh`: collapses `docs/HOSTING.md`'s 6 manual
steps into one script (idempotent — safe to re-run) that creates the app, auto-generates
the two pure-random secrets, prompts (hidden input) for the two the owner must choose,
deploys, smoke-tests `/api/health`, and prints the one Fly deploy token that still has to
be pasted into GitHub's UI by hand (a script has no path to write a GitHub Actions secret
without an even bigger credential than the task needs). 5 new tests (syntax, strict mode,
no-hardcoded-secrets, fails loudly without flyctl) — can't test the real Fly calls
without a real account, so these pin what's checkable: it parses, it's safe, and it fails
closed rather than silently. Suite: 777/777.

## 90. N2 phases (b)/(c): TradingView indicator suite split into standalone tools — 2026-07-06

Closes the last open item on CROSSROADS N2 (phase (a), the combined Confluence Engine
sync, shipped 2026-07-02 per §78). Split the reusable pieces of
`pinescript/kudbee_confluence.pine` into 3 new standalone indicators — traders who want
one read without the full execution overlay can now add just that piece:

- `kudbee_session_killzones.pine` — NY-local session shading (asian/london/ny) +
  the 5 ICT killzones + the London-NY overlap window, plus two literal Brinks boxes
  (EU 08:00-09:00 UTC, NY 08:00-09:00 NY) drawn from real high/low accumulation over
  the window. Built **causally from scratch** (box only appears once its own window
  has closed) — does NOT inherit the known EU-Brinks lookahead bug flagged in
  `levels/builder.py` (CROSSROADS X4, still open/owner-gated); a chart tool has no
  excuse to preview an unformed window. Carries an explicit HONESTY note pointing at
  the hour-map finding above (§62-era): killzone hours ran *worse* than off-hours on
  the 24/7 book the bot trades (+0.021R vs +0.102R) — this is a discretionary context
  read, not a validated signal, and the header says so.
- `kudbee_mlevels_pivots.pine` — daily/weekly/monthly opens, ADR/AWR/AMR bands
  (configurable lookback), classic floor pivots (PP/R1-3/S1-3) from the prior complete
  NY day, and the Traders-Reality M0-M5 midpoint grid. Formulas match
  `kudbee_quant/levels/builder.py` (`build_levels`/`MLEVEL_COLUMNS`) exactly; built via
  `request.security` so the chart never depends on the Python engine.
- `kudbee_confluence_meter.pine` — the 10-factor dashboard table + triangle markers on
  a fresh actionable read, with no entry/stop/target bracket drawn (that's what
  "Kudbee Confluence Engine" is for). Same closed-bar gating (§77) and VWAP-momentum
  sign (§75) as the combined script.
- `pinescript/pvsra_vector_candles.pine` (PVSRA candles) already existed as a
  standalone script from an earlier, unrecorded pass — verified it faithfully mirrors
  `kudbee_quant/signals/pvsra.py`'s thresholds (climax_mult=2.0, rising_mult=1.5,
  lookback=10) and needed no changes.

No Python/engine/live-execution code touched — Pine-only, marketing/tooling surface.
Direct commit to `main` (small, verified, non-risky per the streaming workflow).

---

## §95 · Telegram loop + data-accuracy hardening (2026-08-21)

Action: the owner reported (a) the every-5-min status ping was too noisy, (b)
`/back status` / `/back help` echoed but returned no data, (c) `/levels` `/history`
`/vectors` always said "no data". Recon + fix:

- **Root causes found:** status ping cadence was `*/5 * * * *` (paper-status.yml);
  `dispatch` only knew `/status` so `/back …` hit the "Unknown command" branch; and
  the three data commands queried **Cloudflare D1 which was never provisioned**
  (CROSSROADS X2 / §67) — so they always returned empty. That D1 gap is the REAL data
  bug, not a display one.
- **Fixes shipped (merged to `main`, CI green 772/772, run 32444345691):**
  - `paper-status.yml`: 5-min → **hourly** (`0 * * * *`), still `--only-if-open`.
  - `telegram_commands.py`: `/back` prefix aliased to strip (so `/back status` ==
    `/status`); `symbols.normalize_symbol` added so `/levels btc` → `BTCUSDT`;
    `/levels` `/history` `/vectors` now read a **local-JSON fallback**
    (`intelligence/local_store.py` → `data/levels_snapshot.json` / `vectors_snapshot.json`)
    written each scan from the real engine (`build_levels` / `pvsra`), D1 still tried
    first if ever provisioned.
  - `telegram_poll.py` / `api.py` / `notifications/telegram.py`: honor Telegram's `ok`
    field (a 200 with `ok:false` was wrongly "success"); poll stands down on the 409
    "conflict" (overlapping pollers/webhook) instead of silently 0 updates; webhook
    catches handler exceptions and ACKs (was 500 → Telegram retried forever).
  - `notifications/notify.py`: `_g` renders NaN/inf as `?` not literal "nan".
- **Defensive live-money guards (audit §live-bug-6 / #7) included in the same branch:**
  `live.py` rejects non-finite size (`if not (size_usd > 0)`); `killswitch.py` counts an
  unparseable `resolved_at` as TODAY (fail-closed) + guards non-finite PnL. These are
  read-only on the kill-switch/size path — **no validated-core or live-execution change.**
- **Caveat (owner decision still open):** E3 (live scan reads a half-formed candle) is
  the highest-value strategy tweak but changes which signals fire on the live path →
  owner sign-off, NOT shipped. Live-money audit items #1–#5 remain gated (CROSSROADS X1).
- **Lesson:** D1 "silent no-op" recorders hid a real data gap for weeks; any recorder
  that depends on unprovisioned infra must emit a visible "disabled" signal, not fail
  quiet. Local-JSON fallback is the interim fix until D1 is provisioned (X2 step 3+6).


## §96 · Silent-failure sweep: snapshots never committed, /vectors wrong, /scan 404, Worker dark (2026-12-02)

Owner-requested audit (status + D1 assessment + ranked improvements). **No strategy,
live-execution, or money-path code touched.** Brain region: 🫀 Brainstem (paper loop +
Telegram nerves) / 🧭 Anterior cingulate (error monitoring).

**Measured status (Actions API, 2026-12-02):** every workflow green — paper-trade 98/98
success since its 2026-11-03 rename, telegram-poll / heartbeat / status-ping /
scheduled all `success`. BUT green ≠ healthy:

- **The "hourly" scan runs ~3×/day.** `paper-trade-confluence.yml` fired 2–4 times per
  day 11-13→11-30 and **once** on 12-01 and 12-02 (heartbeat confirms: 8–13 h gaps).
  **Zero `workflow_dispatch` runs from the Cloudflare Worker since 11-03** (the only 3
  are the owner's manual runs that day). The 11-03 rename was committed to
  `wrangler.toml` but the Worker only changes on `wrangler deploy` — so the live Worker
  is either dispatching the deleted `paper-trade.yml` (404 every hour), has an expired
  `GH_TOKEN`, or isn't deployed. Can't see which from a container. **Owner action:**
  `cd cloudflare/trade-bot-cron && wrangler deploy` (+ `wrangler secret put GH_TOKEN` if
  401). Consequence: the forward record since 11-03 is a sparse, scheduler-biased
  subsample of 1h signals (limit orders get fewer re-checks; resolution is late).
- **Three silent bugs, FIXED + test-pinned this turn:**
  1. `data/levels_snapshot.json` / `vectors_snapshot.json` (the §95 local-JSON fallback)
     were written each scan but **never committed** — `scripts/commit_journal.sh` only
     staged journal/inbox/heartbeat/notify_state. telegram-poll runs on a fresh runner,
     so `/levels /history /vectors` still answered "no data" after §95 claimed them
     fixed. Now staged + treated as regenerable on rebase conflict.
  2. `local_store.persist_vectors` read non-existent `candle_high/candle_low/recovered`
     columns → stored the **50 oldest** climaxes, recovered or not, with blank zones;
     `/vectors` called them "active". Now mirrors the D1 tracker's recovery rule
     (`RECOVERY_TOLERANCE` 0.3%), keeps only unrecovered, newest 50, real zones +
     `days_open`. Live BTC check: 11 genuine unrecovered vectors vs 50 blanks before.
  3. Telegram `/scan` dispatched `paper-trade.yml` (deleted 11-03) → 404 "Dispatch
     failed". Now `SCAN_WORKFLOW = "paper-trade-confluence.yml"`; Worker JS fallback
     updated. `tests/test_workflow_refs.py` fails CI if any dispatched workflow name
     (Python, wrangler.toml, worker.js) doesn't exist — a rename can't silently orphan
     a dispatcher again.
- **Also:** `telegram-heartbeat.yml` now appends `last scan Xh ago` (⚠️ STALE >2h, from
  `data/heartbeat.json`) and `curl --fail`s, so a dark scheduler shows up on the owner's
  phone instead of hiding behind green runs. (At write time it read 11.4h ⚠️.)
- **Lesson (second occurrence of §95's lesson → convention):** "written" ≠ "reachable".
  A fallback that crosses runners must be committed AND have a test that the consumer
  sees it; a dispatcher must be pinned to an existing file. §95 shipped a fix that was
  never exercised end-to-end — verify features from the consumer side.

**W1 trigger has long since fired (era-3, 1h, created ≥ 07-01, gross R, approximate):**
`_tf` book (all conf buckets) n≈688, ≈+0.04R/trade gross → ≈ −0.07R net of the
~0.111R/trade fee; `_cts` book n≈363, ≈+0.086R gross → ≈ −0.025R net. **SUPERSEDED by
§97's exact per-trade-fee numbers (core −0.050R, _cts +0.005R, both n.s.) — the flat
0.111R fee approximation here overstated costs.** 50pct bucket
alone: `_tf` +0.114R (n=436), `_cts` +0.255R (n=216); 60/70pct buckets negative. These
are DESCRIPTIVE (not significance-gated, scheduler-biased sample per above) — the W1
fork is the owner's; nothing changed.

**D1 assessment:** `d1_client.py` (REST, raises if unconfigured) → `level_recorder.py`
(INSERT OR REPLACE per date/symbol/tf) + `vector_tracker.py` (insert/recover/days_open),
driven by `cli._record_intelligence`, which returns early when `D1_DATABASE_ID` is unset
and wraps every write per-symbol — fail-closed / non-blocking, the trading path is done
before it runs. Commands read local_store FIRST, D1 second (try/except → empty). Note
`_record_intelligence` runs after every `paper-scan` (`cli.py:729`) but returns at once
because NO workflow passes `D1_DATABASE_ID` — so even a provisioned D1 would stay empty
until `CF_ACCOUNT_ID/CF_API_TOKEN/D1_DATABASE_ID` are added as Actions secrets AND wired
into the scan step's `env:` (plus `wrangler d1 create` + migration + the toml id).
Recommendation: **stay on committed local JSON** (now actually works); provision D1
only when a query need appears that git JSON can't serve (multi-month level history,
cross-symbol SQL).

## §97 · Phone-doable Worker redeploy + bootstrap CI on the scorecard + the honest era-3 read (2026-12-02)

Owner on a phone, can't run wrangler → made the remaining fixes tap-only. Brain region:
🫀 Brainstem (trigger) / 🧭 Anterior cingulate (measurement honesty).

- **Root cause of the dark Worker, very likely:** `wrangler.toml` carried an ACTIVE D1
  binding with `database_id = "REPLACE_WITH_DATABASE_ID"`; `wrangler deploy` validates
  D1 bindings against the account, so any redeploy after that block landed would fail.
  The Worker never reads `env.DB` → binding commented out (dry-run with wrangler 4.165.0
  passes). CI guard: `test_worker_toml_has_no_active_placeholder_d1_binding`.
- **`.github/workflows/worker-deploy.yml`:** deploys the Worker from Actions (manual tap
  or any push under `cloudflare/trade-bot-cron/`), pinned `wrangler@4.165.0`. Needs repo
  secrets `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (clean notice-only no-op
  without them); optional `WORKER_GH_TOKEN` re-sets the Worker's `GH_TOKEN`; always
  pushes the existing `TELEGRAM_*` secrets so a failed dispatch now pings Telegram.
- **Worker now also dispatches `telegram-poll.yml` hourly** (`WORKFLOW_FILES`) — slash
  commands answer within the hour instead of the ~2×/day the 4-hourly GitHub cron gives.
- **`scorecard` gained a bootstrap 95% CI + `sig` (+/−/n.s.)** per book (5000 resamples,
  fixed seed), in the CLI table and the Telegram digest. **Informational only — the
  KEEP/REVERT/WAIT rule (sign of net mean at n≥30) is unchanged**; tightening it to
  "CI excludes zero" would alter the measurement thesis → owner call.
- **Era-3 (W1) honest read — `scorecard --since 2026-07-01 --mode all`, net of
  per-trade fees:** core n=694, **−0.050R/t**, 95% CI [−0.164, +0.065], maxDD −135.7R;
  trend(_cts) n=367, **+0.005R/t**, CI [−0.164, +0.173], maxDD −77.7R; overall n=1061,
  −0.031R/t. **Neither book is distinguishable from zero after fees.** The naive verdict
  prints core=REVERT / _cts=KEEP, but both are n.s. Caveat: sample is scheduler-biased
  (§96, ~3 scans/day since 11-03). No strategy change made — owner fork (CROSSROADS W1).
- Not done (honest): dropping `fly-deploy.yml`'s no-op hourly cron (unproven benefit,
  touches the owner-deferred Fly path); SQLite journal export (low value for a phone
  owner — revisit if ad-hoc SQL is ever wanted).
- **DEPLOYED 2026-12-02 ~23:14 UTC** via `worker-deploy.yml` after the owner added
  `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (Worker version `ab9a3d3e`, cron
  `0 * * * *`; Worker `TELEGRAM_*` secrets synced). First run failed: wrangler 4.165
  needs Node ≥22.12 → workflow bumped to Node 22 (lesson: check a pinned CLI's engine
  requirement, not just its age). `WORKER_GH_TOKEN` not set — the Worker kept its old
  `GH_TOKEN`; first-tick verification decides whether that token still works.
- **First tick (2026-12-03 00:00 UTC): Worker FIRED, all 3 dispatches 401 "Bad
  credentials"** — the Worker's stored `GH_TOKEN` is dead. So the Worker had two
  independent faults (undeployable toml + expired PAT); the new Telegram failure alert
  surfaced the second within one tick. Fix = owner creates a fine-grained PAT →
  `WORKER_GH_TOKEN` repo secret → re-run `worker-deploy.yml`.
- **2026-12-19:** re-ran `worker-deploy.yml` (version `f68ca9e1`); log: `WORKER_GH_TOKEN
  not set`. 16 days, zero Worker dispatches. Verify the secret exists via the deploy
  log line `set GH_TOKEN` — the agent proxy blocks listing repo secrets.

## §98 · Cloudflare Worker trigger RETIRED + Telegram scheduler line de-nagged (2026-12-25)

Owner: "I don't want to worry about the Cloudflare worker. I want to focus on what's
working." Brain region: 🫀 Brainstem (trigger).

- **Source of the error spam:** the Worker's `GH_TOKEN` was dead (§97), so each hourly tick
  got three 401s and sent one "workflow dispatch FAILED" alert. It has started zero scans
  since at least 2026-11-03, so turning it off costs no coverage.
- **Fix:** `crons = []` in `wrangler.toml` (an explicit empty list clears the deployed
  schedule; omitting the key leaves it). Guard: `test_worker_cron_is_retired`.
- **Scheduler line:** "79% dropped — deploy the external trigger" meant "scans ran in 5 of
  24 clock-hours", NOT dropped trades. It now reads `⏱ Last scan 1m ago • scanned in 5 of
  the last 24 hours`; ⚠️ appears only past 12h without a scan (was 75 min, or 2h in
  `telegram-heartbeat.yml`), because 4-7h gaps are GitHub's normal delivery here.
- **Accepted cost:** ~3-5 scans/day, so setups that form and expire between scans are never
  logged and the W1 sample stays scheduler-biased (§96).

## §99 · What the live trades can and can't tell us + 400k fresh candles: core edge real but thin, no filter survives, missed scans cost the most (2026-12-25)

Owner asked for a better strategy from the live data. Brain region: 🧭 Anterior cingulate
(measurement honesty). Read-only; **no live rule changed**. Scripts: `journal_edge_study.py`,
`fresh_window_test.py`, `variant_search.py`, `runner_check.py` (all in `scripts/`).

- **Live journal alone can't tune anything.** Current-rules era = 996 unique trades (171
  signals were logged by BOTH books, so §97's n=1061 double-counts). Net −0.019R, CI
  [−0.21, +0.18] resampling days. 61 slices found on Jul-Aug kept their sign on Sep-Dec 52%
  of the time (a coin flip). Seeing a true +0.10R edge needs ~7,600 trades.
- **50%-bucket-only (CROSSROADS W1b): REJECTED.** It looked great live (+0.097R vs −0.200R,
  p=0.004, all five months) and agreed with §41, but failed on 2019-01→2022-05 +
  2022-09→2024-05 (n=14,949): −0.024R vs 60%+, p=0.80. Don't re-propose.
- Also failed there: 4+ coins at once, London shorts, after-a-loss. **Weekend entries** were
  worse (−0.10R, p=0.02), short of the pre-set p<0.01, and skipping them hurt 2024-26.
- **Core rules on that fresh history: +0.095R net** of taker fees, CI [+0.048, +0.142],
  fill-candle stops counted. Positive every year but thin lately: 2019-22 ≈ +0.10 to +0.15R,
  2023-24 ≈ +0.015R. Look-ahead check on signals: 0/2880 mismatches.
- **Fill-candle blind spot (X4) sized:** 3.7% of trades; flatters net by ~0.014R.
- **12 rule variants**, chosen on 2019-22, judged on two later windows: the pick (2.5-ATR
  stop, 2R, 48h) lost to the live rules in both. No change adopted.
- **LEAD, not proven: let winners run (no 3R cap, 72h time exit, same stop).** More total R in
  all three windows and on 10/10 coins; +551R over the two later windows (p=0.045, noticed
  after the fact). But: 22% win rate, bigger drawdowns in two of three windows, only +83R of
  that remains without its best 5 weeks, and it trailed in 2022 and 2026.
- **Live tracks the backtest** in the same months (Jul −0.30/−0.11, Aug −0.02/+0.03, Sep
  +0.31/+0.30, Nov +0.21/+0.27, Dec +0.12/+0.35), so execution isn't broken. But since
  September live logged 365 trades vs 699 available: ~+83R vs ~+211R in the backtest. **Missed
  scans are the largest gap we can measure.** (Backtest assumes every touched limit fills.)

## §100 · Hourly scan clock (no Cloudflare) + "let winners run" paper test book (2026-12-25)

Owner approved both (CROSSROADS X7, X8). Brain region: 🫀 Brainstem (clock), 🧭 Anterior
cingulate (test book). Paper only; core and `_cts` trading rules unchanged.

- **Clock:** `hourly-clock.yml` runs `scripts/hourly_clock.sh`, which waits inside one job,
  dispatches the paper scan at :02 each hour, and hands over to a new copy after ~5h20m
  (GitHub's job limit is 6h). Built-in token, no secret to expire. The 6-hourly cron restarts a
  broken chain; three failed hours in a row = red run + one Telegram alert, no endless loop.
- The scan's own cron stays as a backup and skips itself if that hour was already scanned.
  Scans now check out the newest `main`, not the commit at queue time.
- **Caveat:** this keeps a GitHub runner waiting around the clock. Free on a public repo, but
  GitHub could object to always-on jobs; the fallback is the old ~3-5 scans/day.
- **Test book:** setup suffix `_run` (`paper-scan --let-run`): core's signals, entry and stop, a
  nominal 99R target (never expected to be hit) and a 72-bar exit.
- **Kept apart via `main_book()` / `is_test_book()`** in `journal/journal.py`: the test book has its
  own per-coin risk count (core + `_cts` already fill the 2% cap) and is left out of every headline
  total and per-trade ping. It shows as one Telegram summary line and its own scorecard row. **Any
  new code that totals `journal.predictions` must go through `main_book()`.**
- **Bug fixed on the way:** `paper.py` imported `.intelligence` instead of `..intelligence`, so every
  scan silently skipped saving the `/levels` and `/vectors` snapshots.
- Tests: `tests/test_runner_book.py`, `tests/test_hourly_clock.py` (fake GitHub + fake time).

## §101 · Data files for AI agents (2026-12-25)

Owner wants outside agents to have as much of the bot's data as possible. An agent reading the raw
journal had quoted all-time as −75R; that is before fees, and after fees it is −267R. Brain region:
🧭 Anterior cingulate.

- Every scan runs `cli agent-brief` (`kudbee_quant/agent_brief.py`) and commits
  `data/agent_brief.md`, `data/agent_brief.json` and `data/trades.csv`. `llms.txt` and `README.md`
  point there.
- Results come after fees first, split by period, book, coin, side, confluence and month, with a
  count of unique signals (core and trend log many of the same ones).
- The repo is public, so these files are too. They add nothing that `data/journal.json` did not
  already show. Never put keys, balances or real-money positions in them.
- Telegram trade alerts (opened, closed, batched lists, position updates) and `/status` show the
  trade's journal ID, the same one as in `data/trades.csv`.

## §102 · Vector-zone proximity: no filter adopted (2026-12-25)

`scripts/vector_zone_study.py`, live rules, taker fees, fill-candle stops counted, causal zones,
2 ATR, three conditions fixed before the first run (10 coins, 1h).

- 2019→2024 (14,941 trades): a same-colour zone BEHIND the entry adds nothing (+0.012R, p=0.34);
  any-colour behind, nothing (-0.016R). A zone AHEAD was worse (-0.103R, p=0.0025, both windows).
- Confirmation 2024-06→2026-12 (8,486 trades): ahead -0.027R, p=0.28, worse on 6/10 coins.
  **Did not confirm.** No filter, no live change.
- ~70% of signals have a zone ahead and those trades are still net positive, so skipping them
  loses total R (+214R vs +549R on the confirmation window).
- The PVSRA shift(1) A/B (before/after #145) was PnL-neutral (+0.0004R/trade); that run used the
  engine that skips the fill candle, so its +0.109R level is slightly flattering.
- Owner asked (2026-12-25) to record it: new 1h crypto paper trades carry `zone_ahead` (journal + trades.csv),
  computed on 10k bars. It changes no trading decision. Re-judge only on trades tagged from now on.
- Untested: higher-timeframe zones, zones stacked in one band, zone + FVG overlap.

## §103 · Telegram commands answered hourly (2026-12-25)

No webhook is registered (Fly not deployed: no `FLY_API_TOKEN`), so `telegram-poll.yml` is the only
command path. Its 4-hourly cron was often late or skipped. The hourly scan clock now starts it
after each scan dispatch. A push to the clock script takes effect only when the running clock job
hands over (up to ~6h), or if that run is cancelled and restarted.

Added `/trades` (full detail per open trade) and `/strategy`; new trades record each factor's
vote (`factors`). Open question: Tino reads a green vector at the highs as NOT a buy (third-party
digest quote); our `v_vector` vote counts every bull climax as long.

## §104 · Vector vote read Tino's way: no difference, unchanged (2026-12-25)

`scripts/vector_vote_study.py`, 10 coins, 1h, three windows, fill-candle stops and taker fees.
Net R/trade: current +0.0846, vote removed +0.0872, flipped +0.0869, flipped only at 24-bar
extremes +0.0832 (all p >= 0.26, none better in all three windows). Total R is highest with the
current vote. The vector vote adds nothing measurable either way. This tests only the vote, not
his full method (sessions, levels, zone reactions).

## §105 · Hourly trade detail (2026-12-25)

After each hourly summary a second, silent message lists every open/pending trade with its factor
votes and one rotating strategy note. On by default; `/disable hourly_detail` turns it off.

## §106 · Outside-the-box confluences: none adopted (2026-12-25)

`scripts/confluence_lab.py`, 1h top-10, live rules, fill-candle stops, taker fees. Eight tests
fixed in advance on 2019 to 2024-06 (14,941 trades, bar p<0.05/8 and same sign in both windows):
relative strength +0.033R, market breadth +0.055, BTC-aligned -0.120, big average trade size +0.055,
clean trend -0.026, high volatility -0.009, flow absorption -0.034, stretched-from-800-EMA +0.040.
None passed. BTC alignment looked backwards (against BTC better, seen after the run), so it got one
holdout test (2024-06 to 2026-12): it reversed (against -0.022R vs with +0.091R, p=0.95). Rejected.
**Lesson:** an effect found after looking needs the holdout; this one flipped. Don't re-add these.

## §107 · 4R target: not adopted; real drawdown of the 3R rules (2026-12-25)

`scripts/target_4r_study.py`. Deciding sample: ten coins never tested before (LTC BCH TRX ETC XLM ATOM
UNI NEAR FIL AAVE), rules fixed first. 4R vs 3R: net +0.050 vs +0.042R/trade, total diff +122R
(95% -88 to +343, p=0.13), 2024-26 slightly worse (+0.030 vs +0.032). FAIL: 3R stays.
**Risk fact:** taking every signal on the ten live coins (2019-2026, ~3,200 trades/yr) the 3R rules hit a
max drawdown of 214R, a 46-loss run, 36% losing months, worst month -106R. Unseen coins: +0.042R only.
Never suggest 0.5-1% risk per trade on the whole book; at 1% that drawdown is ruinous.

## §108 · Agent entry point and clearer Telegram logs (2026-12-26)

`AGENTS.md` is the one start page for any agent. The agent brief now carries the strategy text and each
trade's factor votes. Run logs name each answered command (never its arguments) and say whether
"Trade detail" was delivered. Add new data sources to `AGENTS.md`.

## §109 · Fill assumption and indicator research (2026-12-26)

`reports/Crypto indicators worth testing next.md`. Evidence does not support adding more price
indicators. `scripts/fill_through_study.py`: net R/trade is +0.085 on a bare touch, +0.071 if price
must pass the limit by 3bp, +0.062 by 5bp, +0.033 by 10bp (2024 on: +0.065/+0.045/+0.034/+0.001).
Quote a range, not +0.085. Binance futures positioning history (open interest, long/short ratios) is
reachable via `s3-ap-northeast-1.amazonaws.com/data.binance.vision`; untested so far.

## §110 · Binance futures positioning: none adopted (2026-12-26)

`scripts/positioning_study.py`, ten live coins, rules fixed first. Discovery 2022-24 (9,815 trades,
bar p<0.01 and both halves): top-vs-all ratio gap +0.091R (p=0.049, 71% coverage), top-trader 24h
trend -0.069, **crowd leaning against the trade +0.096R (p=0.014, halves +0.074/+0.119: near miss)**,
crowd heavily with the trade -0.246R (p=0.002), open interest rising +0.045 (p=0.09). Only
crowd-extreme passed; on the 2025-26 holdout it reversed to +0.011 (p=0.54). Rejected.
The holdout has NOT been looked at for crowd_against: keep it that way until a new pre-registered
test on later data. Files are published daily, so new data needs no live code.

## §111 · Limit on same-direction trades: not adopted (2026-12-26)

`scripts/trade_cap_study.py`, replay across coins, measure = total R / max drawdown (unchanged by
trading smaller). Cap 2 was best on 2019-2024 live coins and beat no cap there and on ten unseen
coins (4.82 vs 4.52), but lost on the 2024-06+ holdout (3.17 vs 3.87). FAIL. Caps do cut drawdown
(holdout 142R to 70R at cap 2) but also cut return (+549R to +223R), so trading smaller does as well
or better. Cap 3 lost on the unseen coins (2.98 vs 4.52).

## §112 · Website track record replaces Live Signals (2026-12-26)

The Fly API behind `/api/*` was not answering (HTTP 530), so Live Signals showed "offline".
`live-signals.html` is now a track record built from `assets/data/track-record.json`, which
`agent_brief.write` rebuilds each scan. Bot commits carry `[skip ci]`, so a deploy never picks the
file up: `functions/track-record.js` reads it from `main` at request time. It holds no entry, stop,
target or id (same reason `/data/*` is blocked at the edge). Trade Flow and parts of the Lab still
need the API. Home hero: `.scene--hero` had zeroed the top padding, hiding the pill under the nav.
The journal has no trades closed 2026-08-23 to 09-12 or 09-29 to 11-03; the page says so.
Site data audit (2026-12-26): Lab data rebuilt with the live trend filter and 0.09% fee
(`scripts/generate_lab_data.py`; needs Yahoo for stocks). Lab charts are static, so rerun the script
to refresh them. Trade Flow falls back to the walkthrough while the API is down. June reports are
labelled as old snapshots. Product claims (no-code builder, live signals) are worded as planned since PR #152.

## §113 · Website: blocked forms and an invisible section (2026-12-27)
Two faults that no test or page load showed. (1) The security policy allowed connections only to the
site itself, so the browser blocked every waitlist and contact submission to Formspree. The policy is
set in three places: `_headers`, `netlify.toml` and the page's own meta tag; all must allow the host.
(2) The home page's Confluence Engine never appeared: its script added `is-visible`, but the fade-in
needs `in`. `tests/test_site.py` guards both, plus dead local links and menus out of step.
Menus and footers come from `scripts/sync_site_chrome.py`: edit there, not in the pages.
**Lesson:** submit the form and look at the section; a page that loads is not a page that works.
(3) On the owner's iPhone the home hero ran past the right edge. Its grid had no width limit (`auto`/`1fr`), so
the ticker and chart stretched it. Use `minmax(0, 1fr)` where a grid holds wide content. The page hides
overflow, so `scrollWidth` reads fine while text is cut off: compare each element's right edge instead.

## §114 · "No zone ahead" paper book (2026-12-27)
Owner asked for the zone-ahead tag to be implemented. It did not confirm in §102 (2024-06+: skipping
those trades cut total return, +214R vs +549R), so core is unchanged. Instead a third book, setup suffix `_zc`
(`paper-scan --zone-clear`), trades core rules but skips a signal with a zone ahead, or one whose zone is
unknown. Like `_run` it is a test book: own risk count, out of all headline totals, one line in Telegram.
All test tags live in `TEST_TAGS`. Judge it on 100+ closed trades against core over the same dates.

## §115 · Agent desk: AI reviews new trades (2026-12-27)
`trade_agents.py`: Liquidity, Vector, Structure and Risk specialists, then a Reviewer (TAKE/SKIP). They see
only candles closed at signal time. Opinions are saved to `data/agent_reviews.json` before the result is known and
sent to Telegram; they never change a trade. Off until the `DEEPSEEK_API_KEY` secret exists. $2/month cap
(`AGENTS_MONTHLY_USD` variable). Runs on DeepSeek's Flash model with the owner's key
(owner's call: don't overspend). Spending is counted at DeepSeek's peak price. `cli agent-review --score` compares take and skip; needs 100 closed.
Do not let it block trades unless that comparison passes a significance test and the owner agrees.
Not yet on the website: only closed trades may be shown there.

## §116 · Close everything when the whole book is up: not adopted (2026-12-27)
`scripts/basket_exit_study.py` (rule fixed first) and `basket_exit_stress.py`. Lock = close all open trades when
their summed profit reaches X R at an hourly close. The chosen 8R lock passed the pre-set bar (total R / max drawdown
better in both 2019-24 windows, the 2024-06+ holdout and ten unseen coins). It then failed the stress run: closing one hour
later made it worse than no lock in two of three live-coin windows (0.30 vs 0.48, 3.79 vs 3.85); total R on
live coins did not differ (-40, +11, +71R, none significant); 9R and 10R lost on the holdout. Only the unseen
coins liked it (+356R, p=0.012). Not adopted, no paper book.
**Lesson:** return/drawdown rests on one worst stretch, so also test nearby settings and a late exit.
**Useful fact:** 756 past moments with 5+ trades, all one side, all winning, up 5R+: average +7.1R open, ended
+7.7R; 20% ended negative. Banking early gives nothing up or down on average.
Live since July: 377 of 408 trend trades overlapped a core trade on the same coin and side, so the two books
are nearly one bet. Live Read now says when every filled trade is on one side, and on how many coins.

## §117 · Half as many Telegram messages (2026-12-27)
Owner asked to cut notifications in half. The scan stays hourly. Live Read and Trade detail now go out every two hours
(`notify-summary --every-minutes 110`, timed from `sent_at` in `data/notify_state.json`, so backup runs no
longer repeat them). Trade changes (filled, near stop, recovered) arrive with that read, as one message. The
status ping is manual only, and the heartbeat speaks only if no scan ran for 12+ hours. Trade opened/closed
alerts are still sent straight away.

## §118 · Unfilled orders shown as profit, and fills the journal misses (2026-12-28)
Found from a Live Read that said "14 open, all in profit, +23.48R".
(1) **Display bug, fixed.** `compute_excursion` measured an unfilled limit order from its creation time, so waiting orders
showed profit. Of those 14 trades the journal had only 5 as filled (+7.56R); the other +15.9R came from 9 waiting orders.
Unfilled and cancelled orders now have no R. Closed results never used this number.
(2) **Missed fills, measured, NOT changed.** Orders are placed a few minutes after the hour, but `_evaluate` only looks for
a fill from the next hourly candle. A fill in the rest of the first hour is missed. `scripts/first_hour_fill_study.py`
replays that hour on one-minute candles for 1,339 finished core/trend orders since 2026-07-02 (26 had no minute data): 770
reached their limit in it. 37 of those were recorded as cancelled and would have made +61.2R. Book total -50.3R as recorded,
+4.4R with those fills; difference +54.7R, 95% range +9.1 to +102.3. Core still negative (-30.8R), trend +35.2R.
The misses are mostly winners, because an order that fills and runs at once never comes back to its limit.
Changing how fills are recorded changes the track record, so it is the owner's call (CROSSROADS X10).
**Lesson:** a mark needs a position; check `filled_at` before quoting any R.

## §119 · Market entry against waiting for the pullback, with equal fees (2026-12-28)
Owner asked why paper trades wait for a fill instead of taking the market price. §42 tested it with cheaper fees for limit
orders, so `scripts/market_entry_study.py` reran it under current rules with the same 0.09% for both. Rule fixed first.
Market entry lost in every window, and every total-R range excluded zero: live coins 2019-22 +886R vs +1325R, 2022-24 -143R vs
+108R, 2024-06+ +135R vs +549R (average +0.015R vs +0.065R a trade); unseen coins -304R vs +975R. Keep the 0.25 ATR pullback.

## §120 · First-hour fills now count, for new orders (2026-12-28)
Owner approved option (a) of CROSSROADS X10. Orders from the hourly scan carry `first_hour_fill=True`; the journal replays the
rest of their first hour on one-minute candles (`_first_hour`), records the fill minute, and settles a stop or target inside that
hour. A stop inside the fill minute counts as a loss. No minute data: retry every scan, then hourly bars once the fill window ends.
Orders saved before this keep the old rule, so **results before and after 2026-12-28 are not measured the same way**: compare
across that date only through `scripts/first_hour_fill_study.py` (§118).
**Second bug found by the tests, fixed:** loading the journal turned every filled limit trade back to "pending", so Trade detail
and /trades called live trades "waiting", and the per-trade status job never sent anything. That job would now
send one message per open trade twice an hour, so its schedule is off (manual only), in line with §117.
**Universe reminder:** the scan is a fixed list of ten coins (`TOP_10_CRYPTO`), not the top coins by volume. Volume-ranked
scans were tried and dropped (§48, §60). Picking coins by the hour's volume has not been tested.

## §121 · Two more journal errors: stops in the fill candle, and late time exits (2026-12-28)
Found by the audit of PR #157, where a separate replay matched the new first-hour code on 334 of 336 orders (the other two are
time exits measured to a different candle) but the old rule on only 292.
(1) **A stop hit in the same hourly candle as the fill was ignored.** 126 of 1,183 closed core/trend trades. Most hit the stop
again later, but 9 are recorded as wins (+25.1R). Counting all as losses costs 34.1R.
(2) **The 24-hour exit used the candle of whichever scan ran next**, so a late scan gave a different result. 120 trades closed
over an hour late, one after 849 hours. In total this cost about 5R; single trades moved by up to 2R either way.
New orders carry `strict_exits=True`, which fixes both. Older orders keep their recorded result.
`scripts/corrected_record_study.py` replays 1,340 finished orders through the real journal under each rule, after fees:
both books -51.4R recorded, +8.7R with first-hour fills only, **-5.4R with everything**. Core -49.2R to -36.7R (still losing),
trend -2.2R to +31.3R. Difference +46.0R, 95% -2.3 to +96.9, so not a proven improvement in the record.
**Correction to §118:** its "+4.4R with those fills" counted only the errors that hid winners. Quote -5.4R instead.
**Lesson:** when fixing a measurement error that helps, look for the ones that hurt before quoting a new total.

> §122 is superseded by §124: its backtest used hindsight fills and a fill-based deadline.

## §122 · Picking coins by the hour's volume: rejected (2026-12-28)
Owner asked for it. `scripts/adaptive_universe_study.py`, pass rule written before the first run. Same live rules for every group; coins
chosen at each hourly close from closed candles only; 564 USDT coins, delisted ones included, stablecoins, currencies, metals,
leveraged and stock tokens left out. Average net R per trade, 0.09% a round trip:

| Group | 2022-09 to 2024-05 | 2024-06 to 2026-12 |
|---|---|---|
| Fixed ten (live) | +0.022 (+128R) | +0.063 (+532R) |
| Top 10 by the hour's volume | -0.062 (-835R) | -0.026 (-419R) |
| Top 20 | -0.059 (-1432R) | -0.028 (-870R) |
| Top 40 | -0.035 (-1465R) | -0.018 (-1007R) |
| Most volume against own history | -0.034 (-410R) | -0.020 (-346R) |
| Most volatile | -0.043 (-308R) | -0.056 (-563R) |
| Fixed ten plus top 10 | -0.051 (-774R) | -0.011 (-209R) |

All six fail. In 2024-06+ every group is worse than the fixed ten with a 95% range below zero, and wider spreads make it worse.
Inside "top 10", trades on our ten coins still made money (+0.057 later period) and the newcomers lost (-0.071).
**Hindsight check, added after the first run, so not a tested candidate:** our ten were chosen knowing they survived. Ten coins picked daily by
90-day volume, which could have been done at the time, made +0.006 and +0.079; not different from the fixed ten in either period.
So the ten are not just lucky picks, and the useful trait looks like steady volume, not a busy hour.
Limits: totals add every trade at equal risk with no cap on open trades, so they rank groups and do not forecast an
account. Real spreads are not in the data; 0.20% a round trip stands in for them.
**Likely reason, not tested:** a volume spike picks out coins already mid-move, where a pullback entry does worst.

## §123 · Scan health: four states, honest failures (2026-12-28)

A scan step that failed still left a green, "healthy" run, because the steps never fail the job. Now
`notifications/scan_health.py` judges each run from per-step notes: healthy, degraded (something missing),
failed (core scan broke, or the journal lost an order), stale (no good scan for 3h, was 12h; scans are hourly now).
Recorded per step: coins requested / read / failed / old data / already in a trade / paused, seconds, new orders,
journal readability; `scripts/verify_saved.py` checks after the push that every order is on GitHub.
A failed run is not stamped, so the backup run retries. Telegram hears after 2 failed or 3 degraded runs, once a
day while it lasts, at once for a lost order, and once on recovery. The stale alarm used to repeat every 30
minutes; it now speaks once per outage per day. One dead coin no longer stops a book's scan.
New orders also get `strict_fill`: the 12h window no longer depends on the second the scan ran.

## §124 · Backtests did not trade the way the bot does. Under the live rules the ten lose since 2022-09 (2026-12-28)

**Read this before quoting any earlier backtest figure.** `backtest/live_rules.py` is one engine with the journal's
rules; `tests/test_live_rules.py` holds it to the real `TradeJournal`. Differences from how studies ran:
1. **Hindsight (the big one):** an order that never filled was skipped as if never placed, so the next signal got
   in. Live, it rests 12h and blocks the coin, and nobody knows it will expire.
2. 24h ran from the fill, not from the order. 3. 6h fill window, not 12h. 4. No Friday/Monday pauses.

Fixed ten, 1h, net R per trade (`docs/research/execution_rules_2026-12-28.md`):
| window | as studied | live rules | 95% (live rules) |
|---|---|---|---|
| 2019-01→2022-05 | +0.152 | +0.090 | +0.027 to +0.151 |
| 2022-09→2024-06 | +0.019 | -0.050 | -0.113 to +0.015 |
| 2024-06→2026-12 | +0.063 | -0.010 | -0.082 to +0.063 |

**No demonstrated edge since late 2022.** The 2019-2022 edge is real under the live rules and has not held.
"A newer signal replaces the resting order" (causal, tried after seeing this) does not recover it
(+0.099 / -0.041 / -0.001), so no change is proposed. No strategy setting was changed.

Volume-universe rerun under these rules: every volume group still fails the pre-set rule; fixed ten -0.048 /
-0.011 (first run said +0.022 / +0.063). `adaptive_universe_v2_2026-12-28.md`; v1 kept.
Still on the old assumptions, do not quote without rerunning: §99-§122 studies, `fresh_window_test.py`, the
factor-vote and zone studies (their A/B differences may hold; their levels are too high).

**Independent check of #157/#158:** a minute-by-minute replay written from the rules alone matches the journal
on 1,365/1,365 finished orders. The hourly engine matches 97.4%; the gap is orders placed late in the hour
(scans used to run late): 2 of 466 differ for orders placed in minutes 0-5, 32 of 667 after minute 15.
The real record since July under today's rules: 1,220 trades, -3.4R (about zero).
Live view check: signals from the live 600-candle window match full history on 222 of 228 (120 random hours per coin).

## §125 · Phase 1C: future data and missed stops removed (2026-12-28)

`tests/test_causality.py`: no column may change when later bars arrive; a stop in the fill candle is a loss in every
backtester; an unfilled order blocks its window.
- `ny_open`, `brinks_high/low` were shown on bars before their session. `prior_ny_high/low` and `prev_day_color`
  were wrong in the **live** view (empty before the NY open; yesterday's colour read two days back for half of
  every day). AWR/AMR counted a part first week or month.
- `bracket_backtest`, `bracket_excursions`, `money`, `execution_modes`, `ml/labels` and five `research/`
  enumerators: fill-candle stop, unfilled-order blocking; excursions no longer credit the stop candle.
- **Live votes changed on 0 of 224,890 bars**, so no trade can differ. Backtest of the live signals 2024-06→2026-12:
  +0.0744R → +0.0012R a trade; fvg_fill +0.002 → -0.039.
- **Not changed (owner decision, CROSSROADS X12):** the live `v_fvg` vote keeps gaps price has already traded
  through; 59% of its non-zero votes come from such a gap. Docstring corrected.

## §126 · Vector Recovery Lab, Round 1: no advantage over ordinary candles (2026-12-28)

Owner directive; plan and preregistration in `docs/VECTOR_RECOVERY_RESEARCH_PLAN.md`, results in
`docs/research/vector_recovery_round1.md`, shared code `signals/vector_recovery.py`. Ten coins, 1h/4h/1d, 2019-2026.
- P(75% | reached 50%) 95.9% on 1h against 96.6% for matched ordinary bodies; P(100% | 75%) 96.1% vs 96.6%.
  High, but not special. On 1h/4h vector bodies are recovered slightly less often.
- Trading the rejection at 25/50/75/100% (1 ATR stop and target) loses after fees and matches controls.
- Only lead: 1d 25%→50%, +2.2 points (n=584, thin cells), not tradable as tested. Nothing wired live.

### §123 follow-up (2026-12-28, independent review, before #159 merged)
- A failed heartbeat write was swallowed, leaving the last healthy result readable. `record_run` now writes
  atomically and raises; the run alerts, exits 1, leaves a marker so same-run readers see "failed", and the job
  fails **after** the journal is committed. A write that fails cannot correct the copy already on GitHub; the job
  failure and its alert cover that.
- Both `journal-check` calls shared one name, so one could be missing unseen. Each now has its own `--step`.
- A one-line `run:` containing ": " broke the workflow YAML in this fix; `test_workflows_are_valid_yaml` guards it.

## §127 · Public reports audited after #159 (2026-12-28)
- Lab charts rebuilt with all 10 coins and 6 stocks; `generate_lab_data.py` now stops if any symbol fails (an
  earlier attempt silently had 3 of 6 stocks). Previous data: `docs/research/lab_data_2026-12-26_superseded.js`.
  All 1,476 trades +0.038R (was +0.100R); the latest-300 tile reads +0.22R, a short stretch. Stocks are negative
  at 0.09%. The charts still omit the live pauses and the from-order deadline (lab.html says so).
- `leverage-report.html` (June brief): correction notice. Recorded before #157/#158; its "maker fills measured"
  claim is the paper journal's touch assumption. Not rerun.

## §128 · Vector Recovery Lab, Round 2: nothing qualifies (2026-12-28)
124 preregistered tests (V06-V17, 5m to 1d, ten coins, matched placebo zones): 0 candidates, 92 rejected, 30
inconclusive, 2 informative. Vector bodies progress 50%→75% less often than ordinary ones; no setup pays after fees
on 5m-1h. Fresh FVG first touch beats a used-gap return by ~+0.02-0.03R (gross) on 5m/15m, both still losing: the
live `v_fvg` vote (CROSSROADS X12) deserves its own test. Report `docs/research/vector_recovery_round2.md`,
page `vector-lab.html`, code `signals/vector_events.py` (research only; a test stops trading code importing it).
- Site CSP blocks inline scripts: page scripts go in `assets/js/`.

## §129 · Lab report corrections; the live scan is not the full-history backtest (2026-12-28)
- Compounded sizing: the END balance is the same in any trade order (product of the same factors). Order changes only
  drawdown and whether the $10 stop (10% of the START, not of the high) is hit. §127's "luck of the order" was wrong.
- **The live scan computes indicators on 600 candles**, so its "800-EMA" trend filter sits on the other side of price
  in ~7.7% of hours versus full history (ten coins, 2019-2026). `live_rules` studies used full history. Any study of
  "the current strategy" must window indicators the way `paper_scan` does. Fixing the live window would change the
  strategy: owner decision, not made.
- Lab vs paper differences are listed on `lab.html#differences`; `tests/test_lab_reports.py` pins them.
- First scan after #159 (10:03 UTC): healthy, all six steps, journal intact, no new order yet.

## §130 · Component audit A01-A15 (2026-12-28, `docs/research/component_audit.md`)
- Unchanged strategy, live rules and the live 599-candle indicator window, ten coins 2019-2026: **+0.011R** per trade
  (-0.027 to +0.047); negative since 2023. Only **v_vwap** passed KEEP; v_pd and the Monday pause are REDUNDANT; no
  REMOVE CANDIDATE; FVG, vector and trend filter INCONCLUSIVE. ~4.1 independent votes; 68% of orders open into 3+ same
  direction positions. Longs/shorts, regime, volatility, session: no distinguishable difference.
- **Delay cost is mostly the booking rule** (CROSSROADS X13): filling passed orders at market removes nearly all of it
  up to 30 minutes. Found only after the preregistered result, so labelled as added later.
- Prospective window from 2026-12-29 00:00 UTC, evaluated once, not before 2027-06-29. No strategy change before that,
  and only with owner sign-off.

## §131 · Telegram "cancelled" alerts explain themselves (2026-12-28)
- A cancelled trade is a limit the price never reached inside its fill window (12 h core, 6 h in the lab). No position opened; 0R, not a loss. The batched alert now says so on the line and in a footnote, after the owner could not tell why it read "cancelled" with +0.00R.
- Test: `tests/test_agent_brief.py::test_cancelled_trades_say_why_they_are_not_losses`.

## §132 · Entry rule replay: a correction to the cancelled-order answer (2026-12-28)
- Replay over full history (`scripts/entry_rule_replay.py`, `docs/research/entry_rule_replay.csv`): 157,296 signals, 91.4% fill at the limit. Per signal with unfilled = no trade: limit +0.0067R, market at next open +0.0125R. Per taken trade the limit beats market by +0.16R on the same signals. Net effect small, not a clear win for either.
- The earlier answer that cancelled orders "would not have made money" was WRONG. I had tested only whether they filled at the limit. Entered at market, all 28 cancelled orders since 1 Dec would have been positive (mean +2.1R, `scripts/cancelled_orders_market_check.py`).
- But the 28 were selected because price moved away from the limit within the window, which is known only afterwards. This is hindsight, not an edge the bot can take. Do not change the entry rule on it. Any change needs a preregistered test and owner sign-off.

## §133 · Let-run trades: no placeholder target anywhere; why the book reads −1.08R (2026-12-28)
- **Display fix (PR #164, merged `ae72eb9`).** The let-run book (`_run`, found by `RUNNER_TAG`, never by target price) stores a 99R placeholder target that could be negative or on the wrong side of entry. Every message now says "No fixed profit target." and "Time exit after 72 bars unless stopped.", and shows no placeholder price or reward: trade detail, hourly detail, opened alerts, batched openings, signal cards, trade updates and the agent brief. Helper: `kudbee_quant/notifications/runner_display.py`; tests `tests/test_runner_display.py`. Message text only.
- **Why −1.08R per trade (evidence, no strategy change).** From `origin/main` `data/journal.json`, 10 closed let-run trades: gross −10.00R (all 10 stop-outs at −1.0R, 0 wins, 0 time exits), fees −0.81R (−0.081R per trade, 0.07 to 0.12R each), net −10.81R = −1.081R per trade. All 10 resolved 2 to 24 hours after fill, none on the fill candle.
- **Six let-run trades are still open** (deadlines 12-28 15:02 to 12-31 11:03, all in the future), so no time exit has happened yet. Closed trades are the early stops; the survivors are still running. The early mean is biased toward stops and will move as the time exits resolve.
- **Context.** §99 records a 22% win rate for this book in the backtest. Ten losses in a row is then about a 8% chance (0.78^10) under that assumption: unlucky, not yet a verdict. Do not change the let-run book, its stop or its exit on this sample. Re-check when the six open trades and at least 30 closed trades exist.
- **Fee note.** Round-trip fee is about 0.08R per trade here because the stop is about 1.1% of price. It is a fixed cost of this stop size, not a bug.

## §134 · Recap totals exclude the test books; indicator-combination search found nothing (2026-12-28)
- **Recap bug.** The daily and weekly recaps counted the `_run` and `_zc` test books, against §100. The 12-27 recap read −15.07R on 26 trades; the main book was −4.18R on 16. `notifications/recap.py` now goes through `main_book()`.
- **Loss-confluence search (owner asked; research only, no change).** 22,793 filled trades of the current rules on ten coins (hourly replay, net of 0.09% fee); 1,705 single and paired conditions (the ten votes, BTC agreement, trend distance, momentum, RSI, volume, stop size, regime, hour, weekday, side). Rules picked before 2024, checked on 2024-2026: none had t>2 in both periods; the 50 best went from +0.156R to −0.063R (all trades −0.031R); rule means correlated −0.08 between periods. A gradient-boosted model's top 10% made +0.46 to +0.57R in training and −0.07 to −0.02R after.
- **Limits.** 2024-2026 has been looked at by earlier studies, so it is not an untouched holdout. The search script was a scratch file and is not in the repo.
- **Correction (2026-12-29).** This entry first called buy/sell flow, funding and open interest untested. They are not: see §106 (flow absorption, trade size) and §110 (open interest, long/short ratios), none adopted. Managing an OPEN trade when a new vector candle prints has not been found in the notes; check them again before testing it.

## §135 · Time exits were announced as targets and stops (2026-12-29)
The journal stores only `hit`/`miss` (the sign of R), and the close alerts printed those as TARGET/STOPPED. A core trade closed by its 24h deadline at −0.75R read "STOPPED" (stop never touched), at +0.84R read "TARGET" (target never reached), and the single alert showed the target price as its exit. `notifications/exit_kind.py` now names TIME EXIT and prices it from R. Message only; scoring and journal unchanged.

## §136 · Getting out on an opposing vector candle: not adopted (2026-12-29)
Owner asked (watch the trade after entry, leave when a vector comes in against it). `scripts/vector_exit_study.py`, ten live coins, 22,791 filled trades, 5m path, nine rules fixed before the run (exit / exit only at the 24h extreme / tighten to -0.5R, on 5m, 15m, 1h climax vectors). Current rules +0.046R net/trade (2019-2023) and -0.030R (2024-2026). **All nine fail**; none gained in 2019-2023. The 5m exit was worst (-0.080 and -0.042R/trade, p=0.0001): it raised the win rate 35% -> 41% and lost money, because it cut winners. Exits only at the extreme: -0.000 to -0.017R, no evidence of help. 2024-2026 has been looked at before, so it is not an untouched holdout. Not tested: discretionary zone/level reading around the vector.
