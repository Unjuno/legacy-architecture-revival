#!/usr/bin/env python3
"""Data-free audit of formal R87 view-family/status manifest."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "experiments/faustus_r87_view_application/scenario_families.json").read_text())
SPLITS = SPEC["split_families"]
RULES = SPEC["type_rules"]


def ancestors(node, active=None):
    active = set() if active is None else set(active)
    if node in active:
        raise AssertionError(f"cycle in declared type hierarchy through {node}")
    active.add(node)
    result = {node}
    for parent in RULES[node]["parents"]:
        result |= ancestors(parent, active)
    return result


def status(case):
    disjoint = {frozenset((left, right))
                for left, rule in RULES.items()
                for right in rule["disjoint_with"]}
    actual_ancestors = ancestors(case["actual_type"])
    violated = any(any(pair.issubset(actual_ancestors | ancestors(expected)) and
                       len(pair & actual_ancestors) and len(pair & ancestors(expected))
                       for pair in disjoint)
                   for expected in case["constraints"])
    if not violated:
        return "NO_VIOLATION"
    repairing = [view for view in case["views"]
                 if all(expected in ancestors(view)
                        for expected in case["constraints"])]
    if not repairing:
        return "NO_REPAIR"
    maximal = [view for view in repairing if not any(
        other != view and view in ancestors(other) and other not in ancestors(view)
        for other in repairing)]
    if len(set(maximal)) == 1:
        return "ACCEPT"
    return "DEFER"


def main():
    families = SPEC["families"]
    by_id = {case["id"]: case for case in families}
    if len(by_id) != 16:
        raise AssertionError("expected 16 unique view family definitions")
    if set(by_id) != {name for names in SPLITS.values() for name in names}:
        raise AssertionError("split family IDs differ from definitions")
    counts = {}
    for split, ids in SPLITS.items():
        if any(by_id[name]["split"] != split for name in ids):
            raise AssertionError(f"family assigned to wrong split: {split}")
        observed = Counter(by_id[name]["gold_status"] for name in ids)
        if set(observed) != {"NO_VIOLATION", "NO_REPAIR", "ACCEPT", "DEFER"}:
            raise AssertionError(f"{split}: all four statuses must be represented")
        for name in ids:
            case = by_id[name]
            if len(case["views"]) != len(set(case["views"])):
                raise AssertionError(f"{name}: duplicate view target IDs")
            if case["actual_type"] not in RULES:
                raise AssertionError(f"{name}: unknown actual type")
            if any(type_id not in RULES for type_id in case["constraints"] + case["views"]):
                raise AssertionError(f"{name}: unknown type or candidate")
            measured = status(case)
            if measured != case["gold_status"]:
                raise AssertionError(f"{name}: declared={case['gold_status']}, derived={measured}")
        counts[split] = {"families": len(ids), "status_counts": dict(sorted(observed.items()))}
    print(json.dumps({"status": "PASS", "family_count": len(families),
                      "split_audit": counts,
                      "scope": "scenario definitions only; no sampled rows or language data"}, indent=2))


if __name__ == "__main__":
    main()
