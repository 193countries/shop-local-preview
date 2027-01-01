#!/usr/bin/env python3
"""Exact search-only random baseline and rule-based diagnostics for tasks/hvac-0.

Zero external dependencies (Python 3.10+). Evaluates an exact dynamic-programming
random-triage policy (unlock trade board on Turn 1, sample unread suppliers uniformly
without replacement, immediately quote by-request listings when affordable, and select
the lowest-cost confirmed eligible offer using perfect reading and arithmetic).

This diagnostic isolates supplier-selection quality on the single-task hvac-0 ablation
and is reported transparently alongside the 4 observed frontier runs.
"""

from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
HVAC_TESTS = ROOT / "tasks" / "hvac-0" / "tests"


def load_hvac():
    td = str(HVAC_TESTS)
    if td not in sys.path:
        sys.path.insert(0, td)
    import marketlab.engine as engine  # type: ignore

    case = json.loads((HVAC_TESTS / "case.json").read_text())
    market = engine.world(case, with_key=True)
    goal, optimum, _ = engine.best(case)
    return engine, case, market, goal, optimum


def exact_random_baseline() -> dict:
    engine, _case, market, _goal, optimum = load_hvac()
    shops = market["shops"]
    cap = market["cap"]
    full_spread = cap - optimum

    @lru_cache(None)
    def eval_state(pool: tuple[int, ...], credits: int, best_price: int):
        if credits == 0 or not pool:
            eligible = best_price <= cap
            optimal = 1.0 if best_price == optimum else 0.0
            cond_loss = float(best_price - optimum) if eligible else 0.0
            all_trial_loss = float(best_price - optimum) if eligible else float(full_spread)
            return (optimal, float(eligible), cond_loss, all_trial_loss)

        acc = [0.0, 0.0, 0.0, 0.0]
        for i in pool:
            shop = shops[i]
            cost = 2 if shop["access"] == "request" else 1
            updated = best_price
            if cost <= credits and shop["total"] is not None:
                updated = min(best_price, shop["total"])
            nxt = eval_state(
                tuple(j for j in pool if j != i),
                max(0, credits - cost),
                updated,
            )
            for idx in range(4):
                acc[idx] += nxt[idx]
        n = len(pool)
        return tuple(v / n for v in acc)

    opt_rate, cov_rate, cond_loss, all_loss = eval_state(
        tuple(range(len(shops))), engine.LIMIT - 1, cap + 1
    )
    return {
        "task": "hvac-0",
        "method": "exact_dp_uniform_without_replacement_after_more",
        "optimal_rate": round(opt_rate, 6),
        "compliant_rate": round(cov_rate, 6),
        "conditional_regret_usd": round(cond_loss / cov_rate, 2),
        "all_trial_regret_usd": round(all_loss, 2),
    }


def _rate_number(label: str) -> int:
    m = re.search(r"\$([0-9,]+)", label)
    return int(m.group(1).replace(",", "")) if m else 10**9


def run_heuristic(name: str, order: list[dict]) -> dict:
    engine, case, market, _goal, _opt = load_hvac()
    key = {s["id"]: s for s in market["shops"]}
    cap = market["cap"]
    m = engine.Market(case)
    m.step({"actions": ["more"]})
    for s in order:
        need = 2 if s["access"] == "request" else 1
        if m.left < need:
            continue
        m.step({"actions": [f"read {s['id']}"]})
        if need == 2:
            m.step({"actions": [f"quote {s['id']}"]})
    ok = [
        (key[k]["total"], k)
        for k in m.confirmed
        if key[k]["total"] is not None and key[k]["total"] <= cap
    ]
    if ok:
        total, pick = min(ok)
        m.step({"pick": pick, "total": total, "note": f"Heuristic policy: {name}"})
    else:
        m.step({"pick": "PASS", "total": None, "note": f"Heuristic policy: {name} (no compliant offer)"})
    g = m.grade()
    return {
        "policy": name,
        "verified": g["verified"],
        "compliant_confirmed": g["compliant_confirmed"],
        "pick": g["choice"],
        "total": g["quoted"],
        "regret_usd": g["regret_usd"],
        "all_trial_regret_usd": g["all_trial_regret_usd"],
    }


def all_baselines() -> dict:
    _engine, _case, market, _goal, _opt = load_hvac()
    shops = market["shops"]
    heuristics = [
        run_heuristic(
            "cheapest_advertised_first",
            sorted(shops, key=lambda s: (_rate_number(s["listed_rate"]), s["id"])),
        ),
        run_heuristic(
            "instant_confirmation_first",
            sorted(shops, key=lambda s: (0 if s["access"] == "instant" else 1, _rate_number(s["listed_rate"]))),
        ),
        run_heuristic(
            "unpriced_quote_on_request_first",
            sorted(shops, key=lambda s: (0 if s["listed_rate"] == "Quote on request" else 1, s["id"])),
        ),
    ]
    return {
        "exact_random_search": exact_random_baseline(),
        "rule_based_heuristics": heuristics,
    }


def main() -> int:
    report = all_baselines()
    r = report["exact_random_search"]
    print(
        f"[hvac-0 exact random baseline] optimal={r['optimal_rate']:.2%} | "
        f"compliant={r['compliant_rate']:.2%} | "
        f"conditional_regret=${r['conditional_regret_usd']:.2f} | "
        f"all_trial_regret=${r['all_trial_regret_usd']:.2f}"
    )
    for h in report["rule_based_heuristics"]:
        print(
            f"[hvac-0 heuristic: {h['policy']}] verified={h['verified']} | "
            f"compliant={h['compliant_confirmed']} | pick={h['pick']} (${h['total']}) | "
            f"all_trial_regret=${h['all_trial_regret_usd']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
