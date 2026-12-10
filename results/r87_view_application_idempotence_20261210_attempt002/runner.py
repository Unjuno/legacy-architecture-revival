#!/usr/bin/env python3
"""Registered R87 duplicate-edge/view-identity diagnostic attempt 002."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r87_view_application.mechanics import (  # noqa: E402
    build_case, run_marker_engine,
)
from scripts.verify_r87_view_application_mechanics import (  # noqa: E402
    oracle_decision, oracle_paths,
)


def canonical_facts(facts):
    return sorted({tuple(fact) for fact in facts})


def stable_hash(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def path_pairs_from_runtime(output, facts):
    return sorted({
        (row["concept"], src, dst)
        for row in output["path_pairs"]
        for src, label, dst in facts
        if label == "V" and (src, dst) in zip(row["path_b"], row["path_b"][1:])
    })


def path_pairs_from_oracle(case):
    return sorted(oracle_paths(case["facts"], case["event"], case["filler"]))


def audit_case(name, case):
    facts = canonical_facts(case["facts"])
    normalized = dict(case)
    normalized["facts"] = facts
    raw_paths = path_pairs_from_oracle(normalized)
    expected = oracle_decision(normalized, set(map(tuple, raw_paths)))
    observed = run_marker_engine(case)
    runtime_paths = path_pairs_from_runtime(observed, facts)
    return {
        "name": name,
        "input_fact_count": len(case["facts"]),
        "canonical_fact_count": len(facts),
        "canonical_graph_sha256": stable_hash(facts),
        "oracle_path_pairs": [list(x) for x in raw_paths],
        "runtime_path_pairs": [list(x) for x in runtime_paths],
        "oracle_decision": expected,
        "runtime_decision": observed["decision"],
        "path_match": runtime_paths == raw_paths,
        "decision_match": observed["decision"] == expected,
    }


def main():
    single = build_case(views=[("single", "Shared", ["Good"])], violation=True)
    repeated = dict(single)
    repeated["facts"] = list(single["facts"]) + [
        fact for fact in single["facts"] if fact == ("Bad", "V", "Shared")
    ]
    distinct_sources = {
        "facts": [
            ("event", "I", "Frame"),
            ("Frame", "S", "patient"),
            ("patient", "C", "Good"),
            ("patient", "F", "filler"),
            ("filler", "I", "BadLeaf"),
            ("BadLeaf", "D", "Bad"),
            ("BadLeaf", "V", "Shared"),
            ("Bad", "V", "Shared"),
            ("Shared", "D", "Good"),
        ],
        "event": "event",
        "filler": "filler",
        "actual_type": "BadLeaf",
        "expected_types": ["Good"],
        "expected_types_by_slot": {"patient": ["Good"]},
        "parents": {"Good": (), "Bad": (), "BadLeaf": ("Bad",), "Shared": ("Good",)},
        "disjoint": [("Bad", "Good")],
    }
    reversed_v = build_case(views=[("single", "Shared", ["Good"])],
                            violation=True, wrong_direction=True)
    no_violation = build_case(views=[("single", "Shared", ["Good"])],
                              violation=False)
    cases = [
        audit_case("one_view_fact", single),
        audit_case("duplicate_view_fact", repeated),
        audit_case("distinct_v_sources_same_target", distinct_sources),
        audit_case("reversed_v_negative_control", reversed_v),
        audit_case("no_violation_negative_control", no_violation),
    ]
    duplicate_invariant = (
        cases[0]["canonical_graph_sha256"] == cases[1]["canonical_graph_sha256"]
        and cases[0]["oracle_path_pairs"] == cases[1]["oracle_path_pairs"]
        and cases[0]["runtime_path_pairs"] == cases[1]["runtime_path_pairs"]
        and cases[0]["runtime_decision"] == cases[1]["runtime_decision"]
    )
    multi_paths_retained = (
        len(cases[2]["oracle_path_pairs"]) == 2
        and cases[2]["runtime_path_pairs"] == cases[2]["oracle_path_pairs"]
    )
    single_target_accept = cases[2]["runtime_decision"] == {
        "status": "ACCEPT", "views": ["Shared"]
    }
    reversed_rejected = len(cases[3]["runtime_path_pairs"]) == 0
    no_violation_correct = cases[4]["runtime_decision"]["status"] == "NO_VIOLATION"
    all_case_parity = all(row["path_match"] and row["decision_match"] for row in cases)
    checks = {
        "duplicate_fact_invariant": duplicate_invariant,
        "both_distinct_source_path_witnesses_retained": multi_paths_retained,
        "target_level_view_accepted_once": single_target_accept,
        "reversed_v_produces_no_path": reversed_rejected,
        "no_violation_control": no_violation_correct,
        "all_path_and_decision_parity": all_case_parity,
    }
    status = "PASS_IDEMPOTENT_VIEW_IDENTITY" if all(checks.values()) else "FAIL_MECHANICS"
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    report = {
        "status": status,
        "registered_case_count": 5,
        "unique_canonical_graph_count": len({row["canonical_graph_sha256"] for row in cases}),
        "source_commit": commit,
        "python": sys.version,
        "platform": platform.platform(),
        "checks": checks,
        "cases": cases,
        "scope": "data-free R87 graph-set and target-level view identity diagnostic only",
    }
    out = ROOT / "results/r87_view_application_idempotence_20261210_attempt002"
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "status", "registered_case_count", "unique_canonical_graph_count",
        "checks", "source_commit", "scope"
    )}, indent=2))
    return 0 if status == "PASS_IDEMPOTENT_VIEW_IDENTITY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
