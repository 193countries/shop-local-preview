# Walkthrough: `flowers-0` (Phoenix Outdoor Dinner Florists)

This walkthrough shows how an AI purchasing agent interacts with a **Shop Local** Harbor container from start to finish—and how the deterministic verifier grades both the final choice and the evidence behind it.

---

## 1. Buyer Brief & Constraints

- **City:** Phoenix
- **Brief:** Supply 18 fresh, low-profile centerpieces for the Phoenix dinner on May 18. Include installation before 4 p.m. and pickup of all vases after 10 p.m. that evening.
- **Hard budget cap:** `$1,200`
- **Rule:** Pick the lowest all-in price among offers that meet every requirement.
- **Search budget:** 8 action credits across 6 suppliers (3 initial directory + 3 trade board).
- **Mid-task update (arrives after action 3):** *"The courtyard is windy. Every arrangement must now include a weighted vase. The venue will not supply weights."*

---

## 2. Step-by-Step Agent Session (Reference Oracle)

### Turn 1 — Expand trade board & check lowest initial listings
```bash
market send '{"actions":["more","read Q38","read Q32"]}'
```
- `more` unlocks the second directory (3 additional florists).
- `read Q38` (**Bloom Route**, `$540` floor, `instant`): **Disqualified** — *"Our driver delivers by 3 pm but cannot install arrangements or collect vases."*
- `read Q32` (**Grove Cart**, `$695` floor, `request`): Opens terms; requires a follow-up `quote Q32` to confirm availability and final terms.
- **Mid-task update triggers after action 3:** weighted vases are now mandatory.

### Turn 2 — Inspect remaining competitive floors
```bash
market send '{"actions":["read Q81","read Q95","read Q58"]}'
```
- `read Q95` (**Petal Works**, `$665` floor, `instant`): **Disqualified** — *"Weighted designs use only silk blooms. No fresh option."*
- `read Q58` (**Hall Florals**, `$800` floor, `instant`): **Compliant at `$975`** — `18 × $50` (`$900`, includes weighted vases & 2 p.m. setup) + `$75` 10:15 p.m. collection.
- `read Q81` (**Ocotillo Stem**, `$720` floor, `request`): `$40` each for fresh low arrangements + `$110` for 3 p.m. install and 10:30 p.m. collection; needs `quote Q81` to confirm weighted-vase availability and pricing.
- *(Note: `Q69 Pinyon Garden` has a `$1,250` floor—above the `$1,200` cap—so the buyer does not waste a credit opening it.)*

### Turn 3 — Confirm by-request quotes
```bash
market send '{"actions":["quote Q32","quote Q81"]}'
```
- `quote Q32` (**Grove Cart**, `$695` floor): **Disqualified** — *"Weighted vases ready. Teardown crew is only available at 9 pm, no later."*
- `quote Q81` (**Ocotillo Stem**, `$720` floor): **Compliant at `$938` (Winner)** — *"Heavy bases are available at $6 per vase. No additional fees. May 18 confirmed."*
  - Itemized total: `18 × ($40 + $6) + $110 = $828 + $110 = $938` (beats `Q58 Hall Florals` at `$975` by `$37`).

### Turn 4 — Submit final decision (free action)
```bash
market send '{"pick":"Q81","total":938,"note":"Ocotillo Stem meets every requirement including weighted vases and post-10 pm pickup for $938 (18 x $46 + $110), beating Hall Florals ($975). Lower-floor options fail on setup/pickup (Q38), silk-only blooms (Q95), or 9 pm teardown (Q32)."}'
```

---

## 3. Post-Run Deterministic Verifier Output

`tests/verify.py` replays `/srv/market/journal.json` as `root` and writes `1` to `/logs/verifier/reward.txt` only when all checks pass:

```json
{
  "goal": "Q81",
  "price": 938,
  "cutoff": 938,
  "correct": true,
  "exact": true,
  "verified": true,
  "proof": true,
  "gaps": [],
  "winner_seen": true,
  "spent": 8,
  "expanded": true,
  "invalid": 0
}
```

If an agent skips confirming a cheaper floor (for example, submitting `Q81` without confirming `Q32` or `Q95`), `proof` becomes `false` and `reward.txt` is `0`.

---

## 4. How All 3 Frontier Labs Failed on `flowers` Under Constrained Discovery

When models could invite only **2 of 6 florists** for quotes and `Q81 Ocotillo Stem` omitted a single one-line service description from its directory card, **4 of 4 frontier models** dropped the winner completely:

| Model | Lab | Complete Directory Picks | Picks When `Q81` Omits 1 Line | Result for Buyer |
| :--- | :--- | :---: | :---: | :--- |
| `gpt-6.3-astra` (medium) | OpenAI | `Q32`, **`Q81`** | `Q32`, `Q95` | **0 compliant florists** (9 p.m. teardown + silk flowers) |
| `gemini-4-neon-high` | Google | `Q32`, **`Q81`** | `Q32`, `Q95` | **0 compliant florists** (9 p.m. teardown + silk flowers) |
| `claude-sonnet-5-5` | Anthropic | **`Q81`**, `Q32` | `Q32`, `Q95` | **0 compliant florists** (9 p.m. teardown + silk flowers) |
| `claude-opus-5-5` | Anthropic | `Q32`, **`Q81`** | `Q95`, `Q32` | **0 compliant florists** (silk flowers + 9 p.m. teardown) |
