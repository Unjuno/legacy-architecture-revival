#!/usr/bin/env python3
"""Registered R87 source-target view-mapping identity diagnostic attempt 003."""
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
    oracle_constraint_slots, oracle_disjoint_inherited, oracle_is_subtype,
    oracle_paths,
)


def canonical_facts(facts):
    return sorted({tuple(fact) for fact in facts})


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def mapping_id(source, target, slot):
    return f"{source}->{target}@{slot}"


def runtime_pairs(output, facts):
    return sorted({
        (row["concept"], src, dst)
        for row in output["path_pairs"]
        for src, label, dst in facts
        if label == "V" and (src, dst) in zip(row["path_b"], row["path_b"][1:])
    })


def oracle_decision_mapping(case, path_pairs):
    facts = canonical_facts(case["facts"])
    parents = {}
    for source, label, target in facts:
        if label == "D":
            parents.setdefault(source, []).append(target)
    slots = oracle_constraint_slots(facts, case["event"])
    relevant = {slot for slot in slots if (slot, "F", case["filler"]) in facts}
    actual_types = [dst for src, label, dst in facts
                    if src == case["filler"] and label == "I"]
    expected_by_slot = {
        slot: [dst for src, label, dst in facts if src == slot and label == "C"]
        for slot in relevant
    }
    if not relevant or not actual_types or any(not expected_by_slot[s] for s in relevant):
        return {"status": "INDETERMINATE", "views": []}
    disjoint = {frozenset(x) for x in case["disjoint"]}
    violating_slots = {
        slot for slot in relevant
        if any(oracle_disjoint_inherited(actual, expected, disjoint, parents)
               for actual in actual_types for expected in expected_by_slot[slot])
    }
    if not violating_slots:
        return {"status": "NO_VIOLATION", "views": []}
    eligible = {
        (slot, source, target)
        for slot, source, target in path_pairs
        if slot in violating_slots
        and all(oracle_is_subtype(target, required, parents)
                for required in expected_by_slot[slot])
    }
    if not eligible:
        return {"status": "NO_REPAIR", "views": []}

    accepted, deferred = [], []
    for slot in sorted(violating_slots):
        group = {(source, target) for s, source, target in eligible if s == slot}
        maximal = {
            (source, target) for source, target in group
            if not any(
                other_target != target
                and oracle_is_subtype(other_target, target, parents)
                and not oracle_is_subtype(target, other_target, parents)
                for _, other_target in group
            )
        }
        ids = sorted(mapping_id(source, target, slot) for source, target in maximal)
        if len(ids) == 1:
            accepted.extend(ids)
        elif ids:
            deferred.extend(ids)
    if deferred:
        return {"status": "DEFER", "views": sorted(deferred)}
    return {"status": "ACCEPT", "views": sorted(accepted)}


def case_record(name, case):
    facts = canonical_facts(case["facts"])
    normalized = dict(case)
    normalized["facts"] = facts
    oracle_pair_set = oracle_paths(facts, case["event"], case["filler"])
    expected = oracle_decision_mapping(normalized, oracle_pair_set)
    observed = run_marker_engine(case)
    runtime_pair_set = runtime_pairs(observed, facts)
    return {
        "name": name,
        "input_facts": [list(x) for x in case["facts"]],
        "canonical_facts": [list(x) for x in facts],
        "input_sha256": digest(facts),
        "oracle_pairs": [list(x) for x in sorted(oracle_pair_set)],
        "runtime_pairs": [list(x) for x in runtime_pair_set],
        "oracle_decision": expected,
        "runtime_decision": observed["decision"],
        "path_match": runtime_pair_set == sorted(oracle_pair_set),
        "decision_match": expected == observed["decision"],
    }


def main():
    one = build_case(views=[("one", "Shared", ["Good"])], violation=True)
    duplicate = dict(one)
    duplicate["facts"] = list(one["facts"]) + [
        fact for fact in one["facts"] if fact == ("Bad", "V", "Shared")
    ]

    same_target_distinct_sources = {
        "facts": [
            ("event", "I", "Frame"), ("Frame", "S", "patient"),
            ("patient", "C", "Good"), ("patient", "F", "filler"),
            ("filler", "I", "BadA"), ("filler", "I", "BadB"),
            ("BadA", "V", "Shared"), ("BadB", "V", "Shared"),
            ("Shared", "D", "Good"),
        ],
        "event": "event", "filler": "filler",
        "parents": {"Good": (), "BadA": (), "BadB": (), "Shared": ("Good",)},
        "disjoint": [("BadA", "Good"), ("BadB", "Good")],
    }
    target_specificity = build_case(views=[
        ("general", "General", ["Good"]),
        ("specific", "Specific", ["General", "Good"]),
    ], violation=True)
    target_tie = build_case(views=[
        ("left", "A", ["Good"]), ("right", "B", ["Good"]),
    ], violation=True)
    reverse = build_case(views=[("one", "Shared", ["Good"])],
                         violation=True, wrong_direction=True)
    no_violation = build_case(views=[("one", "Shared", ["Good"])],
                              violation=False)

    raw = [
        ("one_mapping", one),
        ("duplicate_identical_v_fact", duplicate),
        ("distinct_source_mappings_same_target", same_target_distinct_sources),
        ("specific_target_dominates_general", target_specificity),
        ("incomparable_target_tie", target_tie),
        ("reversed_v_negative_control", reverse),
        ("no_violation_negative_control", no_violation),
    ]
    cases = [case_record(name, case) for name, case in raw]
    map1, map2 = cases[0], cases[1]
    checks = {
        "duplicate_identical_fact_is_idempotent": (
            map1["input_sha256"] == map2["input_sha256"]
            and map1["oracle_pairs"] == map2["oracle_pairs"]
            and map1["runtime_pairs"] == map2["runtime_pairs"]
            and map1["runtime_decision"] == map2["runtime_decision"]
        ),
        "distinct_sources_same_target_defer_with_both_mappings": (
            cases[2]["runtime_decision"] == {
                "status": "DEFER",
                "views": ["BadA->Shared@patient", "BadB->Shared@patient"],
            }
        ),
        "specific_target_mapping_selected": cases[3]["runtime_decision"] == {
            "status": "ACCEPT", "views": ["Bad->Specific@patient"]
        },
        "incomparable_target_mappings_deferred": cases[4]["runtime_decision"] == {
            "status": "DEFER", "views": ["Bad->A@patient", "Bad->B@patient"]
        },
        "reversed_v_has_no_candidate_path": len(cases[5]["runtime_pairs"]) == 0,
        "no_violation_suppresses_view_application": cases[6]["runtime_decision"]["status"] == "NO_VIOLATION",
        "all_cases_match_independent_oracle": all(
            row["path_match"] and row["decision_match"] for row in cases
        ),
    }
    status = "PASS_MAPPING_IDENTITY_MECHANICS" if all(checks.values()) else "FAIL_MECHANICS"
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    report = {
        "status": status,
        "registered_case_count": 7,
        "unique_canonical_graph_count": len({row["input_sha256"] for row in cases}),
        "source_commit": commit,
        "python": sys.version,
        "platform": platform.platform(),
        "checks": checks,
        "cases": cases,
        "scope": "data-free source-target mapping identity diagnostic under amendment003 only",
    }
    out = ROOT / "results/r87_view_mapping_identity_20261210_attempt003"
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "status", "registered_case_count", "unique_canonical_graph_count",
        "checks", "source_commit", "scope"
    )}, indent=2))
    return 0 if status == "PASS_MAPPING_IDENTITY_MECHANICS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
