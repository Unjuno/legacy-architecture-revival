#!/usr/bin/env python3
"""Current-contract R87 regression using direct regex-path enumeration.

This is the source-target-slot output-contract successor to the archived
target-only verifier. Its path oracle enumerates Table-2 regexes directly and
does not call the candidate runner's DFA or agenda adapter.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r87_view_application.mechanics import (  # noqa: E402
    build_case, run_marker_engine,
)
from scripts.verify_r87_view_application_mechanics import (  # noqa: E402
    legacy_candidate_pair_count, oracle_constraint_slots, oracle_disjoint_inherited,
    oracle_is_subtype, oracle_paths,
)


def canonical_facts(facts):
    return sorted({tuple(row) for row in facts})


def mapping_id(slot, source, target):
    return f"{source}->{target}@{slot}"


def decision_oracle(case, candidate_pairs):
    facts = canonical_facts(case["facts"])
    parents = {}
    for source, label, target in facts:
        if label == "D":
            parents.setdefault(source, []).append(target)
    slots = oracle_constraint_slots(facts, case["event"])
    relevant = {slot for slot in slots if (slot, "F", case["filler"]) in facts}
    actual = [dst for src, label, dst in facts
              if src == case["filler"] and label == "I"]
    required = {slot: [dst for src, label, dst in facts
                       if src == slot and label == "C"] for slot in relevant}
    if not relevant or not actual or any(not required[s] for s in relevant):
        return {"status": "INDETERMINATE", "views": []}
    disjoint = {frozenset(row) for row in case["disjoint"]}
    violating = {slot for slot in relevant
                 if any(oracle_disjoint_inherited(a, e, disjoint, parents)
                        for a in actual for e in required[slot])}
    if not violating:
        return {"status": "NO_VIOLATION", "views": []}
    eligible = {(slot, src, dst) for slot, src, dst in candidate_pairs
                if slot in violating and
                all(oracle_is_subtype(dst, req, parents) for req in required[slot])}
    if not eligible:
        return {"status": "NO_REPAIR", "views": []}

    accepted, deferred = [], []
    for slot in sorted(violating):
        group = {(src, dst) for s, src, dst in eligible if s == slot}
        maximal = {(src, dst) for src, dst in group if not any(
            other_dst != dst and
            oracle_is_subtype(other_dst, dst, parents) and
            not oracle_is_subtype(dst, other_dst, parents)
            for _, other_dst in group)}
        ids = sorted(mapping_id(slot, src, dst) for src, dst in maximal)
        if len(ids) == 1:
            accepted.extend(ids)
        elif ids:
            deferred.extend(ids)
    if deferred:
        return {"status": "DEFER", "views": sorted(deferred)}
    return {"status": "ACCEPT", "views": sorted(accepted)}


def check_case(name, case):
    facts = canonical_facts(case["facts"])
    expected_pairs = oracle_paths(facts, case["event"], case["filler"])
    observed = run_marker_engine(case)
    observed_pairs = {(row["concept"], src, dst)
                      for row in observed["path_pairs"]
                      for src, label, dst in facts if label == "V" and
                      (src, dst) in zip(row["path_b"], row["path_b"][1:])}
    if expected_pairs != observed_pairs:
        raise AssertionError(f"{name}: path mismatch; oracle={expected_pairs}; runtime={observed_pairs}")
    expected_decision = decision_oracle(case, expected_pairs)
    if expected_decision != observed["decision"]:
        raise AssertionError(f"{name}: decision mismatch; oracle={expected_decision}; runtime={observed['decision']}")
    return {"name": name, "oracle_pairs": [list(x) for x in sorted(expected_pairs)],
            "decision": expected_decision, "status": "PASS"}


def cases():
    rows = [
        ("no_violation_with_view", build_case(views=[("v", "Repair1", ["Good"])], violation=False)),
        ("one_repair", build_case(views=[("v", "Repair1", ["Good"])])),
        ("no_repair_path_valid_alternate_c", build_case(
            views=[("v", "OtherTarget", ["OtherExpected"], "OtherExpected")])),
        ("repair_plus_nonrepair", build_case(views=[
            ("repair", "Both", ["Good"], "Good", ["OtherExpected"]),
            ("nonrepair", "OtherTarget", ["OtherExpected"], "OtherExpected")])),
        ("specificity_chain", build_case(views=[("general", "Repair1", ["Good"]),
                                                  ("specific", "Repair2", ["Repair1", "Good"])])),
        ("incomparable_tie", build_case(views=[("left", "A", ["Good"]),
                                                 ("right", "B", ["Good"])])),
        ("d_star_depth_0", build_case(views=[("v", "Good", [])], pre_depth=0)),
        ("d_star_depth_1", build_case(views=[("v", "Good", [])], pre_depth=1)),
        ("d_star_depth_2", build_case(views=[("v", "Good", [])], pre_depth=2)),
        ("d_star_depth_3_cycle_and_deadend", build_case(views=[("v", "Good", [])],
                                                           pre_depth=3, add_d_cycle=True,
                                                           add_deadend=True)),
        ("wrong_direction_v", build_case(views=[("v", "Repair1", ["Good"])],
                                            wrong_direction=True)),
        ("inherited_disjoint_bad_leaf", build_case(views=[("v", "Good", [])], pre_depth=2)),
    ]
    poisoned = deepcopy(rows[1][1])
    poisoned.update(actual_type="CORRUPTED", expected_types=["CORRUPTED"],
                    expected_types_by_slot={"patient": ["CORRUPTED"]}, parents={})
    rows.append(("gold_metadata_poisoned_no_runtime_leak", poisoned))
    missing_f = deepcopy(rows[1][1])
    missing_f["facts"] = [f for f in missing_f["facts"] if f != ("patient", "F", "filler")]
    rows.append(("missing_role_assignment_indeterminate", missing_f))
    missing_type = deepcopy(rows[1][1])
    missing_type["facts"] = [f for f in missing_type["facts"] if f != ("filler", "I", "Bad")]
    rows.append(("missing_actual_type_indeterminate", missing_type))
    return rows


def main():
    report = [check_case(name, case) for name, case in cases()]
    if dict(cases())["inherited_disjoint_bad_leaf"]["disjoint"] != [("Bad", "Good")]:
        raise AssertionError("inherited-disjoint fixture declaration changed")
    specificity = dict(cases())["specificity_chain"]
    oracle_pair_set = oracle_paths(canonical_facts(specificity["facts"]),
                                   specificity["event"], specificity["filler"])
    old_count = legacy_candidate_pair_count(specificity)
    if old_count >= len(oracle_pair_set):
        raise AssertionError("fixture no longer exposes legacy DFA provenance loss")
    report.append({"name": "legacy_dfa_provenance_loss_diagnostic",
                   "oracle_pairs": len(oracle_pair_set), "legacy_dfa_pairs": old_count,
                   "status": "PASS_DIAGNOSTIC"})
    corrupted = {"status": "NO_REPAIR", "views": []}
    one_repair = dict(cases())["one_repair"]
    true = decision_oracle(one_repair, oracle_paths(canonical_facts(one_repair["facts"]),
                                                     one_repair["event"], one_repair["filler"]))
    if corrupted == true:
        raise AssertionError("oracle accepted corrupted decision fixture")
    report.append({"name": "corrupt_decision_label_rejected", "status": "PASS"})
    result = {"status": "PASS_CURRENT_CONTRACT", "registered_case_count": len(cases()),
              "diagnostic_count": 2, "source_commit": subprocess.check_output(
                  ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "python": sys.version, "platform": platform.platform(),
              "checks": report,
              "scope": "data-free typed-graph mechanics and output contract only"}
    out = ROOT / "results/r87_view_mapping_identity_20261210_attempt004"
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "registered_case_count",
                                             "diagnostic_count", "source_commit", "scope")}, indent=2))


if __name__ == "__main__":
    main()
