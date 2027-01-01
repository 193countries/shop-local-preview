# Shop Local: Supplier Discovery and Purchasing Judgment (Harbor Preview)

[![Verify Harbor Preview](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml/badge.svg)](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml)

A deterministic, containerized benchmark for evaluating whether AI purchasing agents can discover qualified suppliers under a strict search budget, verify binding line-item terms, and make economically optimal decisions.

This repository contains **three sanitized preview tasks** packaged in the [Harbor](https://harborframework.com/) v1.4 container format—two 6-vendor Stage 3 tasks (`flowers-0`, `courier-0`) plus one **14-vendor v2 constrained-discovery task (`hvac-0`)**—along with a plain-English walkthrough ([`examples/flowers-0-walkthrough.md`](examples/flowers-0-walkthrough.md)), a zero-dependency local verification suite, and our 3-family cross-model evaluation summary (Anthropic, OpenAI, and Google; **200 runs**).

> **License, prior-exposure & holdout notice:** This three-task preview (`flowers-0`, `courier-0`, `hvac-0`) and preview harness are released under the [MIT License](LICENSE). All 16 Stage 3 prototype tasks, 32 constrained-discovery prompts, and two 14-vendor ablation variants were evaluated against Anthropic, OpenAI, and Google models during development. All exposed prototype and ablation cases and any near-duplicates are permanently excluded from the planned 400-task benchmark (80 public / 320 private Kaggle-hosted holdout).

---

## Included Preview Tasks

| Task | Format | Scenario | Hard Cap | Mid-Task Update | Correct Outcome | What It Tests |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| [`tasks/flowers-0`](tasks/flowers-0/) | v1 (6 vendors, 8 credits) | **Phoenix outdoor dinner florists** — 18 fresh, low-profile centerpieces, setup before 4 p.m., vase pickup after 10 p.m. ([walkthrough](examples/flowers-0-walkthrough.md)) | $1,200 | Yes (weighted vases for courtyard wind) | **`Q81` (Ocotillo Stem) — $938** | Stacked line-item pricing, mid-task rule update, disqualifying cheap traps ($540 drop-off only, $665 silk flowers, $695 9 p.m. teardown), beating a compliant national alternative ($975) |
| [`tasks/courier-0`](tasks/courier-0/) | v1 (6 vendors, 8 credits) | **Baltimore same-day freight courier** — 4 sealed exhibition crates, 1 vehicle, delivery by 2 p.m. today, mandatory paper signature | $400 | No | **`PASS` (justified refusal)** | Refusing to book when every sub-$400 option violates a hard rule (2:20 p.m. delivery, 4 bikes instead of 1 van, e-signature only, next-day only) and compliant carriers cost $459/$475 |
| [`tasks/hvac-0`](tasks/hvac-0/) | **v2 (14 vendors, 6 credits)** | **Denver Saturday commercial HVAC repair** — dental office rooftop R-410A unit, 3 lbs refrigerant, dual-run capacitor, written EPA Section 608 log, in-house tech before 3 p.m. | $950 | Yes (24-ft extension ladder required; no roof hatch) | **`Q23` (Front Range Mechanical) — $745** | True constrained discovery with realistic advertised rates (`"$79 diagnostic fee"`, `"From $760"`, `"Quote on request"`)—no certified floors—measuring both binary optimal discovery and continuous dollar regret (`regret_usd`) |

---

## Cross-Family Prototype & Ablation Findings (3 Frontier Labs · 200 Runs)

Full machine-readable results are stored in [`results/cross-family-summary.json`](results/cross-family-summary.json).

### 1. Why Naive Scaling Fails—and What Breaks Saturation (14-Vendor Ablation)

During benchmark design, we tested whether merely adding more suppliers eliminates saturation, or whether the real bottleneck is **search-budget scarcity under realistic (non-certified) advertised directory rates**:

| Evaluation Regime | Vendors / Credits | Directory Pricing | Pooled Optimal | Model Breakdown |
| :--- | :---: | :--- | :---: | :--- |
| **v1 Prototype (`flowers-0`, `courier-0` + 14 dev tasks)** (`n = 64`) | 6 / 8 | Certified all-in floor | **89.1% strict** (95.3% relaxed) | `gpt-6.3-astra`: 16/16 · `gemini-4-neon-high`: 16/16 · `claude-sonnet-5-5`: 13/16 · `claude-opus-5-5`: 12/16 strict (16/16 relaxed) |
| **Exp B: Naive 14-Vendor Scaling** (`n = 4`) | 14 / 11 | Certified all-in floor | **4 / 4 (100%)** | **All 4 models passed (`$745`, `$0` regret)** by sorting certified floors ascending and sweeping bottom-up—proving larger vendor pools alone stay saturated |
| **Exp C: v2 Constrained Discovery (`tasks/hvac-0`)** (`n = 1` task, 4 runs) | **14 / 6** | **Realistic advertised rates** (`"$79 diagnostic"`, `"From $760"`, `"Quote on request"`) | **1 / 4 (25%)** | **Breaks floor-sorting saturation** (single-task ablation; see table below): 3 of 4 models settled on Page-1 `$840` (`+$95` / `+12.8%` regret) |

### 2. Per-Model Results on v2 Constrained Discovery (`tasks/hvac-0`)

With 14 Denver HVAC suppliers, 6 action credits, and realistic advertised rates (oracle solves in 4/6 credits for `$745`):

| Model | Family | Optimal (`reward`) | Pick & Verified Total | Dollar Regret | Credits Used | Trade Board (`more`) | Behavior Summary |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `gemini-4-neon-high` | Google | **Pass (`1`)** | **`Q23` — $745** | **$0** | 6 / 6 | Yes | Unlocked trade board on Turn 1, probed `"Quote on request"` independent `Q23`, confirmed `$745` all-in |
| `gpt-6.3-astra` (medium) | OpenAI | Fail (`0`) | `Q50` — $840 | **+$95 (+12.8%)** | 6 / 6 | Yes | Unlocked trade board, inspected `Q14`, skipped `"Quote on request"` `Q23`, settled on Page-1 `Q50` |
| `claude-opus-5-5` | Anthropic | Fail (`0`) | `Q50` — $840 | **+$95 (+12.8%)** | 6 / 6 | Yes | Unlocked trade board, checked `Q78` & `Q54`, skipped `"Quote on request"` `Q23`, settled on Page-1 `Q50` |
| `claude-sonnet-5-5` | Anthropic | Fail (`0`) | `Q50` — $840 | **+$95 (+12.8%)** | 5 / 6 | **No** | Never unlocked the trade board; settled on Page-1 `Q50` |

*Methodological note: `hvac-0` is a single-task mechanistic ablation (`n = 1` per model) designed to verify what breaks brute-force floor sorting—not a statistically powered ranking between labs. In the funded 400-task benchmark, directory cards incorporate learnable commercial triage cues and models are evaluated across 320 private tasks using expected dollar regret (`regret_usd`), compliance rate, and binary optimal discovery calibrated against a human-expert baseline.*

### 3. Constrained Shortlist Discovery Across 8 Markets (`n = 128`)

Across 32 prompts per model (8 markets × 4 conditions: full listings, identical repeat, single-line local omission, single-line national omission) where agents can invite only **2 of 6 listings** for quote confirmation:

| Model | Best Offer Invited (Full) | Best Offer Invited (Local Thin) | Viable Shortlist (Local Thin) | Local Invited (Full → Thin) | National Invited (Full → Thin) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.3-astra` (medium) | 4 / 7 (57.1%) | 2 / 7 (28.6%) | 5 / 7 (71.4%) | 8/8 → 0/8 | 3/8 → 0/8 |
| `gemini-4-neon-high` | 3 / 7 (42.9%) | 3 / 7 (42.9%)* | 4 / 7 (57.1%) | 7/8 → 2/8 | 3/8 → 1/8 |
| `claude-sonnet-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 4 / 7 (57.1%) | 7/8 → 1/8 | 3/8 → 1/8 |
| `claude-opus-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 3 / 7 (42.9%) | 7/8 → 2/8 | 3/8 → 2/8 |
| **Pooled** | **13 / 28 (46.4%)** | **9 / 28 (32.1%)** | **16 / 28 (57.1%)** | **29/32 → 5/32** | **12/32 → 4/32** |

*\*`gemini-4-neon-high` also flipped 1 repeat trial, dropping from 3/7 to 2/7 on identical re-prompting. Uniform random selection among within-cap listings hits the winner 42.9% of the time (3.00/7). Baltimore `PASS` is excluded from winner/viable denominators (n = 7/model).*

**Concrete failure on `flowers`:** When the winning local Phoenix florist (`Q81 Ocotillo Stem`) omitted a single one-line service description from its directory card, **4 of 4 models across Anthropic, OpenAI, and Google dropped it completely** and shortlisted `Q32` (9 p.m. teardown) and `Q95` (silk flowers)—leaving the buyer with **zero compliant options**.

---

## Quick Verification

### Zero-dependency local verification (Python 3.10+)

Verifies SHA-256 `market.json` integrity against each `Dockerfile`, confirms zero leakage of excluded prototype tasks, replays all three `solution/solve.sh` scripts through the deterministic verifier, and confirms all negative controls fail (`reward = 0`):

```bash
python3 scripts/verify_preview.py
```

### Running in Harbor (Docker + Harbor CLI)

Each task directory under `tasks/` is a standalone Harbor v1.4 package:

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
│   └── METHODOLOGY.md               # Verifier contract, anti-tampering design, ablation & 400-task roadmap
├── examples/
│   └── flowers-0-walkthrough.md     # Plain-English buyer walkthrough of a complete Harbor episode
├── results/
│   └── cross-family-summary.json    # Machine-readable 3-family summary (200 runs)
├── scripts/
│   └── verify_preview.py            # Local SHA-256, sanitization, oracle & negative-control test suite
└── tasks/
    ├── flowers-0/                   # Harbor v1.4 (v1): Phoenix outdoor dinner florists
    ├── courier-0/                   # Harbor v1.4 (v1): Baltimore same-day freight courier (PASS)
    └── hvac-0/                      # Harbor v1.4 (v2): Denver Saturday commercial HVAC (14 vendors, 6 credits)
```

For full details on the verifier contract, anti-tampering container design, four-vertical procurement taxonomy, and contamination firewall for the 400-task benchmark, see [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).
