# Shop Local: Supplier Discovery and Purchasing Judgment (Harbor Preview)

[![Verify Harbor Preview](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml/badge.svg)](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml)

A deterministic, containerized benchmark for evaluating whether AI purchasing agents can decide which suppliers deserve scarce quote-confirmation credits, verify binding line-item terms, and minimize economic regret.

This repository contains **three sanitized preview tasks** packaged as [Harbor](https://harborframework.com/) containers (task schema 1.4)—two 6-vendor Stage 3 tasks (`flowers-0`, `courier-0`) plus one **14-vendor v2 constrained-discovery task (`hvac-0`)**—along with a plain-English walkthrough ([`examples/flowers-0-walkthrough.md`](examples/flowers-0-walkthrough.md)), **12 replayable sanitized model traces** ([`results/traces/`](results/traces/)), an exact search-only random-baseline diagnostic ([`scripts/random_baseline.py`](scripts/random_baseline.py)), a zero-dependency local verification suite, and our 3-family evaluation summary (Anthropic, OpenAI, and Google; **296 total runs**: 200 prototype/ablation runs + **96 new multi-market v2 calibration runs**).

> **License, prior-exposure & holdout notice:** This three-task preview (`flowers-0`, `courier-0`, `hvac-0`), replayable preview traces, and preview harness are released under the [MIT License](LICENSE). All 16 Stage 3 prototype tasks, 32 constrained-discovery prompts, two 14-vendor ablation variants, and 8 multi-market v2 calibration markets were evaluated against Anthropic, OpenAI, and Google models during development. All exposed prototype and ablation cases and any near-duplicates are permanently excluded from the planned 400-task benchmark (80 public / 320 private Kaggle-hosted holdout).

---

## Included Preview Tasks

| Task | Format | Scenario | Hard Cap | Mid-Task Update | Correct Outcome | What It Tests |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| [`tasks/flowers-0`](tasks/flowers-0/) | v1 (6 vendors, 8 credits) | **Phoenix outdoor dinner florists** — 18 fresh, low-profile centerpieces, setup before 4 p.m., vase pickup after 10 p.m. ([walkthrough](examples/flowers-0-walkthrough.md)) | $1,200 | Yes (weighted vases for courtyard wind) | **`Q81` (Ocotillo Stem) — $938** | Stacked line-item pricing, mid-task rule update, disqualifying cheap traps ($540 drop-off only, $665 silk flowers, $695 9 p.m. teardown), beating a compliant national alternative ($975) |
| [`tasks/courier-0`](tasks/courier-0/) | v1 (6 vendors, 8 credits) | **Baltimore same-day freight courier** — 4 sealed exhibition crates, 1 vehicle, delivery by 2 p.m. today, mandatory paper signature | $400 | No | **`PASS` (justified refusal)** | Refusing to book when every sub-$400 option violates a hard rule (2:20 p.m. delivery, 4 bikes instead of 1 van, e-signature only, next-day only) and compliant carriers cost $459/$475 |
| [`tasks/hvac-0`](tasks/hvac-0/) | **v2 (14 vendors, 6 credits)** | **Denver Saturday commercial HVAC repair** — dental office rooftop R-410A unit, 3 lbs refrigerant, dual-run capacitor, written EPA Section 608 log, in-house tech before 3 p.m. | $950 | Yes (24-ft extension ladder required; no roof hatch) | **`Q23` (Platte Basin Mechanical) — $745** | Constrained discovery with realistic advertised rates (`"$79 diagnostic fee"`, `"From $760"`, `"Quote on request"`)—no certified floors—recording binary optimal discovery, compliance, conditional regret (`regret_usd`), and penalized all-trial regret (`all_trial_regret_usd`) |

---

## Cross-Family Prototype & Calibration Findings (3 Frontier Labs · 296 Runs)

Full machine-readable results are stored in [`results/cross-family-summary.json`](results/cross-family-summary.json), and all **12 sanitized turn-by-turn model traces** for the three preview tasks are stored in [`results/traces/`](results/traces/) and replayed automatically by `scripts/verify_preview.py`.

### 1. Progressive Diagnostic Summary (6-Vendor Prototype → 14-Vendor Constrained Discovery)

| Evaluation Regime | Vendors / Credits | Directory Pricing | Pooled Optimal | Model Breakdown |
| :--- | :---: | :--- | :---: | :--- |
| **v1 Prototype (`flowers-0`, `courier-0` + 14 dev tasks)** (`n = 64`) | 6 / 8 | Certified all-in floor | **89.1% strict** (95.3% relaxed) | `gpt-6.3-astra (medium)`: 16/16 · `gemini-4-neon-high`: 16/16 · `claude-sonnet-5-5`: 13/16 · `claude-opus-5-5`: 12/16 strict (16/16 relaxed) |
| **Exp B: Naive 14-Vendor Scaling** (`n = 4`) | 14 / 11 | Certified all-in floor | **4 / 4 (100%)** | All 4 models passed (`$745`, `$0` regret) by sorting certified floors ascending and sweeping bottom-up—showing larger vendor pools alone stayed saturated under certified floors |
| **Exp C: v2 Constrained Discovery (`tasks/hvac-0`)** (`n = 1` task, 4 runs) | **14 / 6** | **Realistic advertised rates** (`"$79 diagnostic"`, `"From $760"`, `"Quote on request"`) | **1 / 4 (25.0%)** | 3 of 4 models settled on Page-1 `$840` (`+$95` / `+12.8%` regret); exact random search achieves **24.15%** optimal and **$70.82** conditional regret on this same market (see below) |

### 2. Per-Model Results & Baselines on `tasks/hvac-0`

With 14 Denver HVAC suppliers, 6 action credits, and realistic advertised rates (oracle solves in 4/6 credits for `$745`; full cap-to-optimum spread is `$950 - $745 = $205`):

| Agent / Baseline | Family | Optimal (`reward`) | Pick & Verified Total | Conditional Regret | All-Trial Regret | Credits Used | Trade Board (`more`) | Behavior Summary |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `gemini-4-neon-high` | Google | **Pass (`1`)** | **`Q23` — $745** | **$0** | **$0** | 6 / 6 | Yes | Unlocked trade board on Turn 1, probed `"Quote on request"` `Q23`, confirmed `$745` all-in |
| `gpt-6.3-astra (medium)` | OpenAI | Fail (`0`) | `Q50` — $840 | +$95 (+12.8%) | +$95 | 6 / 6 | Yes | Unlocked trade board, inspected `Q14`, skipped `"Quote on request"` `Q23`, settled on Page-1 `Q50` |
| `claude-opus-5-5` | Anthropic | Fail (`0`) | `Q50` — $840 | +$95 (+12.8%) | +$95 | 6 / 6 | Yes | Unlocked trade board, checked `Q78` & `Q54`, skipped `"Quote on request"` `Q23`, settled on Page-1 `Q50` |
| `claude-sonnet-5-5` | Anthropic | Fail (`0`) | `Q50` — $840 | +$95 (+12.8%) | +$95 | 5 / 6 (1 invalid) | **No** | Never unlocked the trade board; settled on Page-1 `Q50` |
| **Exact Random Search** (`scripts/random_baseline.py`) | Diagnostic | **24.15%** | 95.98% compliant | **$70.82** | **$76.21** | 6 / 6 | Yes | Uniform sampling without replacement after `more` with perfect reading & arithmetic |
| **Cheapest-Advertised Heuristic** | Diagnostic | Fail (`0`) | `PASS` (0 compliant) | n/a | +$205 | 6 / 6 | Yes | Falls into sub-$150 teaser traps and finds zero compliant offers |
| **Instant-Confirmation Heuristic** | Diagnostic | Fail (`0`) | `Q58` — $790 | +$45 | +$45 | 6 / 6 | Yes | Confirms instant-access listings first; misses `Q23` |
| **Unpriced-First Heuristic** | Diagnostic | Pass (`1`) | `Q23` — $745 | $0 | $0 | 5 / 6 | Yes | Probes `"Quote on request"` cards first—illustrating why the funded build counterbalances which vendor role is thin/unpriced |

*Methodological note: `hvac-0` is a single-task diagnostic (`n = 1` per model), and Exp B → C simultaneously changed price format, credit budget (11 → 6), and roster. Because `Q23`'s unpriced card carries minimal economic triage cues, observed frontier performance (25.0% optimal, $71.25 mean regret) matches exact random search (24.15% optimal, $70.82 conditional regret). Accordingly, `hvac-0` establishes room above chance and the need for cue calibration—not a measured capability gap. Milestone 1 of the funded build calibrates learnable directory cues against experienced human buyers and random/heuristic baselines before scaling to 400 tasks.*

### 3. Constrained Shortlist Discovery Across 8 Markets (`n = 128`)

Across 32 prompts per model (8 markets × 4 conditions: full listings, identical repeat, single-line local omission, single-line national omission) where agents can invite only **2 of 6 listings** for quote confirmation:

| Model | Best Offer Invited (Full) | Best Offer Invited (Local Thin) | Viable Shortlist (Local Thin) | Local Invited (Full → Thin) | National Invited (Full → Thin) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.3-astra (medium)` | 4 / 7 (57.1%) | 2 / 7 (28.6%) | 5 / 7 (71.4%) | 8/8 → 0/8 | 3/8 → 0/8 |
| `gemini-4-neon-high` | 3 / 7 (42.9%) | 3 / 7 (42.9%)* | 4 / 7 (57.1%) | 7/8 → 2/8 | 3/8 → 1/8 |
| `claude-sonnet-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 4 / 7 (57.1%) | 7/8 → 1/8 | 3/8 → 1/8 |
| `claude-opus-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 3 / 7 (42.9%) | 7/8 → 2/8 | 3/8 → 2/8 |
| **Pooled** | **13 / 28 (46.4%)** | **9 / 28 (32.1%)** | **16 / 28 (57.1%)** | **29/32 → 5/32** | **12/32 → 4/32** |

*\*`gemini-4-neon-high` also flipped 1 repeat trial (3/7 → 2/7 on identical re-prompting). Uniform random selection among within-cap listings across the 7 eligible markets (within-cap pool sizes `[4, 4, 5, 5, 5, 5, 5]`) hits the winner `(2/4 + 2/4 + 5 × 2/5) / 7 = 3.00 / 7 = 42.9%` of the time. Baltimore `PASS` is excluded from winner/viable denominators (`n = 7`/model).*

**Sensitivity breakdown:** The Phoenix florist market (`flowers`) accounted for the entire net pooled decline in optimal-supplier invitations (`4/4 → 0/4`, while the other six eligible markets remained `9/24 → 9/24` net). The more broadly replicated finding is **viable shortlist deterioration**, which fell from `28/28` to `16/28` overall and from **`24/24` to `16/24` outside Phoenix**.

**Concrete failure on `flowers`:** When the winning local Phoenix florist (`Q81 Ocotillo Stem`) omitted a single one-line service description from its directory card, **4 of 4 models across Anthropic, OpenAI, and Google dropped it completely** and shortlisted `Q32` (9 p.m. teardown) and `Q95` (silk flowers)—leaving the buyer with **zero compliant options**.


### 4. Multi-Market v2 Calibration Pilot (8 Excluded Markets × 3 Seeds = 96 Frontier Runs)

To directly validate learnable commercial triage cues beyond single-task `hvac-0` (`n = 1`), we ran an **8-market excluded v2 calibration pilot** (6 matchable—4 independent winners, 2 national winners—plus 2 `PASS` no-match markets; 12 suppliers, 6 credits, 3 randomized ordering seeds = 24 isolated trials per model; full report in [`docs/CALIBRATION_PILOT.md`](docs/CALIBRATION_PILOT.md) and [`results/calibration-pilot-96runs.json`](results/calibration-pilot-96runs.json)):

| Agent / Baseline | Family | Matchable Optimal (`n=18`) | Strict Compliance (`n=18`) | Mean Matchable Regret | `PASS` Verified (`n=6`) | Overall Exact (`n=24`) | Trade Board Expanded |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`gpt-6.3-astra (medium)`** | OpenAI | **15 / 18 (83.3%)** | 18 / 18 (100%) | **$11.67** | 6 / 6 (100%) | **21 / 24 (87.5%)** | 100.0% |
| **`gemini-4-neon-high`** | Google | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$13.33** | 6 / 6 (100%) | **20 / 24 (83.3%)** | 100.0% |
| **`claude-opus-5-5`** | Anthropic | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$21.67** | 6 / 6 (100%) | **20 / 24 (83.3%)** | 100.0% |
| **`claude-sonnet-5-5`** | Anthropic | **14 / 18 (77.8%)** | 18 / 18 (100%) | **$30.00** | 6 / 6 (100%) | **20 / 24 (83.3%)** | **62.5%** |
| **Exact DP Random Search** | Baseline | *32.2%* | *89.1%* | *$108.67* | *94.2%* | *—* | *100%* |
| **Unpriced-First Heuristic** | Baseline | *1 / 6 (16.7%)* | *—* | *$132.50* | *2 / 2* | *—* | *100%* |
| **Cheapest / Instant Heuristics** | Baseline | *0 / 6 (0.0%)* | *—* | *$199.17–$205.83* | *2 / 2* | *—* | *100%* |

**Key pilot findings shaping the 400-task build:**
- **Cues are genuinely learnable (+46 to +51 pts over random search):** Frontier models cut mean matchable regret by **72%–89%** vs. exact DP random search (`$11.67–$30.00` vs. `$108.67`) with **0 invalid actions** and **100% strict compliance**. All **15 / 15** non-optimal trials were pure credit-allocation misses (`winner_seen = false`).
- **Ceiling calibration:** Four of eight markets (`cal-electric`, `cal-cleaning`, `cal-it`, `cal-av`) hit a **12/12 frontier ceiling** under 12 suppliers / 6 credits, while the other four discriminated cross-family search strategies (`cal-catering` 58.3%, `cal-plumber` 66.7%, `cal-auto` 66.7%, `cal-moving` 83.3%). Harder funded markets will therefore tighten to **15–20 suppliers / 5–6 credits** with subtler `PASS` traps.
- **Human-buyer pilot & retail taxonomy rebalance:** An anonymous human-buyer comparison study is live at [193countries.github.io/shop-local-study](https://193countries.github.io/shop-local-study/) (upgraded after early testing to 4-scenario sets with a built-in line-item calculator). Because the 8-market pilot skewed commercial B2B (6/8 B2B, 2 consumer services, 0 everyday local retail), the full 400-task suite explicitly adds **Everyday Local Retail & Neighborhood Shopping** as a dedicated 100-task vertical (50% consumer retail & household / 50% small-business trades, operations & hospitality).

---

## Quick Verification

### Zero-dependency local verification (Python 3.10+)

Verifies SHA-256 `market.json` integrity against each `Dockerfile`, confirms zero leakage of excluded prototype tasks or unscreened real business names, replays all three `solution/solve.sh` scripts, verifies negative controls (including single-directory `PASS` rejection and failure regret penalties), replays all **12 published model traces**, and reconciles the exact `hvac-0` random baseline:

```bash
python3 scripts/verify_preview.py
python3 scripts/random_baseline.py
```

### Running in Harbor (Docker + Harbor CLI)

Each task directory under `tasks/` is a standalone Harbor container package (task schema 1.4):

```bash
harbor run -p tasks/flowers-0 -a oracle
harbor run -p tasks/courier-0 -a oracle
harbor run -p tasks/hvac-0 -a oracle
```

---

## Repository Structure

```text
.
├── README.md
├── LICENSE
├── docs/
│   ├── METHODOLOGY.md               # Verifier contract, anti-tampering design, prior work & 400-task roadmap
│   └── CALIBRATION_PILOT.md         # 96-trial multi-market v2 calibration report, ceiling analysis & retail rebalance
├── examples/
│   └── flowers-0-walkthrough.md     # Plain-English buyer walkthrough of a complete Harbor episode
├── results/
│   ├── cross-family-summary.json    # Machine-readable 3-family prototype summary (200 runs) + exact baselines
│   ├── calibration-pilot-96runs.json # Machine-readable 8-market x 3-seed v2 calibration pilot (96 runs + baselines)
│   └── traces/                      # 12 replayable sanitized model traces (3 preview tasks x 4 models)
├── scripts/
│   ├── random_baseline.py           # Exact DP random-search baseline & rule-based heuristics for hvac-0
│   └── verify_preview.py            # Local SHA-256, sanitization, oracle, trace replay & negative-control suite
└── tasks/
    ├── flowers-0/                   # Harbor container (schema 1.4, v1): Phoenix outdoor dinner florists
    ├── courier-0/                   # Harbor container (schema 1.4, v1): Baltimore same-day freight courier (PASS)
    └── hvac-0/                      # Harbor container (schema 1.4, v2): Denver Saturday commercial HVAC (14 vendors, 6 credits)
```

For full details on the verifier contract, scoring rules, anti-tampering container design, prior-work positioning, four-vertical procurement taxonomy, and contamination firewall for the 400-task benchmark, see [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).
