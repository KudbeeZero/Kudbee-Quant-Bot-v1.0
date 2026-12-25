# Tino / Traders Reality — the method as rules a programmer can code (sourced)

Research date: 2026-12-25. Access notes:
- This session could reach **GitHub only** (plus web-search snippets). tradersreality.com, tradingview.com, youtube.com, scribd.com, luxalgo.com, nexusfi.com and web.archive.org were all **blocked by the session's network allowlist**.
- So the official Pine code was read from **two independent GitHub mirrors** of the TradingView open-source scripts. Both mirrors give byte-identical Lib v2 code. Tino's spoken rules come from a **third-party digest of six of his YouTube transcripts**, which lists the video IDs and dates. Each rule is tagged **[CODE]** (official indicator source), **[TINO-digest]** (his videos as a third party summarised them) or **[3rd-party]** (BTMM/MMM notes or course resellers).

Mirrors used (the TradingView originals are given in brackets):
- TR Lib v2: [mirror A](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine), [mirror B, labelled v2](https://raw.githubusercontent.com/theonetrade/pynecore-strategies/HEAD/assets/lib/TradersReality/Traders_Reality_Lib/v2.pine) ([TV original](https://www.tradingview.com/script/8zgJTM9u-Traders-Reality-Lib/))
- TR Main: [mirror](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine) ([TV original](https://www.tradingview.com/script/Etj1ixAs-Traders-Reality-Main/))
- TR Vector Candle Zones: [mirror](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/I604sNNd_Traders%20Reality%20Vector%20Candle%20Zones.pine) ([TV original](https://www.tradingview.com/script/I604sNNd-Traders-Reality-Vector-Candle-Zones/))
- TR PVSRA Volume Suite: [mirror](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/UcbR9FIH_Traders%20Reality%20PVSRA%20Volume%20Suite.pine)
- Transcript digest (author l3lackcurtains): [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md), [RULES.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/RULES.md), [SOURCES.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/SOURCES.md), [video index json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json). The videos it digests are: Kwhnj80Qvn8 "What Are Bitcoin VECTOR CANDLES? (Lesson 1)" 2022-08-02; HyPWOFQ9DVQ "What MAKES A VECTOR CANDLE?" 2022-10-03; kmYOQwspZpU "How to find liquidity pools" 2021-07-04; 60hW_Io7_xM "How to trade the 5 and 13 EMA in crypto" 2021-08-14; QAneNH_-c4Q "How to read crypto market sessions" 2021-10-01; kDeudD8EgEw "Bitcoin trading set ups I look for" 2022-02-23.

---

## 1. PVSRA / vector candles: exact definitions and how Tino uses them

### Takeaway
The official TR library gives exact rules. A bar is a **climax vector** (green/red) if its volume is at least 2× the mean volume of the **previous 10 bars, not counting the current bar**, OR if volume×(high−low) is at least the highest volume×spread of those previous 10 bars. A bar is a **rising vector** (blue/violet) if volume is at least 1.5× that mean. Bull or bear depends only on close > open. Tino reads vectors as the market maker's footprint that price will come back to ("recover"). A vector is **not** a signal to enter in its own direction.

### Cited Findings
**Classification (all [CODE], from `calcPvsra()` in TR Lib v2, identical in both mirrors: [A](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine), [B](https://raw.githubusercontent.com/theonetrade/pynecore-strategies/HEAD/assets/lib/TradersReality/Traders_Reality_Lib/v2.pine)):**
```
averageVolume       = sum(volume[1..10]) / 10          # previous 10 bars, current EXCLUDED
volumeSpread        = volume * (high - low)            # current bar
highestVolumeSpread = highest(volumeSpread[1..10])     # previous 10 bars, current EXCLUDED
if volume >= 2*averageVolume OR volumeSpread >= highestVolumeSpread:
    colour = green if close > open else red            # "climax", flag = +3 / -3
elif volume >= 1.5*averageVolume:
    colour = blue  if close > open else violet         # "volume rising above average", flag = +2 / -2
else:
    colour = light grey (#999999) if close > open else dark grey (#4d4d4d)   # flag +1 / -1
```
- A doji (close == open) counts as **bear** (red/violet/dark grey), because the test is a strict `close > open`. — [Lib v2](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine)
- Default colours: red = `color.red`, green = `color.lime`, violet = `color.fuchsia`, blue = `color.blue`. — [Main inputs](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- The code's comment text says "200% of the average volume of the 10 previous chart TFs, **or** bars where the product of candle spread x candle volume is >= the highest for the 10 previous chart time TFs". The prose and the code agree on **OR**. — [Lib v2](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine)
- The vector alerts fire **in real time before the candle closes** unless the user picks "once per bar close". The alert text in Main says so. A bot should classify on closed bars only. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- Main has alert conditions for two-bar colour sequences: red→green, green→red, red→blue, blue→red, green→violet, violet→green, blue→violet, violet→blue. In each, the current bar has the second colour and the previous bar the first. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- **PVSRA Override:** the PVSRA volume/OHLC can come from another symbol. The default is `INDEX:BTCUSD`, or feeds can be summed, e.g. `BINANCE:BTCUSDT+COINBASE:BTCUSD`. This lets crypto vectors use aggregated volume instead of one venue's. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine), [Vector Candle Zones](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/I604sNNd_Traders%20Reality%20Vector%20Candle%20Zones.pine)
- Lineage: the 200% / 150% / 10-previous-bars "Climax" and "rising" tiers, and the green/red and blue/blue-violet colours, go back to a 2015 MT4 header credited to "traderathome and qFish", which credits BetterVolume.mq4 for the climax code. The search snippet did not clearly show whether the original had the spread×volume clause. — [NexusFI thread (search snippet only; host blocked)](https://nexusfi.com/showthread.php?p=708332)

**Vector Candle Zones ("unrecovered vectors"): exact mechanics [CODE] (`updateZones()` in [Lib v2](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine), called from [VCZ](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/I604sNNd_Traders%20Reality%20Vector%20Candle%20Zones.pine) and [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)):**
- **All four vector types (±2 and ±3) create zones.** Blue and violet count as well as green and red. A zone is created on the bar **after** the vector closes, from the vector bar's values (`[1]`).
- Zone extent default = **"Body only"**: top = max(open, close), bottom = min(open, close). The option "Body with wicks" uses high/low instead.
- Each vector puts a box into **two** arrays: one "above" and one "below".
  - The "above" copy is deleted when a later bar's `close >= top` or `high >= top`.
  - The "below" copy is deleted when a later bar's `close <= bottom` or `low <= bottom`.
  - Net effect: a zone stays visible until price has traded through **both** its top and its bottom after it formed.
- Partial fill uses the default clearing mode "Body with wicks":
  - A wick into the "above" copy moves its bottom up to that bar's high.
  - A wick into the "below" copy moves its top down to that bar's low.
  - So the drawn box is always the part of the zone not yet recovered.
- Up to 500 zones are kept (`zonesMax` default). The oldest is dropped beyond that.

**How Tino says to use them [TINO-digest]:**
- "When you see a green vector candle appearing at the highs, understand that it's the market maker running retail shorts — price is coming back down. The vector candle is not your signal to buy." (Lesson 1, Kwhnj80Qvn8, 2022-08-02) — [digest json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json)
- "Every vector candle zone must be recovered." The digest also defines **stopping volume**: a small body with very high volume, where the MM taps a level, rejects it, and price comes back. (HyPWOFQ9DVQ, 2022-10-03) — [digest json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json), [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md). A Traders Reality forum thread titled "Stopping Volume Candles" exists — [tradersreality.com forum (blocked; title seen in search)](https://tradersreality.com/forums/topic/stopping-volume-candles/).
- Liquidity pools are earlier vector candle zones that the MM returns to: "look left, see the vector candle zone, look right, see where price will return." (kmYOQwspZpU, 2021-07-04) — [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md)
- Named setups (kDeudD8EgEw, 2022-02-23 and others) — [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md):
  - Vector reversal: green vector at supply or red vector at demand, then trade the reversal back through the zone.
  - **50% probe:** "If price breaks 50% of a vector candle zone, add to the position."
  - Green/red formation: a green vector followed by a red candle that does not hold means longs are trapped, so expect a reversal down.
  - Stopping-volume rejection at a key level.
- A third-party course listing describes the Hybrid trigger as vector candles filtered by fanned EMAs. A community guide describes an entry: a green vector pushes through the EMA cloud, then the retrace holds the cloud. — [genitrader listing](https://genitrader.com/product/scalp-trading-hybrid-system-traders-reality/), [cryptorum guide](https://cryptorum.com/t/trading-guide-using-the-hybrid-system-from-traders-reality.666249/) (search snippets only; [3rd-party])

**Where the project's notes disagree with the primary code:**
- `docs/research/tino_traders_reality.md` §2 says "Lookbacks **include the current bar** in the canonical code." **The official Lib v2 code says otherwise**: it uses `pvsraVolume[1]` and `volumeSpread[1]`, so the current bar is excluded. The "include" version comes from community ports (`tr-full.pine`; the third-party "Main + Signalpanel" [mirror](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/VSpH1WI2_Traders%20Reality%20Main%20+%20Signalpanel.pine) also uses `ta.sma(volume,10)` and drops the spread clause).
- Because of this, `kudbee_quant/signals/pvsra.py` uses `rolling(10, min_periods=1)` with no `shift(1)`, which differs from the official code in two ways:
  - (a) The current bar's volume inflates its own average, so fewer 2× and 1.5× bars qualify than in TR.
  - (b) The spread test becomes "highest of a 10-bar window that includes this bar", which equals "≥ highest of the previous **9**". That is looser than TR's previous 10.
- `min_periods=1` also marks early bars as vectors when TR would not.
- `research/traders_reality_research_vol2.md` (line ~464) says a climax is "Volume ≥200% avg **AND** highest spread×vol". The code uses **OR**.
- `research/traders_reality_research_vol10.md` (lines ~1566–1616) has a "PVSRA absorption: climax vol + spread <50% of average spread" rule. **No such rule exists in any TR code.** It is a VSA-style addition.
- `research/traders_reality_research_vol4.md` (line ~1100) has "SC = Green Climax Vector … despite red candle". In TR code, green **requires** close > open, so a red-bodied candle can never be green.
- `kudbee_quant/intelligence/vector_tracker.py` differs from TR's zone rule on three points:
  - It tracks **climax only**. TR zones include blue and violet.
  - It measures recovery at the candle's **wick** low/high with 0.3% tolerance. TR uses the **body** box.
  - It recovers on a one-sided touch. TR needs both sides traded through, plus partial-fill shrinking.

### Inferences
- A code-faithful port should be: `av = vol.shift(1).rolling(10).mean()`; `hv = (vol*(h-l)).shift(1).rolling(10).max()`; `climax = (vol >= 2*av) | (vol*(h-l) >= hv)`; `rising = ~climax & (vol >= 1.5*av)`; `bull = close > open`. It should give NaN, not a classification, for the first 10 bars.
- The spread×volume branch alone can colour a below-average-volume bar green or red, if it is the widest high-effort bar of the last 10. A bot that wants "high volume only" should log which branch fired.
- "Recovered" has two definitions in TR's own world:
  - **Code**: both edges of the body have been traded through.
  - **Tino's speech**: price "comes back" to the zone. 50% penetration is enough to add.
  - A backtest should report both (touch, 50%, full).

### Gaps
- I could not read Tino's videos directly (YouTube blocked). The transcript wording above is a third party's paraphrase plus one direct quote. No numeric definition of "stopping volume" (body size, volume threshold) was found anywhere. It appears to be discretionary.
- Lib **v1** (imported by the VCZ and Volume Suite scripts) was not obtained. It may differ from v2 on current-bar inclusion.
- I found no rule for which timeframe's vectors matter most, and no expiry or decay for unrecovered zones. The repo's earlier note "no set rule for when" stands.

---

## 2. The market-maker framework: weekly cycle, Asian range, sessions, Brinks, stop hunts, PFH/PFL, M/W

### Takeaway
The only exact, code-level parts are the **session clocks**, including the **EU Brinks (08:00–09:00 London local)** and **US Brinks (09:00–10:00 New York local)** boxes, and the opening-range box. These are DST-aware. The three-day cycle, Level 1/2/3, PFH/PFL, M/W and stop-hunt material comes from Steve Mauro's BTMM/MMM via third-party notes. I found no primary Tino source that gives numeric rules for it. Tino's own session rule is qualitative: Asia sets the intent, London follows through or reverses, New York finishes the move, and the width of the Asia range indicates how likely follow-through is.

### Cited Findings
**Session table [CODE]** (header table and session strings in [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine); every session is "DST aware"):

| Session | Local time | UTC, DST off | UTC, DST on | Shown by default |
|---|---|---|---|---|
| London | 08:00–16:30 | 08:00–16:30 | 07:00–15:30 | yes |
| New York | 09:30–16:00 | 14:30–21:00 | 13:30–20:00 | yes |
| Tokyo | 09:00–15:00 | 00:00–06:00 | (no DST) | yes |
| Hong Kong | 09:30–16:00 | 01:30–08:00 | (no DST) | yes |
| Sydney (NZX open 10:00 → ASX close 16:00) | — | 22:00–06:00 | 21:00–05:00 | yes |
| **EU Brinks** | **08:00–09:00** London | 08:00–09:00 | 07:00–08:00 | yes |
| **US Brinks** | **09:00–10:00** New York | 14:00–15:00 | 13:00–14:00 | yes |
| Frankfurt | 08:00–17:30 | 07:00–16:30 | 06:00–15:30 | no |

- The **opening-range box** for each session is the **high/low of the first chart-timeframe candle of the session**, extended to the session end. Separate session high/low lines update live during the session. Sessions draw only on intraday charts. Weekend sessions are off by default ("do not turn this on for exchanges that don't have weekend data"). — [Lib v2 `drawOpenRange`/`drawSessionHiLo`](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine), [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)

**Tino's session reading [TINO-digest]** (QAneNH_-c4Q, 2021-10-01) — [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md), [RULES.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/RULES.md):
- Asia (10pm–7am GMT) "sets intention — marks price up or down, builds positions. Width of Asia range indicates strength of intent."
- London (7am–3pm GMT) "follows through Asia's intent, or reverses it; often initiates the stop-hunt rise before the real move."
- New York (1pm–9pm GMT) "adds final momentum or completes the reversal."
- "The thickness of the Asia session range tells you the probability of UK/NY following through."
- Best time to trade: the UK+NY overlap, 1pm–3pm London.
- Setup: "London open initiates a stop-hunt rise of Asia session → US session sells the liquidity gap."
- His live streams are at 2pm UK (8am NY pre-market) and 10pm UK (Asia open). — [digest json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json)

**BTMM/MMM framework that the Hybrid System draws on [3rd-party; not Tino's own wording]:**
- Hybrid = PVSRA + Steve Mauro's Market Maker Method, built on "timing, repeatable patterns, and notable volume candlesticks", with W and M formations among the repeatable patterns. — [Scribd "Understanding the Hybrid Trading System" (search snippet; host blocked)](https://www.scribd.com/document/689235344/TR-pdf-1), [tradersreality.com course page (blocked; title/snippet)](https://tradersreality.com/courses/breaking-down-the-hybrid-system/)
- MMM notes ("Private Study Notes from Seminar of Steve Mauro") — [MMM_Knowledge_Base.md](https://raw.githubusercontent.com/Bandd-Analytics/core-helix/HEAD/resource_pack/MMM/docs/MMM_Knowledge_Base.md):
  - M formation at HOD and W at LOD "used to trap traders and validate retail orders".
  - Stop hunt: "price sweeps obvious stops beyond a level then reverses", with an "extended stop hunt (beyond 25–50 pip range)".
  - I-HOD/I-LOD are the initial high/low of day, set in the Asian session.
  - Peak Formation High/Low is the highest/lowest point intraday or intraweek.
  - 3-day cycle: Day 1 setup, Day 2 move, Day 3 distribution/reversal.
  - Level I/II/III counting.
  - BTMM session clocks: Asia 00:30–07:00, Europe 07:30–13:00, US 13:30–20:30 GMT, with gap times between sessions.
- A BTMM weekly-cycle implementation describes the levels as "MM shows direction once / again to convince / full commitment". It describes a reset after 3 levels ("Market Makers book profit after 3 days/levels") with a new Peak Formation anchor, and puts the midweek reversal around Tuesday/Wednesday. — [jcortes254 mm-weekly-cycle-implementation.md](https://raw.githubusercontent.com/jcortes254/btmm-pine-script-system/HEAD/docs/mm-weekly-cycle-implementation.md)
- That same file's "Level n target = Daily Open ± n×ADR" rule is its own implementation choice. I found it in no other source. Treat it as unverified.

**Where the project's notes disagree with the primary code:**
- `research/traders_reality_confluence_research.md` puts "EU/London BRINKS BOX (0800–0900 UTC)" at 4:00 AM EST. In TR code, EU Brinks is 08:00–09:00 **London local**, which is 03:00–04:00 EST in winter (London and NY DST change dates differ). The same note puts the "NY BRINKS ZONE" at 8:30 / 9:45 AM. The code's US Brinks is **09:00–10:00 NY local**.
- `research/traders_reality_research_vol10.md` §2.2 sessions (Asia 00:30–07:00 GMT, London 07:30–13:00, NY 13:30–20:30) are **BTMM** clocks. TR's indicator uses exchange hours (London 08:00–16:30 local, NY 09:30–16:00 local, Sydney/Tokyo/HK as in the table). A bot should not mix the two without saying which one it uses.

### Inferences
- What can be coded faithfully to TR:
  - DST-aware session windows using IANA time zones (Europe/London, America/New_York, Australia/Sydney).
  - Brinks hours.
  - First-candle opening-range boxes.
  - Session high/low.
  - Asia range width.
- The "Asia width predicts follow-through" claim is testable: regress London/NY range extension on the Asia range ÷ ADR.
- The three-day cycle, Level counting and PFH/PFL are discretionary in every source found. Any code version is our own operationalisation and must be labelled as such.

### Gaps
- I found no primary Tino source that defines "Sunday/Monday stopping volume" or a weekly "mid-week reversal" rule with numbers. Searches for these returned nothing Tino-specific.
- I found no TR definition of how big a stop hunt must be in crypto, or of the M/W geometry (tolerance between peaks, needed vector on the second peak).
- The Scribd TR PDFs (settings guide 727272438, guidebook 727272440, "Tactical Analysis" 556251608) were found by search but could not be fetched.

---

## 3. Levels: EMAs and cloud, ADR/AWR/AMR, RD/RW, previous highs/lows, opens, pivots/M-levels, psy levels

### Takeaway
All of these are exact in the Main script. The EMAs are 5/13/50/200/800 on close. The cloud is EMA50 ± stdev(close, 100)/4. ADR is the 14-day SMA of true range on completed days; AWR uses 4 weeks and AMR 6 months. RD/RW are the same function over 15 days and 13 weeks ("Trader At Home PVSRA documentation"). The script also draws yesterday's and last week's high/low, the daily open, classic floor pivots with M0–M5 midpoints, and weekly psy high/low. Tino's spoken rules for the EMAs: only longs above the 5, 13 and 50; only shorts below them; exit on the 5/13 cross one timeframe down; the 50 is the mean-reversion magnet.

### Cited Findings
**[CODE] — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine), [Lib v2](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine):**
- EMAs on close, with lengths hard-coded (not inputs):
  - 5: yellow rgb(254,234,74)
  - 13: red rgb(253,84,87)
  - 50: cyan rgb(31,188,211)
  - 200: white
  - 800: dark blue rgb(50,34,144), drawn thicker
- **EMA cloud**: `cloudSize = stdev(close, 50*2)/4`; band = EMA50 ± cloudSize; purple fill.
- **ADR**:
  - `adr = SMA(trueRange, length)` with barsBack = 1, so only completed days count. The code comment says SMA was "switched … from RMA because somehow it matches MT4 better".
  - Defaults: ADR 14 days, AWR 4 weeks, AMR 6 months. The tooltips say "Defaults taken from mt4".
- **ADR high/low placement**:
  - Default mode: if today's range < ADR, then ADR-high = low + ADR and ADR-low = high − ADR.
  - If today's range ≥ ADR:
    - bullish day (close ≥ open): ADR-high = low + ADR, ADR-low = low.
    - bearish day: ADR-high = high, ADR-low = high − ADR.
  - "From DO/WO/MO" mode: open ± ADR, which stays fixed all day.
  - An optional 50% line is drawn at ADR-high − ADR/2 and ADR-low + ADR/2.
- **RD / RW**: the same `adrHiLo` function with 15 days and 13 weeks. Tooltip: "Defaults taken from Trader At Home PVSRA documentation". Red/blue solid lines, off by default.
- An ADR table (on by default) shows ADR, **ADRx3**, AWR, AMR in pips. RDx3 is optional.
- **Previous-period levels**:
  - "YDay Hi/Lo" (previous completed daily bar) and "LWeek Hi/Lo" (previous completed weekly bar). These go through a non-repainting `f_security` that takes `[1]` on historical bars.
  - Daily-open line on by default. A historical daily-open option exists.
  - **No monthly open or previous-month high/low** is drawn in Main.
- **Pivots** (from the previous day's H, L, C):
  - PP = (H+L+C)/3
  - R1 = 2PP−L, S1 = 2PP−H
  - R2 = PP−S1+R1, S2 = PP−R1+S1
  - R3 = 2PP+H−2L, S3 = 2PP−(2H−L)
  - **M levels** (on by default, while R/S levels are off by default): M0=(S2+S3)/2, M1=(S1+S2)/2, M2=(PP+S1)/2, M3=(PP+R1)/2, M4=(R1+R2)/2, M5=(R2+R3)/2.
- **Weekly psy levels** (`calcPsyLevels`):
  - High/low of the 2 four-hour bars in an 8-hour window.
  - **Crypto**: Saturday 22:00–Sunday 06:00 GMT, which is the Sydney open. When Sydney DST is on, the window is shifted by 1 hour (21:00–05:00 UTC).
  - **Forex**: Monday 00:00–08:00 GMT.
  - The levels are frozen once the window closes and hold for the week. They only show on 1h/30m/15m/5m/3m/1m charts.
  - Type selection: 'forex' if the symbol type is forex, otherwise 'crypto'. **So indices and stocks default to the crypto rule** unless overridden.

**[TINO-digest] EMA and level use** (60hW_Io7_xM, 2021-08-14) — [RULES.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/RULES.md), [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md):
- "Price above 5, 13 and 50 EMA: only consider longs. Price below 5, 13 and 50 EMA: only consider shorts."
- "5/13 EMA crossover on 15m = exit signal from a 1h trade."
- "50 EMA: Main mean-reversion target. Price deviates away → will come back."
- "200, 800 EMA: Higher-timeframe confluence zones."
- The daily open: "Asia builds around it, London/NY will come back to it."
- Check whether price is above or below the daily open before entry.

**[3rd-party]:**
- "The Hybrid normally looks at the M Levels instead of the regular support and resistance levels." — [Scribd TR Indicator Settings Guide (search snippet; blocked)](https://www.scribd.com/document/727272438/TradersReality-Indicator-Settings-Guide)
- Psy levels are support/resistance. A break above the psy high reads as a desire for higher prices, and below the low the reverse. — [Scribd "Tactical Analysis" (search snippet)](https://www.scribd.com/presentation/556251608/Tactical-Analysis-Strategy-and-Setup)
- Psy levels only work on venues with 24×7 weekend data. — [TV "Traders Reality Psy Levels/Daily Open GMT Aware" by Peshocore (search snippet)](https://www.tradingview.com/script/ZCqmZOUy-Traders-Reality-Psy-Levels-Daily-Open-GMT-Aware/)

**Where the project's notes disagree with the primary code:**
- `research/traders_reality_research_vol10.md` §2.1 calls EMA 13 "Primary trend signal" and says "Price above EMA 50 = long bias only". This is close to Tino's rule, but **Tino's stated filter is price vs. all of 5, 13 and 50**, not the 50 alone. The colour nicknames (mustard, ketchup and so on) are BTMM, not TR. TR's 50 is cyan/teal and its 800 is dark blue, which matches.
- TR Main defines **no** "previous month high/low" and **no** "monthly open". If the project uses them, they are our additions, and they are fine as long as they are labelled as such.

### Inferences
- **Backtest hazard:** Main fetches ADR/AWR/AMR/RD/RW with `request.security(..., lookahead=barmerge.lookahead_on)`. The ADR length is safe (barsBack = 1). But the ADR-high/low **placement** uses the current day's `high`, `low`, `close`, `open`. On historical bars with lookahead on, those are the **final** day values, so the historical ADR lines in TradingView leak the future (they repaint). A bot must rebuild ADR-high/low bar by bar from the running intraday high/low.
- ADRx3 is shown but no rule using it was found. It probably matches BTMM's idea that the third day/level stretches out, but no source confirms that.

### Gaps
- I found no exact Tino rule for **how** to trade an ADR touch (for example, fade at 100% ADR), M levels, or pivots. The settings guide only says the Hybrid prefers M levels.
- I did not find psychological round-number levels (00/50) in TR code. TR's "psy levels" are the weekly session high/low described above, not round numbers.

---

## 4. Entry, stop, target, trade management, sizing, and no-trade conditions

### Takeaway
Tino's spoken rules, as digested from transcripts:
- Never enter in the direction of a fresh vector. Wait until the zone starts to recover.
- Be on the right side of the 5/13/50 EMAs and the daily open.
- Put the stop beyond the vector zone or invalidation and **never move it**.
- Take profit at the next liquidity pool (unrecovered vector zone), on a 5/13 cross one timeframe down, or on stopping volume against you. Be "fast in fast out" and take partials.

I found no numeric position-sizing rule, R:R minimum or news blackout from a primary Tino source.

### Cited Findings
**[TINO-digest]** — [RULES.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/RULES.md), [digest json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json):
- Entry:
  - "Never buy a green vector candle and never short a red vector candle as confirmation to enter."
  - "Wait for the vector candle zone to begin recovering before entry."
  - "If price breaks above 50% of the vector zone body, add to the position."
  - "Price must be on the right side of the 5, 13, and 50 EMA."
  - "Confirm with the daily open."
  - "Use the USDT dominance chart … for crypto; use the DXY for forex."
- Exit:
  - Exit on the 5/13 cross on the lower timeframe.
  - Exit "at the nearest liquidity pool (previous vector candle zone)".
  - Exit on "a stopping volume candle against your trade at a key level".
  - "FAST IN FAST OUT."
- Stop:
  - "Place stop beyond the vector candle zone / invalidation level."
  - "Never move a stop loss once set."
- He takes partial profits rather than holding for the maximum (psychology digest, from his 2018 blog post "The Battle To Close A Losing Trade"). — [PSYCHOLOGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/PSYCHOLOGY.md)

**[3rd-party transcript snippet]:**
- A take-profit is placed where price comes into resistance and "recovers the previous red candle". The same level is then used to move the stop into profit.
- Note: this **contradicts** "never move a stop" unless it means trailing only after profit is locked. — [Scribd "Tactical Analysis" (search snippet)](https://www.scribd.com/presentation/556251608/Tactical-Analysis-Strategy-and-Setup)

**[3rd-party BTMM, not Tino]:** The project notes (vol10 §2.5–2.7) contain these. Treat them as Mauro/BTMM, not TR. I could not verify them against a primary source this session:
- 5:4:3:2:1 scale-out
- 2-hour scratch rule
- 1–5% risk
- 50-pip daily target

### Inferences
- A codeable "Tino core" long, built only from the rules above:
  1. A red vector (±3, or ±2 for the weaker version) prints at or near demand: a daily open, psy low, M level or prior unrecovered zone.
  2. A later bar starts recovering the zone. Use ≥50% body penetration as the confirm/add trigger.
  3. Close > EMA5, EMA13 and EMA50.
  4. Stop beyond the vector bar's extreme.
  5. Target = the nearest unrecovered opposite-side zone. Alternative exit = EMA5/13 cross on the next-lower timeframe.
  - The short is the mirror image.
  - Every threshold not named above is our choice and must be marked as such.
- The two stop-management claims (never move vs. move to profit at a recovered candle) should be tested as separate variants.

### Gaps
- Not found in any primary source:
  - Tino's risk per trade (%)
  - minimum R:R
  - maximum trades per day
  - news blackout
  - Friday-close / Monday-open rules
  - binary-event (FOMC/CPI) rules
- The repo's existing "what not to trade" lists come from BTMM/third-party material and remain **unverified as Tino's**.

---

## 5. Crypto vs forex/indices adaptation

### Takeaway
In code, three things change for crypto:
- psy levels anchor to the **Saturday 22:00 GMT Sydney open** instead of Monday 00:00 GMT;
- vectors can use **aggregated exchange volume** through the PVSRA Override;
- weekend sessions can be turned on.

In his teaching, Tino uses USDT dominance as the crypto sentiment chart in place of the DXY. He has streamed crypto since January 2021 after about 12 years in forex.

### Cited Findings
- Crypto psy window: Sat 22:00 → Sun 06:00 GMT (21:00–05:00 UTC when Sydney DST is on). Forex: Mon 00:00–08:00 GMT. — [Lib v2 `calcPsyLevels`](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine)
- Default psy type = 'forex' only when `syminfo.type == 'forex'`, otherwise 'crypto'. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- PVSRA Override defaults to `INDEX:BTCUSD` and accepts summed feeds. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- `showMarketsWeekends` defaults to false. — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine)
- "Use the USDT dominance chart to gauge crypto market sentiment; use the DXY for forex." — [RULES.md (TINO-digest)](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/RULES.md)
- "12 years in forex, started crypto streaming Jan 2021." Instruments: BTC/crypto, forex, NASDAQ, gold, oil. — [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md), [digest json](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/amala/src/data/traders/tradersreality.json)
- In forex the "volume" behind PVSRA is tick volume: "Colored by PVSRA tick volume (frequency of price change per bar)". — [STRATEGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/STRATEGY.md)

### Inferences
- For a single-venue crypto bot, vector flags will differ from Tino's chart if he uses the aggregated `INDEX:BTCUSD` override. Matching him needs multi-venue summed volume. The project already has `volume_universe_backtest.md` on this theme.
- Daily levels on crypto use the exchange's daily bar boundary (usually 00:00 UTC on Binance). This is not the NY-midnight "daily open" that the ICT-flavoured project notes use. TR's daily open = the exchange's D-bar open.

### Gaps
- I found no rule that changes thresholds such as the 2×/1.5× multipliers or lookbacks for crypto. The code uses one rule set for every asset.

---

## 6. New or changed in 2024–2026

### Takeaway
I could not confirm any change to the method or indicators in 2024–2026. The core scripts (Main, Lib v2, Vector Candle Zones, PVSRA Volume Suite) are long-established. The newest primary items I could date are the Main script's DST table, which lists 2022–2024 dates, and the 2021–2022 videos above.

### Cited Findings
- The Main script's header DST table covers 2022, 2023 and 2024, which suggests its last substantive edit was around 2024. The script computes DST automatically (`calcDst`). — [Main](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/Etj1ixAs_Traders%20Reality%20Main.pine), [Lib v2](https://raw.githubusercontent.com/yildizmurat/PinescriptDownloader/HEAD/downloaded/tradingview/8zgJTM9u_Traders_Reality_Lib.pine)
- A TradingView listing showed Vector Candle Zones as about 1,515 days old, which predates 2025. I found no official 2025/2026 changelog. — [TV Vector Candle Zones (search snippet)](https://www.tradingview.com/script/I604sNNd-Traders-Reality-Vector-Candle-Zones/)
- The Platinum membership reportedly has 31 masterclass sessions and a PDF "The Ultimate Trading Psychology Guide". This could not be verified. — [PSYCHOLOGY.md](https://raw.githubusercontent.com/l3lackcurtains/amala/HEAD/research/traders/tradersreality/PSYCHOLOGY.md)

### Inferences
- Treat the code above as the current canonical definition. Re-check the live TradingView pages (version history) and recent YouTube uploads once those hosts are allowed.

### Gaps
- tradersreality.com, YouTube and TradingView were unreachable from this session, so no 2024–2026 video, stream or changelog content was reviewed. To close this gap, those hosts must be allowed in the session's network settings.
