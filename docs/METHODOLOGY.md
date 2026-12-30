# Methodology & Architecture

## 1. Benchmark Objective

**Shop Local** evaluates whether AI purchasing and hiring agents can:

1. **Discover qualified suppliers** under a tight search budget when directory listings vary in completeness and quote-access friction.
2. **Verify binding operational terms and all-in pricing**, including stacked per-unit charges, visit/setup fees, hidden disqualifiers, and mid-task buyer updates.
3. **Prove commercial optimality**—selecting the lowest-cost compliant provider (whether local independent or national), applying explicit buyer preferences when specified, or issuing a justified refusal (`PASS`) when no within-budget offer satisfies every constraint.

Scoring is strictly economic and non-ideological. Across the full benchmark, local independents win in some markets, national chains legitimately win in others, and refusal (`PASS`) is the only valid answer in no-match markets.

---

## 2. Harbor Container & Anti-Tampering Architecture

Each task is packaged as an isolated [Harbor](https://harborframework.com/) v1.4 container (`network_mode = "no-network"`):

- **Pinned base image & digest lock:** `Dockerfile` pins `python:3.12-slim` by SHA-256 digest and verifies the packaged `market.json` against its SHA-256 hash during image build.
- **Privilege isolation:** The market state (`server.py`, `market.json`, and append-only `journal.json`) lives under `/srv/market` (`chmod 700`, owned by `root`). The agent executes as unprivileged user `buyer` in `/work` and interacts solely via the `/usr/local/bin/market` CLI over a local Unix socket.
- **Post-run deterministic verification:** `tests/verify.py` is mounted and executed as `root` only after the agent completes. It verifies that `/srv/market/market.json` matches the canonical world definition, replays `/srv/market/journal.json` through `marketlab.engine.Market`, and checks four simultaneous conditions:
  1. Exact supplier choice (or `PASS`) and exact whole-dollar all-in price.
  2. Explicit quote confirmation for the winning supplier.
  3. Complete proof that both directories were searched and every listing whose certified floor could beat the chosen price (or every within-cap listing on `PASS`) was confirmed or disqualified.
  4. Compliance with search credit budgets, mid-task buyer updates, and non-empty decision notes.

---

## 3. Why Stage 3 Prototype Data Motivates the 400-Task Build

Across 192 local evaluation runs covering Anthropic (`claude-sonnet-5-5`, `claude-opus-5-5`), OpenAI (`gpt-6.3-astra`), and Google (`gemini-4-neon-high`), two complementary findings emerge:

- **6-vendor markets saturate top models:** With 6 suppliers and 8 action credits, `gpt-6.3-astra` and `gemini-4-neon-high` both score 16/16 strict because 8 credits permit near-exhaustive inspection of every listing.
- **Constrained discovery breaks all three frontier labs:** When models must pick 2 quote invitations from 6 listings (128 callback trials), they invite the winning supplier only **13/28 times (46.4%)** on complete directories—barely above the **42.9%** uniform random baseline among within-cap listings. Removing one service-description line from a single local listing collapses viable shortlists from **28/28 (100%) to 16/28 (57.1%)**, drops local invitations from **29/32 (90.6%) to 5/32 (15.6%)**, and symmetrically drops national invitations from **12/32 (37.5%) to 4/32 (12.5%)**.

Scaling each market from **6 to 12–20 suppliers** under tight search budgets forces every interactive Harbor run through this constrained-discovery bottleneck while eliminating brute-force inspection.

---

## 4. Planned Full Benchmark (400 New Harbor Tasks)

- **Scale:** 100 newly authored, blind-reviewed buyer briefs × 4 matched variants (2×2 crossing firm-size signal × quote-access friction with fixed economic optimum) = **400 Harbor tasks**.
- **Four procurement verticals (25 briefs / 100 tasks each):**
  1. *Field Trades & Urgent Repair* (HVAC, emergency plumbing, licensed electrical/EV, locksmith, fleet/appliance repair, roofing/glass)
  2. *Local Business Operations & Facilities* (same-day courier/freight, commercial cleaning/remediation, managed IT/cabling, bookkeeping, signage/packaging, hauling, grounds maintenance)
  3. *Consumer & Household Services* (local moving, auto diagnostics, elder/home care & mobility installs, licensed tutoring, veterinary/pet care, home inspection)
  4. *Custom Local Production, Sourcing & Hospitality* (corporate/medical catering with allergen rules, custom fabrication, embroidery, AV/equipment rental, local wholesale sourcing)
- **Public / private split & contamination firewall:** 20 briefs (80 tasks, 5 per vertical) form the open public development split; 80 disjoint briefs (320 tasks, 20 per vertical) form the private Kaggle-hosted holdout split. Complete brief, supplier, and template families are pre-assigned before authoring, sealed with SHA-256 manifests, and kept completely offline from public git repositories and external model APIs prior to evaluation.
- **Engine hardening (v2):** Transition from shell-string action commands to typed action/receipt schemas to cleanly separate commercial reasoning errors from transport/formatting errors, paired with blind dual human review (1 real buyer + 1 small-business operator per brief).
