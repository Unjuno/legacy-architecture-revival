#!/usr/bin/env python3
"""Independent data-free R87 path/decision mechanics audit.

Oracle code below directly enumerates Table-2 regex paths and does not call the
R87 DFA runner, its proposal builder, or the project marker-state functions.
No corpus rows, templates, language-model outputs, or benchmark data are used.
"""
from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r87_view_application.mechanics import (  # noqa: E402
    build_case, run_marker_engine,
)
from experiments.faustus_minimal.marker_states import (  # noqa: E402
    propagate, propose_collisions,
)


def oracle_paths(facts, event, filler):
    """Enumerate simple witnesses from the Table-2 regular expressions."""
    outgoing = {}
    for src, label, dst in facts:
        outgoing.setdefault(src, []).append((label, False, dst))
        outgoing.setdefault(dst, []).append((label, True, src))

    def step(nodes, label, inverse):
        result = []
        for path in nodes:
            for edge_label, edge_inverse, target in outgoing.get(path[-1], ()):
                if edge_label == label and edge_inverse == inverse:
                    result.append(path + (target,))
        return result

    def d_closure(seed_paths):
        found = []
        for seed in seed_paths:
            local, frontier = {seed[-1]}, [seed]
            found.append(seed)
            while frontier:
                next_paths = []
                for path in frontier:
                    for extended in step([path], "D", False):
                        if extended[-1] not in local:
                            local.add(extended[-1])
                            next_paths.append(extended)
                found.extend(next_paths)
                frontier = next_paths
        return found

    # Constraint = I D* S
    constraint = []
    for path in d_closure(step([(event,)], "I", False)):
        constraint.extend(step([path], "S", False))
    # View = I D* V D* C^-1
    views = []
    for path in d_closure(step([(filler,)], "I", False)):
        for v_path in step([path], "V", False):
            for d_path in d_closure([v_path]):
                views.extend(step([d_path], "C", True))
    pairs = set()
    for c_path in constraint:
        for v_path in views:
            if c_path[-1] == v_path[-1]:
                # Preserve this V path's exact source-target edge.
                v_edges = [(a, b) for a, label, b in facts
                           if label == "V" and (a, b) in zip(v_path, v_path[1:])]
                for edge in v_edges:
                    pairs.add((c_path[-1], edge[0], edge[1]))
    return pairs


def oracle_decision(case, candidate_pairs):
    disjoint = {frozenset(row) for row in case["disjoint"]}
    facts = case["facts"]
    parents = {}
    for src, label, dst in facts:
        if label == "D":
            parents.setdefault(src, []).append(dst)
    constraint_slots = oracle_constraint_slots(facts, case["event"])
    filler = case["filler"]
    relevant = {slot for slot in constraint_slots if (slot, "F", filler) in facts}
    actual_types = [dst for src, label, dst in facts if src == filler and label == "I"]
    expected_by_slot = {slot: [dst for src, label, dst in facts
                               if src == slot and label == "C"] for slot in relevant}
    if (not relevant or not actual_types or
            any(not expected_by_slot[slot] for slot in relevant)):
        return {"status": "INDETERMINATE", "views": []}
    violating_slots = {slot for slot in relevant
                       if any(oracle_disjoint_inherited(actual, expected, disjoint, parents)
                              for actual in actual_types
                              for expected in expected_by_slot[slot])}
    if not violating_slots:
        return {"status": "NO_VIOLATION", "views": []}
    eligible = {(slot, source, target) for slot, source, target in candidate_pairs
                if slot in violating_slots and
                all(oracle_is_subtype(target, required, parents)
                    for required in expected_by_slot[slot])}
    if not eligible:
        return {"status": "NO_REPAIR", "views": []}
    # A is strictly more specific than B iff A <: B and not B <: A.
    maximal = {(slot, source, target) for slot, source, target in eligible
               if not any(other_slot == slot and other_target != target
                          and oracle_is_subtype(other_target, target, parents)
                          and not oracle_is_subtype(target, other_target, parents)
                          for other_slot, _, other_target in eligible)}
    maximal_by_slot = {}
    for slot, _, target in maximal:
        maximal_by_slot.setdefault(slot, set()).add(target)
    if any(len(targets) > 1 for targets in maximal_by_slot.values()):
        return {"status": "DEFER",
                "views": sorted(target for targets in maximal_by_slot.values()
                                 for target in targets)}
    return {"status": "ACCEPT", "views": sorted(
        next(iter(targets)) for targets in maximal_by_slot.values())}


def oracle_disjoint_inherited(left, right, disjoint, parents):
    """Independent ancestor expansion; disjoint pairs apply to descendants."""
    def ancestors(node):
        found, todo = {node}, [node]
        while todo:
            current = todo.pop()
            for parent in parents.get(current, ()):
                if parent not in found:
                    found.add(parent)
                    todo.append(parent)
        return found
    left_ancestors, right_ancestors = ancestors(left), ancestors(right)
    return any(pair.issubset(left_ancestors | right_ancestors) and
               len(pair & left_ancestors) and len(pair & right_ancestors)
               for pair in disjoint)


def oracle_constraint_slots(facts, event):
    """Independently evaluate I D* S to recover the constrained role nodes."""
    adj = {}
    for src, label, dst in facts:
        adj.setdefault(src, []).append((label, False, dst))
        adj.setdefault(dst, []).append((label, True, src))
    start_types = [dst for label, inv, dst in adj.get(event, ())
                   if label == "I" and not inv]
    slots = set()
    for start in start_types:
        reached, todo = {start}, [start]
        while todo:
            node = todo.pop()
            for label, inverse, target in adj.get(node, ()):
                if label == "D" and not inverse and target not in reached:
                    reached.add(target)
                    todo.append(target)
        for node in reached:
            slots.update(target for label, inverse, target in adj.get(node, ())
                         if label == "S" and not inverse)
    return slots


def oracle_is_subtype(candidate, required, parents):
    """Independent recursive ancestor-set semantics for the finite D lattice."""
    def collect(node, active):
        if node in active:
            return set()
        active = active | {node}
        result = {node}
        for parent in parents.get(node, ()):
            result |= collect(parent, active)
        return result
    return required in collect(candidate, set())


def check_case(name, case):
    expected_pairs = oracle_paths(case["facts"], case["event"], case["filler"])
    observed = run_marker_engine(case)
    observed_pairs = {(p["concept"], src, dst)
                      for p in observed["path_pairs"]
                      for src, label, dst in case["facts"]
                      if label == "V" and
                      (src, dst) in zip(p["path_b"], p["path_b"][1:])}
    if expected_pairs != observed_pairs:
        raise AssertionError(f"{name}: path pair mismatch; oracle={expected_pairs}; runtime={observed_pairs}")
    expected_decision = oracle_decision(case, expected_pairs)
    if observed["decision"] != expected_decision:
        raise AssertionError(f"{name}: decision mismatch; oracle={expected_decision}; runtime={observed['decision']}")
    return {"name": name, "pair_count": len(expected_pairs),
            "decision": expected_decision}


def legacy_candidate_pair_count(case):
    """Measure the old visited-key helper without treating it as oracle."""
    graph = {}
    for src, label, dst in case["facts"]:
        graph.setdefault(src, []).append((label, False, dst))
        graph.setdefault(dst, []).append((label, True, src))
    accepted = propagate(graph, {"constraint": case["event"],
                                 "view": case["filler"]})
    pairs = [row for row in propose_collisions(accepted)
             if row["suggestion_class"] == "View Application"]
    return len(pairs)


def main():
    cases = [
        ("no_violation_with_view", build_case(views=[("v", "Repair1", ["Good"])],
                                                violation=False)),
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
        ("inherited_disjoint_bad_leaf", build_case(
            views=[("v", "Good", [])], pre_depth=2)),
    ]
    poisoned = deepcopy(cases[1][1])
    poisoned["actual_type"] = "CORRUPTED_GOLD_ACTUAL_TYPE"
    poisoned["expected_types"] = ["CORRUPTED_GOLD_EXPECTATION"]
    poisoned["expected_types_by_slot"] = {"patient": ["CORRUPTED_GOLD_EXPECTATION"]}
    poisoned["parents"] = {}
    cases.append(("gold_metadata_poisoned_no_runtime_leak", poisoned))
    missing_f = deepcopy(cases[1][1])
    missing_f["facts"] = [fact for fact in missing_f["facts"]
                           if fact != ("patient", "F", "filler")]
    cases.append(("missing_role_assignment_indeterminate", missing_f))
    missing_actual_type = deepcopy(cases[1][1])
    missing_actual_type["facts"] = [fact for fact in missing_actual_type["facts"]
                                     if fact != ("filler", "I", "Bad")]
    cases.append(("missing_actual_type_indeterminate", missing_actual_type))
    report = [check_case(name, case) for name, case in cases]
    inherited = dict(cases)["inherited_disjoint_bad_leaf"]
    if inherited["disjoint"] != [("Bad", "Good")]:
        raise AssertionError("fixture must declare disjointness only at the base type")
    if inherited["facts"][-1] == ("filler", "I", "Bad"):
        raise AssertionError("fixture must use a descendant of the disjoint base")
    collision_case = dict(dict(cases)["specificity_chain"])
    expected_collision_pairs = oracle_paths(collision_case["facts"],
                                             collision_case["event"],
                                             collision_case["filler"])
    old_count = legacy_candidate_pair_count(collision_case)
    if old_count >= len(expected_collision_pairs):
        raise AssertionError("fixture did not expose legacy candidate provenance loss")
    report.append({"name": "legacy_dfa_provenance_loss_diagnostic",
                   "oracle_pairs": len(expected_collision_pairs),
                   "legacy_dfa_pairs": old_count,
                   "interpretation": "known partial-helper under-enumeration; not an H1 result"})

    # Deliberately corrupt one claimed final label and show the independent
    # oracle rejects it; this is a verifier integrity fixture, not a corpus row.
    corrupted_case = deepcopy(cases[1][1])
    corrupted_claim = {"status": "NO_REPAIR", "views": []}
    true_pairs = oracle_paths(corrupted_case["facts"], corrupted_case["event"],
                              corrupted_case["filler"])
    if corrupted_claim == oracle_decision(corrupted_case, true_pairs):
        raise AssertionError("independent oracle accepted a corrupted decision label")
    report.append({"name": "corrupt_decision_label_rejected",
                   "status": "PASS", "claimed": corrupted_claim,
                   "oracle": oracle_decision(corrupted_case, true_pairs)})
    # Same-origin exclusion is a Table-3 collision invariant. Exercise it
    # directly with accepted halves without involving either path enumerator.
    same_origin = {"patient": [("m", "Constraint", ("e", "f", "s")),
                                ("m", "View", ("x", "t", "s"))]}
    if propose_collisions(same_origin):
        raise AssertionError("same-origin collision must be excluded")
    report.append({"name": "same_origin_collision_excluded", "pair_count": 0,
                   "decision": "NOT_APPLICABLE"})
    print(json.dumps({"status": "PASS", "cases": report,
                      "scope": "data-free typed-graph mechanics only"}, indent=2))


if __name__ == "__main__":
    main()
