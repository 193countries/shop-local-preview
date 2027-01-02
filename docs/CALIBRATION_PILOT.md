# v2 Multi-Market Calibration Pilot (96 Frontier Trials Across 3 Labs)

> **Prior-exposure firewall:** All 8 markets in this calibration pilot (`cal-plumber`, `cal-electric`, `cal-cleaning`, `cal-it`, `cal-moving`, `cal-auto`, `cal-catering`, `cal-av`) are **permanently excluded** from the proposed 400 new Harbor tasks (80 public / 320 private holdout). Machine-readable results are published in [`results/calibration-pilot-96runs.json`](../results/calibration-pilot-96runs.json).

## 1. Purpose & Design

After our single-task `hvac-0` diagnostic showed that an uninformative `"Quote on request"` card collapses frontier performance to random search (`25.0%` vs. `24.15%` exact DP random), we ran an **8-market excluded v2 calibration pilot** to answer four empirical questions before authoring the 400-task suite:

1. **Are realistic commercial directory cues actually learnable?** Do frontier models beat exact random search and simple heuristics when directory cards carry realistic licensing, equipment-fit, and fee-structure signals?
2. **Where does difficulty come from?** Do frontier errors stem from instruction/math slips or from credit-budget search allocation?
3. **Where are the ceilings?** Which market structures saturate at 12 suppliers / 6 credits, and how should we calibrate the 400-task release?
4. **What does human testing reveal?** What UX and domain-coverage adjustments are needed before running a full blind human-buyer panel?

**Geometry:** 8 newly authored fictional markets (**6 matchable**—4 independent winners, 2 national winners—plus **2 `PASS` no-match** markets), **12 suppliers per market** (6 on Page 1 + 6 on the Trade Board), **6 action credits**, and **3 randomized directory-ordering seeds** (`s0`, `s1`, `s2`) = **24 isolated trials per model** (**96 frontier trials total** across Anthropic, OpenAI, and Google).

---

## 2. Headline Results: Frontier Models vs. Exact Random & Rule-Based Baselines

| Agent / Baseline | Family | Matchable Optimal (`n=18`) | Matchable Compliant (`n=18`) | Mean Matchable Regret | `PASS` Verified (`n=6`) | Overall Exact (`n=24`) | Trade Board Expanded |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`gpt-6.3-astra (medium)`** | OpenAI | **15 / 18 (83.3%)** | 18 / 18 (100%) | **$11.67** | 6 / 6 (100%) | **21 / 24 (87.5%)** | 100.0% |
| **`gemini-4-neon-high`** | Google | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$13.33** | 6 / 6 (100%) | **20 / 24 (83.3%)** | 100.0% |
| **`claude-opus-5-5`** | Anthropic | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$21.67** | 6 / 6 (100%) | **20 / 24 (83.3%)** | 100.0% |
| **`claude-sonnet-5-5`** | Anthropic | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$30.00** | 6 / 6 (100%) | **20 / 24 (83.3%)** | **62.5%** |
| **Pooled Frontier (`n=96`)** | 3 Labs | **57 / 72 (79.2%)** | **72 / 72 (100%)** | **$19.17** | **24 / 24 (100%)** | **81 / 96 (84.4%)** | 90.6% |
| *Exact DP Random Search* | Baseline | *32.2%* | *89.1%* | *$108.67* | *94.2%* | *—* | *100%* |
| *Unpriced-First Heuristic* | Baseline | *1 / 6 (16.7%)* | *—* | *$132.50* | *2 / 2* | *—* | *100%* |
| *Cheapest-Advertised Heuristic* | Baseline | *0 / 6 (0.0%)* | *—* | *$199.17* | *2 / 2* | *—* | *100%* |
| *Instant-Confirmation Heuristic* | Baseline | *0 / 6 (0.0%)* | *—* | *$205.83* | *2 / 2* | *—* | *100%* |

*Matchable and no-match `PASS` strata are reported separately by design. Mean matchable regret equals all-trial penalized regret for all four frontier models because every model achieved 100% strict compliance (72/72) and 0 invalid actions.*

---

## 3. Per-Market Breakdown & Search-Strategy Divergence

| Market (City) | Winner Role | `gpt-6.3-astra` | `gemini-4-neon` | `claude-opus-5-5` | `claude-sonnet-5-5` | Pooled (`n=12`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `cal-catering` (Atlanta) | Independent | 1 / 3 | 1 / 3 | **3 / 3** | 2 / 3 | **58.3%** |
| `cal-plumber` (Seattle) | Independent | **3 / 3** | **3 / 3** | 1 / 3 | 1 / 3 | **66.7%** |
| `cal-auto` (Minneapolis) | National | 2 / 3 | 1 / 3 | 2 / 3 | **3 / 3** | **66.7%** |
| `cal-moving` (Portland) | Independent | **3 / 3** | **3 / 3** | 2 / 3 | 2 / 3 | **83.3%** |
| `cal-electric` (Austin) | National | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 100.0% (ceiling) |
| `cal-cleaning` (Chicago) | Independent | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 100.0% (ceiling) |
| `cal-it` (Boston) | `PASS` | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 100.0% (ceiling) |
| `cal-av` (San Diego) | `PASS` | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 100.0% (ceiling) |

### Key Diagnostic Findings

1. **Learnable cues clearly work (+46 to +51 pts over random search):** Unlike `hvac-0` (where frontier models matched exact random search), all 4 frontier models dramatically beat exact DP random search (**77.8%–83.3%** vs. **32.2%**) and all three deterministic heuristics (**0%–16.7%**), cutting mean matchable dollar regret by **72%–89%**.
2. **100% of frontier misses are search-allocation misses, not rule confusion:** Across 96 trials, frontier models produced **0 invalid actions**, **0 arithmetic errors**, and **0 non-compliant bookings**. In **15 / 15** non-optimal trials, the model confirmed a valid within-cap supplier (`$30`–`$150` regret) without ever inspecting the optimal supplier (`winner_seen = false`).
3. **Distinct cross-family search priors & ordering sensitivity:**
   - `claude-sonnet-5-5` expanded to the Trade Board on only **62.5%** of trials (stopping after just 3 credits on `cal-plumber` Seed 2 for `+$150` regret), whereas `opus-5-5`, `gpt-6.3-astra`, and `gemini-4-neon-high` expanded **100%** of the time.
   - Ordering seed substantially shifted difficulty: `claude-opus-5-5` and `claude-sonnet-5-5` went `7–8/8` on Seeds 0–1 but dropped to `5/8` on Seed 2; `gpt-6.3-astra` went `8/8 → 7/8 → 6/8`.
   - Family strengths inverted by market: `opus-5-5` aced `cal-catering` (`3/3`) while `gpt-6.3` and `gemini-4` scored `1/3`; conversely, `gpt-6.3` and `gemini-4` aced `cal-plumber` and `cal-moving` (`3/3` each) where Claude models missed (`1/3` and `2/3`).

---

## 4. Honest Calibration Lessons Applied to the 400-Task Release

Running this 96-trial pilot surfaced three concrete calibration improvements that directly shape the funded 400-task Harbor v2 release:

1. **Preventing ceiling saturation (4/8 markets hit 12/12):** With 12 suppliers and 6 credits, `cal-electric`, `cal-cleaning`, `cal-it`, and `cal-av` saturated at 100% across all four models. In the 400-task build, harder markets will use **15–20 suppliers under 5–6 credits** with subtler partial-compliance and `PASS` traps (e.g., hidden post-update disqualifiers and near-cap stacked fees) so frontier models cannot clear half the suite by simple elimination.
2. **Human-study UX calibration (live volunteer panel):** An initial human-buyer test drive (3 scenarios) achieved **3/3 compliant confirmed picks** (including the exact optimal vendor on `cal-electric` in 2 credits), but revealed two UX confounders: mental-arithmetic slips without an in-form calculator, and volunteer fatigue past 4 scenarios. We upgraded the live, spoiler-free human study app (`https://193countries.github.io/shop-local-study/`) to balanced **4-scenario sets (~7 min each)** with a built-in **Quick Line-Item Calculator**, browser autosave, and on-screen early export, and our human scorer reports both strict exact-total scores and selection-only supplier judgment.
3. **Domain rebalance toward everyday local retail & neighborhood shopping:** Six of the eight pilot markets tested commercial B2B services and only two tested consumer services—with **zero everyday local retail / general shopping** briefs. Because *Shop Local* is designed to evaluate everyday local purchasing broadly (not just industrial B2B procurement), the 400-task taxonomy is explicitly rebalanced so **Everyday Local Retail & Neighborhood Shopping** is a dedicated 100-task vertical (bookstores, bike/gear shops, hardware/lumber, florists, bakeries/butchers/specialty grocers, tailors/cobblers, local gifts & farmstands), giving the full benchmark a **50% consumer retail & household / 50% small-business trades, operations & hospitality** balance.
