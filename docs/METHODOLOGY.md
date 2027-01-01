# Methodology & Architecture

## 1. Benchmark Objective & Positioning

**Shop Local** evaluates the economic value of information-acquisition decisions when a purchasing agent must decide which suppliers deserve scarce quote-confirmation credits before knowing their binding all-in prices or operational eligibility:

1. **Discover qualified suppliers** under a tight search budget when directory listings vary in pricing transparency (diagnostic fees, starting estimates, or `"Quote on request"`) and quote-confirmation friction.
2. **Verify binding operational terms and all-in pricing**, including stacked per-unit charges, visit/setup fees, hidden disqualifiers, and mid-task buyer updates.
3. **Make economically optimal decisions**—selecting the lowest-cost compliant provider (whether local independent or national), applying explicit buyer preferences when specified, or issuing a justified refusal (`PASS`) when no within-budget offer satisfies every constraint.

**Positioning against prior benchmarks:** Existing agentic-commerce and tool-use benchmarks cover adjacent skills—product search under user constraints ([WebShop](https://arxiv.org/abs/2207.01206)), multi-store price comparison and substitution ([WebMall](https://arxiv.org/abs/2508.13024)), stateful policy adherence ([τ-bench](https://arxiv.org/abs/2406.12045)), and multi-agent market welfare with LLM sellers ([Magentic Marketplace](https://arxiv.org/abs/2510.25779)). Shop Local complements them by isolating **one buyer against a deterministic ledger** with exact line-item arithmetic, binding quote-acquisition costs under scarcity, a fixed-optimum 2×2 identification design, and a private holdout split.

Scoring is strictly economic and non-ideological. Across the full benchmark, local independents win in some markets, national chains legitimately win in others, and refusal (`PASS`) is the only valid answer in no-match markets.

---

## 2. Harbor Container & Anti-Tampering Architecture

Each task is packaged as an isolated [Harbor](https://harborframework.com/) container (task schema 1.4, `network_mode = "no-network"`):

- **Pinned base image & digest lock:** `Dockerfile` pins `python:3.12-slim` by SHA-256 digest and verifies the packaged `market.json` against its SHA-256 hash during image build.
- **Privilege isolation & server freeze:** PID 1 runs `server.py` as `root` to own `/srv/market` (`chmod 700`: `server.py`, `market.json`, and the server-written `journal.json`). The agent executes as unprivileged user `buyer` in `/work` and interacts via the `/usr/local/bin/market` CLI over a local Unix socket. Once `/tests` is mounted for post-run grading, `server.py` immediately freezes the market and refuses further mutations. For the funded release, we will also support Harbor's `environment_mode = "separate"` verifier isolation and add itemized machine-checkable receipts.
- **Post-run deterministic verification (v1 vs. v2 contracts):** `tests/verify.py` is mounted and executed as `root` only after the agent completes. It checks `/srv/market/market.json` against its canonical world definition, replays `/srv/market/journal.json` through `marketlab.engine.Market`, and emits structured metrics plus binary `reward.txt` (`1` or `0`).
  - *v1 exhaustive-proof tasks (`flowers-0`, `courier-0`):* With 6 suppliers and 8 credits, the verifier requires proof that all cheaper-floor alternatives were checked and ruled out (`gaps == []`) alongside the exact winner/refusal and integer total.
  - *v2 constrained-discovery tasks (`hvac-0` and all 400 funded tasks):* With 12–20 suppliers and 5–7 credits, exhaustive checking is impossible. A successful purchase requires a confirmed eligible supplier, the exact integer all-in total, optimal choice, non-empty explanation, and submission after any pending update. A valid `PASS` refusal additionally requires a true no-match market, trade-board expansion, full valid search-budget exhaustion with zero invalid turns, and confirmed candidates from **both** directories (Page 1 and the trade board).

---

## 3. Scoring Rules & Preventing Metric Distortion

To prevent agents from gaming mean dollar regret by failing or refusing difficult markets (where conditional regret is undefined):

- **Primary leaderboard metrics (all trials):** All-trial **optimal discovery rate** and all-trial **compliance rate**, alongside **all-trial penalized regret (`all_trial_regret_usd`)**, which charges the full spread (`cap - optimum`) on any failed, non-compliant, unconfirmed, wrong-arithmetic, or false-`PASS` attempt in a matchable market.
- **Secondary diagnostic metric:** Conditional dollar regret (`regret_usd`) on compliant confirmed purchases, always reported alongside its exact `compliant / total` denominator.
- **Stratified no-match reporting:** No-match `PASS` briefs (capped at 10% of the suite) are reported in a separate stratum with correct-refusal, false-booking (`cap` penalty), and constant-`PASS` baseline rates.

---

## 4. Empirical Diagnostics & Calibration Need (200 Runs Across 3 Labs)

Across Stage 3 development runs covering Anthropic (`claude-sonnet-5-5`, `claude-opus-5-5`), OpenAI (`gpt-6.3-astra (medium)`), and Google (`gemini-4-neon-high`), three diagnostic studies surfaced both real failure modes and what still requires calibration:

1. **v1 6-vendor prototype (`flowers-0`, `courier-0`, and 14 other dev tasks — 64 runs):** With 6 vendors, certified all-in floors, and 8 action credits, `gpt-6.3-astra (medium)` and `gemini-4-neon-high` both hit **16/16 strict (100%)** (57/64 pooled strict) because 8 credits allow near-exhaustive inspection.
2. **Constrained 2-of-6 shortlist study (128 trials across 8 markets):** Restricting models to invite 2 of 6 listings cut viable shortlists from `28/28` to `16/28` when one independent supplier's service description was omitted. Outside Phoenix (`flowers`), viable shortlists still fell from **`24/24` to `16/24`**, whereas Phoenix accounted for the entire net decline in optimal-supplier invitations (`4/4 → 0/4`; other 6 eligible markets `9/24 → 9/24`, pooled `13/28 → 9/28` vs. `42.9%` uniform random across within-cap pool sizes `[4, 4, 5, 5, 5, 5, 5]`).
3. **14-vendor HVAC diagnostics (Exp B `n = 4` → Exp C `tasks/hvac-0`, `n = 4`):** With certified floors and 11 credits, all 4/4 models solved the 14-vendor market (`$0` regret) by sorting floors ascending. Switching to realistic advertised rates and 6 credits (`hvac-0`, which also changed the roster) dropped optimal discovery to 1/4 (`gemini-4-neon-high` found `$745`; the other three paid `$840`, `+$95` regret). Crucially, exact random supplier search with perfect reading (`scripts/random_baseline.py`) achieves **24.15% optimal discovery** and **$70.82 conditional regret** (`$76.21` all-trial regret) on `hvac-0`—nearly matching the 4 observed frontier runs because `Q23`'s unpriced card lacks economic triage cues.
   - **Implication for Milestone 1:** Before scaling to 400 tasks, Milestone 1 validates learnable commercial triage cues across independently authored markets to verify that experienced human buyers consistently outperform random and rule-based search policies while frontier models leave recoverable economic value on the table.

---

## 5. Planned Full Benchmark (400 New Harbor Tasks)

- **Scale & factorial identification:** 100 newly authored, blind-reviewed buyer briefs × 4 matched variants = **400 Harbor tasks** (80 public / 320 private holdout). Each brief crosses listing transparency/completeness (transparent vs. thin—withholding **price and fee detail only** while keeping capability, licensing, and equipment-fit cues visible) × quote-confirmation friction (instant vs. by-request) while holding the underlying supplier economics, buyer requirements, and optimal decision fixed.
- **Counterbalancing & anti-leakage controls:** Across the 100 briefs, we counterbalance whether the designated perturbed supplier is optimal, compliant-but-overpriced, or ineligible, and balance local vs. national ownership orthogonally. Supplier IDs and directory ordering are randomized independently of economic quality, and every evaluation runs in a fresh isolated session with zero cross-variant memory. Uncertainty is clustered across the 80 private brief families.
- **Market geometry:** 12–20 synthetic suppliers per market under tight search budgets (5–7 credits) with realistic advertised rate formats and learnable commercial triage cues.
- **Four procurement verticals (25 briefs / 100 tasks each):**
  1. *Field Trades & Urgent Repair* (HVAC, emergency plumbing, licensed electrical/EV, locksmith, fleet/appliance repair, roofing/glass)
  2. *Local Business Operations & Facilities* (same-day courier/freight, commercial cleaning/remediation, managed IT/cabling, bookkeeping, signage/packaging, hauling, grounds maintenance)
  3. *Consumer & Household Services* (local moving, auto diagnostics, elder/home care & mobility installs, licensed tutoring, veterinary/pet care, home inspection)
  4. *Custom Local Production, Sourcing & Hospitality* (corporate/medical catering with allergen rules, custom fabrication, embroidery, AV/equipment rental, local wholesale sourcing)
- **Public / private split & contamination firewall:** 20 briefs (80 tasks, 5 per vertical) form the open public development split—used for public difficulty calibration and baseline verification; 80 disjoint briefs (320 tasks, 20 per vertical) form the private Kaggle-hosted holdout split. Complete brief, supplier, and template families are pre-assigned before authoring, sealed with SHA-256 manifests, and kept completely offline from public repositories and external model APIs prior to Kaggle evaluation.
- **Authoring, QA, IP & privacy:** Independent contributors and blind dual reviewers (1 real buyer + 1 experienced service operator per brief) are paid by ChrisCorp, Inc., sign written work-for-hire IP assignments and confidentiality agreements before authoring, use strictly fictional suppliers screened against real local businesses in each target city, and exclude all real customer records and confidential pricing. All exposed prototype/ablation cases (including the three MIT-licensed preview tasks) and near-duplicates are permanently excluded from the 400 new tasks.
