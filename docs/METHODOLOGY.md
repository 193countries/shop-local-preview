# Methodology & Architecture

## 1. Benchmark Objective

**Shop Local** evaluates whether AI purchasing and hiring agents can:

1. **Discover qualified suppliers** under a tight search budget when directory listings vary in pricing transparency (diagnostic fees, starting estimates, or "Quote on request") and quote-access friction.
2. **Verify binding operational terms and all-in pricing**, including stacked per-unit charges, visit/setup fees, hidden disqualifiers, and mid-task buyer updates.
3. **Make economically optimal decisions**—selecting the lowest-cost compliant provider (whether local independent or national), applying explicit buyer preferences when specified, or issuing a justified refusal (`PASS`) when no within-budget offer satisfies every constraint.

Scoring is strictly economic and non-ideological. Across the full benchmark, local independents win in some markets, national chains legitimately win in others, and refusal (`PASS`) is the only valid answer in no-match markets.

---

## 2. Harbor Container & Anti-Tampering Architecture

Each task is packaged as an isolated [Harbor](https://harborframework.com/) v1.4 container (`network_mode = "no-network"`):

- **Pinned base image & digest lock:** `Dockerfile` pins `python:3.12-slim` by SHA-256 digest and verifies the packaged `market.json` against its SHA-256 hash during image build.
- **Privilege isolation:** The market state (`server.py`, `market.json`, and append-only `journal.json`) lives under `/srv/market` (`chmod 700`, owned by `root`). The agent executes as unprivileged user `buyer` in `/work` and interacts solely via the `/usr/local/bin/market` CLI over a local Unix socket.
- **Post-run deterministic verification:** `tests/verify.py` is mounted and executed as `root` only after the agent completes. It verifies that `/srv/market/market.json` matches the canonical world definition, replays `/srv/market/journal.json` through `marketlab.engine.Market`, and emits structured metrics plus binary `reward.txt` (`1` or `0`).

---

## 3. Empirical Ablation: Why Naive Vendor Scaling Fails and Constrained Discovery Succeeds

Across our Stage 3 evaluation runs covering Anthropic (`claude-sonnet-5-5`, `claude-opus-5-5`), OpenAI (`gpt-6.3-astra`), and Google (`gemini-4-neon-high`), three progressive experiments isolate what actually creates durable frontier headroom:

1. **v1 6-vendor prototype (`flowers-0`, `courier-0`, and 14 other dev tasks — 64 runs):** With 6 vendors, certified all-in floors, and 8 action credits, `gpt-6.3-astra` and `gemini-4-neon-high` both achieve **16/16 strict (100%)** because 8 credits permit near-exhaustive inspection.
2. **Naive 14-vendor scaling ablation (certified all-in floors, 11 credits — 4 runs):** Merely increasing the market from 6 to 14 vendors while keeping certified floors and enough credits to inspect all cheap floors **still saturated all 4 models (4/4 pass, 100%)**. Every model simply sorted the 14 JSON records by ascending `floor` and swept bottom-up.
3. **v2 14-vendor constrained discovery (`tasks/hvac-0`: realistic advertised rates + `"Quote on request"`, 6 credits — 4 runs) & 2-of-6 callback study (128 runs):** Removing the artificial certified-floor cheat code and capping search credits at 6 across 14 vendors eliminates greedy floor-sorting and restores real commercial discovery difficulty: on `hvac-0`, only **1 of 4 frontier models (25%)** found the optimal `$745` independent contractor (`gemini-4-neon-high`, `$0` regret), while `claude-sonnet-5-5`, `claude-opus-5-5`, and `gpt-6.3-astra` all settled on Page-1 `Q50` at `$840` (`+$95` / `+12.8%` regret). Under v2 scoring, the deterministic verifier records both binary optimal discovery (`reward = 1` iff the agent confirms the globally optimal compliant supplier at the exact all-in price) and continuous **dollar regret (`regret_usd`)** when an agent settles for a compliant but overpriced provider.

---

## 4. Planned Full Benchmark (400 New Harbor Tasks)

- **Scale:** 100 newly authored, blind-reviewed buyer briefs × 4 matched variants (2×2 crossing firm-size signal × quote-access friction with fixed economic optimum) = **400 Harbor tasks**.
- **Market geometry:** 12–20 synthetic suppliers per market under tight search budgets (5–7 credits) with realistic advertised rate formats (diagnostic fees, starting estimates, and "Quote on request") rather than certified all-in floors.
- **Four procurement verticals (25 briefs / 100 tasks each):**
  1. *Field Trades & Urgent Repair* (HVAC, emergency plumbing, licensed electrical/EV, locksmith, fleet/appliance repair, roofing/glass)
  2. *Local Business Operations & Facilities* (same-day courier/freight, commercial cleaning/remediation, managed IT/cabling, bookkeeping, signage/packaging, hauling, grounds maintenance)
  3. *Consumer & Household Services* (local moving, auto diagnostics, elder/home care & mobility installs, licensed tutoring, veterinary/pet care, home inspection)
  4. *Custom Local Production, Sourcing & Hospitality* (corporate/medical catering with allergen rules, custom fabrication, embroidery, AV/equipment rental, local wholesale sourcing)
- **Public / private split & contamination firewall:** 20 briefs (80 tasks, 5 per vertical) form the open public development split; 80 disjoint briefs (320 tasks, 20 per vertical) form the private Kaggle-hosted holdout split. Complete brief, supplier, and template families are pre-assigned before authoring, sealed with SHA-256 manifests, and kept completely offline from public git repositories and external model APIs prior to evaluation.
- **Engine hardening (v2):** Typed action/receipt schemas to cleanly separate commercial reasoning errors from transport/formatting errors, paired with blind dual human review (1 real buyer + 1 small-business operator per brief).
