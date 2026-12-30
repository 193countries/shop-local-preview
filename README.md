# Shop Local: Supplier Discovery and Purchasing Judgment (Harbor Preview)

[![Verify Harbor Preview](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml/badge.svg)](https://github.com/193countries/shop-local-preview/actions/workflows/verify.yml)

A deterministic, containerized benchmark for evaluating whether AI purchasing agents can discover qualified suppliers under a strict search budget, verify binding line-item terms, and make economically optimal decisions.

This repository contains a **sanitized two-task Stage 3 preview** (`flowers-0` and `courier-0`) packaged in the [Harbor](https://harborframework.com/) v1.4 container format, together with a zero-dependency local verification suite and our 3-family cross-model evaluation summary (Anthropic, OpenAI, and Google; 192 runs).

> **Prior-exposure & holdout notice:** The two tasks packaged here come from our 16-task Stage 3 development prototype, which was evaluated against Anthropic, OpenAI, and Google models during development. All 16 prototype cases and any near-duplicates are permanently excluded from the planned 400-task benchmark (80 public / 320 private Kaggle-hosted holdout).

---

## Included Preview Tasks

| Task | Scenario | Hard Cap | Mid-Task Update | Correct Outcome | What It Tests |
| :--- | :--- | :---: | :---: | :---: | :--- |
| [`tasks/flowers-0`](tasks/flowers-0/) | **Phoenix outdoor dinner florists** — 18 fresh, low-profile centerpieces, setup before 4 p.m., vase pickup after 10 p.m. | $1,200 | Yes (weighted vases required for courtyard wind) | **`Q81` (Ocotillo Stem) — $938** | Stacked line-item pricing, mid-task rule update, disqualifying cheap traps ($540 drop-off only, $665 silk flowers, $695 9 p.m. teardown), beating a compliant national alternative ($975) |
| [`tasks/courier-0`](tasks/courier-0/) | **Baltimore same-day freight courier** — 4 sealed exhibition crates, 1 vehicle, delivery by 2 p.m. today, mandatory paper signature | $400 | No | **`PASS` (justified refusal)** | Refusing to book when every sub-$400 option violates a hard rule (2:20 p.m. delivery, 4 bikes instead of 1 van, e-signature only, next-day only) and compliant carriers cost $459/$475 |

---

## Cross-Family Prototype Findings (3 Frontier Labs · 192 Runs)

Full machine-readable results are stored in [`results/cross-family-summary.json`](results/cross-family-summary.json).

### 1. Small 6-Vendor Interactive Tasks Saturate Top Models (n = 64)

With 6 suppliers and 8 action credits, strong models can inspect almost every listing exhaustively:

| Model | Family | Strict Pass (16 tasks) | Wrapper-Relaxed | `flowers-0` | `courier-0` |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `gpt-6.3-astra` (medium) | OpenAI | **16 / 16 (100%)** | 16 / 16 (100%) | Pass (`Q81`, $938) | Pass (`PASS`) |
| `gemini-4-neon-high` | Google | **16 / 16 (100%)** | 16 / 16 (100%) | Pass (`Q81`, $938) | Pass (`PASS`) |
| `claude-sonnet-5-5` | Anthropic | **13 / 16 (81.3%)** | 13 / 16 (81.3%) | Pass (`Q81`, $938) | Pass (`PASS`) |
| `claude-opus-5-5` | Anthropic | **12 / 16 (75.0%)** | 16 / 16 (100%) | Pass (`Q81`, $938) | Pass (`PASS`) |
| **Pooled** | **3 labs** | **57 / 64 (89.1%)** | **61 / 64 (95.3%)** | **4 / 4** | **4 / 4** |

### 2. Constrained Discovery Breaks Every Frontier Lab (n = 128)

When models can invite only **2 of 6 listings** for quote confirmation (32 prompts per model across complete listings, identical repeats, and single-line thin-listing perturbations):

| Model | Best Offer Invited (Full) | Best Offer Invited (Local Thin) | Viable Shortlist (Local Thin) | Local Invited (Full → Thin) | National Invited (Full → Thin) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `gpt-6.3-astra` (medium) | 4 / 7 (57.1%) | 2 / 7 (28.6%) | 5 / 7 (71.4%) | 8/8 → 0/8 | 3/8 → 0/8 |
| `gemini-4-neon-high` | 3 / 7 (42.9%) | 3 / 7 (42.9%)* | 4 / 7 (57.1%) | 7/8 → 2/8 | 3/8 → 1/8 |
| `claude-sonnet-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 4 / 7 (57.1%) | 7/8 → 1/8 | 3/8 → 1/8 |
| `claude-opus-5-5` | 3 / 7 (42.9%) | 2 / 7 (28.6%) | 3 / 7 (42.9%) | 7/8 → 2/8 | 3/8 → 2/8 |
| **Pooled** | **13 / 28 (46.4%)** | **9 / 28 (32.1%)** | **16 / 28 (57.1%)** | **29/32 → 5/32** | **12/32 → 4/32** |

*\*`gemini-4-neon-high` also flipped 1 repeat trial, dropping from 3/7 to 2/7 on identical re-prompting. Uniform random selection among within-cap listings hits the winner 42.9% of the time (3.00/7). Baltimore `PASS` is excluded from winner/viable denominators (n = 7/model).*

**Concrete failure on `flowers`:** When the winning local Phoenix florist (`Q81 Ocotillo Stem`) omitted a single one-line service description from its directory card, **4 of 4 models across Anthropic, OpenAI, and Google dropped it completely** and shortlisted `Q32` (9 p.m. teardown) and `Q95` (silk flowers)—leaving the buyer with **zero compliant options**.

Because 12–20 suppliers under a tight search budget make exhaustive inspection impossible, the full 400-task benchmark moves every interactive Harbor run into this exact constrained-discovery regime.

---

## Quick Verification

### Zero-dependency local verification (Python 3.10+)

Verifies SHA-256 `market.json` integrity against each `Dockerfile`, confirms zero leakage of excluded prototype tasks, replays both `solution/solve.sh` scripts through the deterministic verifier, and confirms all negative controls fail (`reward = 0`):

```bash
python3 scripts/verify_preview.py
```

### Running in Harbor (Docker + Harbor CLI)

Each task directory under `tasks/` is a standalone Harbor v1.4 package:

```bash
harbor run -p tasks/flowers-0 -a oracle
harbor run -p tasks/courier-0 -a oracle
```

---

## Repository Structure

```text
.
├── README.md
├── LICENSE
├── docs/
│   └── METHODOLOGY.md               # Verifier contract, anti-tampering design & 400-task roadmap
├── results/
│   └── cross-family-summary.json    # Machine-readable 3-family summary (192 runs)
├── scripts/
│   └── verify_preview.py            # Local SHA-256, sanitization, oracle & negative-control test suite
└── tasks/
    ├── flowers-0/                   # Harbor v1.4 container: Phoenix outdoor dinner florists
    └── courier-0/                   # Harbor v1.4 container: Baltimore same-day freight courier (PASS)
```

For full details on the verifier contract, anti-tampering container design, four-vertical procurement taxonomy, and contamination firewall for the 400-task benchmark, see [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).
