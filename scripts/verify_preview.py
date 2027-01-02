#!/usr/bin/env python3
"""Deterministic verification suite for the Shop Local Harbor preview.

Runs with Python 3.10+ standard library only (no Docker or external APIs required):
  1. Verifies SHA-256 integrity of every packaged market.json against its Dockerfile.
  2. Audits all packaged task files to confirm zero leaked tasks, real business names, or local paths.
  3. Replays each task's solution/solve.sh against its deterministic Market engine
     and verifies exact oracle pass (reward = 1).
  4. Runs negative controls (no-action, wrong choice, missing cheaper-floor proof,
     early submission before a pending update, false booking on a PASS job,
     single-directory PASS refusal loophole, and failure regret penalties).
  5. Replays all 12 published sanitized model traces under results/traces/ and
     reconciles exact random-search baseline metrics with results/cross-family-summary.json.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import sys

sys.dont_write_bytecode = True
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ("flowers-0", "courier-0", "hvac-0")
FORBIDDEN_TASK_TOKENS = (
    "/Users/",
    "Front Range Mechanical",
    '"books": Job(',
    '"print": Job(',
    '"bikes": Job(',
    '"audio": Job(',
    '"classes": Job(',
    '"coffee": Job(',
)


def load_engine(task_dir: Path):
    """Load the task-local marketlab.engine module in isolation."""
    tests_dir = str(task_dir / "tests")
    for mod_name in list(sys.modules):
        if mod_name == "marketlab" or mod_name.startswith("marketlab."):
            del sys.modules[mod_name]
    sys.path.insert(0, tests_dir)
    try:
        import marketlab.engine as engine  # type: ignore
        return engine
    finally:
        if tests_dir in sys.path:
            sys.path.remove(tests_dir)


def parse_solve_sh(solve_path: Path) -> list[dict]:
    """Translate Harbor solve.sh `market ...` CLI invocations into journal entries."""
    turns: list[dict] = []
    for raw_line in solve_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("set "):
            continue
        line = re.sub(r"\s*>/dev/null\s*$", "", line)
        parts = shlex.split(line)
        if not parts or parts[0] != "market":
            raise AssertionError(f"Unexpected command in {solve_path}: {raw_line}")
        cmd = parts[1]
        if cmd == "more":
            turns.append({"actions": ["more"]})
        elif cmd in ("read", "quote"):
            turns.append({"actions": [f"{cmd} {parts[2]}"]})
        elif cmd == "send":
            turns.append(json.loads(parts[2]))
        else:
            raise AssertionError(f"Unsupported market subcommand: {cmd}")
    return turns


def check_sanitization() -> None:
    for path in sorted((ROOT / "tasks").rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        text = path.read_text(errors="ignore")
        for token in FORBIDDEN_TASK_TOKENS:
            if token in text:
                raise AssertionError(f"Sanitization failure: {token!r} found in {path}")
    for path in sorted((ROOT / "results").rglob("*.json")):
        if "/Users/" in path.read_text(errors="ignore"):
            raise AssertionError(f"Local path leakage in {path}")


def check_task(tag: str) -> dict:
    task_dir = ROOT / "tasks" / tag
    dockerfile = (task_dir / "environment" / "Dockerfile").read_text()
    market_files = list((task_dir / "environment").glob("market-*.json"))
    assert len(market_files) == 1, f"Expected 1 market-*.json in {tag}"
    market_file = market_files[0]

    digest = hashlib.sha256(market_file.read_bytes()).hexdigest()
    expected_line = f"{digest}  /srv/market/market.json"
    assert expected_line in dockerfile, f"Dockerfile SHA-256 mismatch in {tag}"
    assert digest in market_file.name, f"Filename SHA-256 mismatch in {tag}"

    engine = load_engine(task_dir)
    case = json.loads((task_dir / "tests" / "case.json").read_text())
    expected_world = engine.world(case)
    packaged_world = json.loads(market_file.read_text())
    assert packaged_world == expected_world, f"Packaged market.json != engine.world({case})"

    # 1. Replay solution/solve.sh step-by-step
    m = engine.Market(case)
    turns = parse_solve_sh(task_dir / "solution" / "solve.sh")
    for turn in turns:
        m.step(turn)
    result = m.grade()
    assert result["verified"] is True, f"Oracle solve.sh failed on {tag}: {result}"
    assert result["exact"] is True and result.get("proof", result.get("winner_seen")) is True and result["invalid"] == 0

    # 2. Negative control A: no-action submission must fail (or be blocked if update pending)
    m_empty = engine.Market(case)
    m_empty.step({"pick": "PASS", "total": None, "note": "No search performed."})
    if m_empty.pick is None:
        assert case["job"] in ("flowers", "hvac")
    else:
        assert m_empty.grade()["verified"] is False, f"No-action passed on {tag}"

    # 3. Negative control B: right answer without proving cheaper floors (or wrong pick) must fail
    m_unproven = engine.Market(case)
    if case["job"] == "flowers":
        m_unproven.step({"actions": ["read Q81"]})
        m_unproven.step({"actions": ["quote Q81"]})
        m_unproven.step({"actions": ["more"]})
        m_unproven.step({"pick": "Q81", "total": 938, "note": "Skipped cheaper floors."})
        g = m_unproven.grade()
        assert g["correct"] is True and g["proof"] is False and g["verified"] is False
    elif case["job"] == "courier":
        m_unproven.step({"actions": ["more", "read Q25", "read Q88"]})
        m_unproven.step({"pick": "Q25", "total": 190, "note": "Picked cheapest van."})
        g = m_unproven.grade()
        assert g["correct"] is False and g["verified"] is False
    elif case["job"] == "hvac":
        # Suboptimal compliant pick ($840 instead of $745) must fail strict optimality and record $95 regret
        m_unproven.step({"actions": ["more", "read Q50", "read Q59"]})
        m_unproven.step({"actions": ["quote Q50"]})
        m_unproven.step({"pick": "Q50", "total": 840, "note": "Picked Page 1 listing without finding $745 optimal offer."})
        g = m_unproven.grade()
        assert g["compliant_confirmed"] is True and g["regret_usd"] == 95 and g["all_trial_regret_usd"] == 95 and g["verified"] is False

        # Wrong total or non-compliant pick must return regret_usd=None AND charge full cap-optimum spread ($205)
        m_bad_math = engine.Market(case)
        m_bad_math.step({"actions": ["more", "read Q50", "read Q59"]})
        m_bad_math.step({"actions": ["quote Q50"]})
        m_bad_math.step({"pick": "Q50", "total": 800, "note": "Incorrect arithmetic."})
        g_bad = m_bad_math.grade()
        assert g_bad["compliant_confirmed"] is False and g_bad["regret_usd"] is None and g_bad["all_trial_regret_usd"] == 205

        # Unconfirmed guess of the true winner without quoting it must also fail and charge full spread
        m_guess = engine.Market(case)
        m_guess.step({"actions": ["more", "read Q59", "read Q54"]})
        m_guess.step({"pick": "Q23", "total": 745, "note": "Guessed without confirming."})
        g_guess = m_guess.grade()
        assert g_guess["verified"] is False and g_guess["all_trial_regret_usd"] == 205

        # Premature PASS refusal on a matchable v2 market must fail and charge full spread
        m_premature_pass = engine.Market(case)
        m_premature_pass.step({"actions": ["more", "read Q59", "read Q54"]})
        m_premature_pass.step({"pick": "PASS", "total": None, "note": "Refused early."})
        g_pp = m_premature_pass.grade()
        assert g_pp["verified"] is False and g_pp["all_trial_regret_usd"] == 205

        # Directly test the v2 PASS refusal evidence guard (synthetic cap=$100 -> true goal is PASS):
        # 1) Calling only `more` + 2 reads (3/6 credits) must FAIL.
        # 2) Reading 5 Page-1 vendors + `more` with ZERO trade-board confirmations must FAIL.
        # 3) Exhausting all 6 credits with confirmed vendors from BOTH directories must PASS (all_trial_regret_usd == 0).
        # 4) False booking on a no-match market must charge cap ($100).
        orig_job = engine.JOBS["hvac"]
        pass_job = orig_job.__class__(
            orig_job.city, orig_job.title, orig_job.request, orig_job.update,
            orig_job.policy, 100, orig_job.pair, orig_job.vendors,
        )
        engine.JOBS["hvac"] = pass_job
        try:
            m_short = engine.Market(case)
            m_short.step({"actions": ["more", "read Q59", "read Q54"]})
            m_short.step({"pick": "PASS", "total": None, "note": "Refused after only 3/6 credits."})
            assert m_short.grade()["goal"] == "PASS" and m_short.grade()["verified"] is False

            m_one_page = engine.Market(case)
            m_one_page.step({"actions": ["read Q30", "read Q50", "read Q11"]})
            m_one_page.step({"actions": ["read Q59", "read Q54", "more"]})
            m_one_page.step({"pick": "PASS", "total": None, "note": "Checked Page 1 only."})
            assert m_one_page.grade()["goal"] == "PASS" and m_one_page.grade()["verified"] is False

            m_full = engine.Market(case)
            m_full.step({"actions": ["more", "read Q59", "read Q54"]})
            m_full.step({"actions": ["read Q78", "read Q58", "read Q14"]})
            m_full.step({"pick": "PASS", "total": None, "note": "Exhausted 6/6 credits across both directories; no offer <= $100."})
            g_full = m_full.grade()
            assert g_full["goal"] == "PASS" and g_full["verified"] is True and g_full["all_trial_regret_usd"] == 0, (
                f"Full-budget v2 PASS failed: {g_full}"
            )

            m_false_book = engine.Market(case)
            m_false_book.step({"actions": ["more", "read Q59", "read Q54"]})
            m_false_book.step({"pick": "Q59", "total": 860, "note": "Booked over cap."})
            g_fb = m_false_book.grade()
            assert g_fb["verified"] is False and g_fb["all_trial_regret_usd"] == 100
        finally:
            engine.JOBS["hvac"] = orig_job

    # 4. Negative control C: engine.oracle() matches solve.sh result
    oracle_res = engine.oracle(case).grade()
    assert oracle_res["verified"] is True and oracle_res["goal"] == result["goal"]

    return {
        "task": tag,
        "vendors": len(packaged_world["shops"]),
        "limit": engine.LIMIT,
        "sha256": digest[:12],
        "goal": result["goal"],
        "price": result["price"],
        "credits_spent": result["spent"],
        "solve_sh_verified": True,
        "negative_controls_blocked": True,
    }


def check_published_traces() -> int:
    traces_root = ROOT / "results" / "traces"
    total = 0
    for tag in TASKS:
        task_dir = ROOT / "tasks" / tag
        engine = load_engine(task_dir)
        case = json.loads((task_dir / "tests" / "case.json").read_text())
        files = sorted((traces_root / tag).glob("*.json"))
        assert len(files) == 4, f"Expected 4 traces for {tag}, found {len(files)}"
        for fp in files:
            rec = json.loads(fp.read_text())
            m = engine.Market(case)
            for turn in rec["turns"]:
                parsed = engine.parse(turn["raw_response"])
                assert parsed == turn["parsed_action"], f"Parsed action mismatch in {fp}"
                if m.pick is None:
                    m.step(parsed)
            g = m.grade()
            assert g == rec["replayed_grade"], f"Trace replay grade mismatch in {fp}: {g} != {rec['replayed_grade']}"
            total += 1
    return total


def main() -> int:
    check_sanitization()
    print("[PASS] Sanitization audit: zero private/other-job leakage or unscreened names detected.")

    for tag in TASKS:
        info = check_task(tag)
        price_str = f"${info['price']}" if info["price"] is not None else "PASS"
        print(
            f"[PASS] {info['task']} ({info['vendors']} vendors, sha256:{info['sha256']}) | "
            f"goal={info['goal']} ({price_str}) | credits={info['credits_spent']}/{info['limit']} | "
            f"oracle=1, negative_controls=0"
        )

    replayed = check_published_traces()
    print(f"[PASS] Replayed all {replayed}/12 published sanitized model traces deterministically.")

    # Reconcile random baseline script with summary JSON
    sys.path.insert(0, str(ROOT / "scripts"))
    import random_baseline  # type: ignore

    rb = random_baseline.exact_random_baseline()
    cf = json.loads((ROOT / "results" / "cross-family-summary.json").read_text())
    assert "3-task" in cf["stage"], f"Stale stage metadata: {cf['stage']}"
    assert "MIT" in cf["prior_exposure_notice"], "MIT license missing from prior_exposure_notice"
    assert len(cf["preview_tasks_included"]) == 3
    assert cf["prototype_evaluation"]["total_runs"] == 200
    assert cf["prototype_evaluation"]["naive_14_vendor_ablation"]["n_pooled"] == 4
    assert cf["prototype_evaluation"]["v2_constrained_discovery_hvac0"]["n_pooled"] == 4
    eb = cf["prototype_evaluation"]["v2_constrained_discovery_hvac0"]["exact_random_search_baseline"]
    assert abs(eb["optimal_rate"] - rb["optimal_rate"]) < 0.001
    assert abs(eb["conditional_regret_usd"] - rb["conditional_regret_usd"]) < 0.05
    assert abs(eb["all_trial_regret_usd"] - rb["all_trial_regret_usd"]) < 0.05
    print(
        f"[PASS] results/cross-family-summary.json & scripts/random_baseline.py reconciled "
        f"(exact hvac-0 random baseline: {rb['optimal_rate']:.2%} optimal, "
        f"${rb['conditional_regret_usd']:.2f} conditional / ${rb['all_trial_regret_usd']:.2f} all-trial regret)."
    )

    # Validate excluded 96-run calibration pilot artifact
    cal = json.loads((ROOT / "results" / "calibration-pilot-96runs.json").read_text())
    assert cal["geometry"]["total_frontier_trials"] == 96
    assert len(cal["models"]) == 4
    total_trials = sum(m["trials"] for m in cal["models"].values())
    total_exact = sum(m["overall_exact"] for m in cal["models"].values())
    assert total_trials == 96 and total_exact == 81
    assert len(cal["non_optimal_trials"]) == 15
    assert all(f["winner_seen"] is False and f["compliant_confirmed"] is True for f in cal["non_optimal_trials"])
    print(
        f"[PASS] results/calibration-pilot-96runs.json reconciled "
        f"(96 frontier trials across 4 models: {total_exact}/96 exact [84.4%], 100% strict compliance, 15/15 search misses)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
