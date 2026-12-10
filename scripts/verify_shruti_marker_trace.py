#!/usr/bin/env python3
"""Independent audit of the archived SHRUTI marker-frontier traces."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/shruti_cm5_marker_mechanics_20261204_r1"
MAX_DEPTH = 6
PARTITIONS = {1, 2, 4}
SEEDS = {101, 202, 303}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def unify(pattern: list[str], values: tuple[str, ...]) -> dict[str, str] | None:
    if len(pattern) != len(values):
        return None
    result: dict[str, str] = {}
    for term, value in zip(pattern, values):
        if term.startswith("?"):
            if term in result and result[term] != value:
                return None
            result[term] = value
        elif term != value:
            return None
    return result


def ground(pattern: list[str], bindings: dict[str, str]) -> tuple[str, ...]:
    return tuple(bindings[x] if x.startswith("?") else x for x in pattern)


def closure(theory: dict) -> dict[tuple[str, tuple[str, ...]], int]:
    """Forward seminaive closure; independent of the archived reverse trace."""
    facts = {(p, tuple(args)) for p, args in theory["facts"]}
    by_pred: dict[str, list[dict]] = defaultdict(list)
    for rule in theory["rules"]:
        by_pred[rule["antecedent"][0]].append(rule)
    depths = {f: 0 for f in facts}
    agenda = deque(sorted(facts))
    while agenda:
        pred, args = agenda.popleft()
        d = depths[(pred, args)]
        if d == MAX_DEPTH:
            continue
        for rule in by_pred[pred]:
            env = unify(rule["antecedent"][1], args)
            if env is None:
                continue
            out = (rule["consequent"][0], ground(rule["consequent"][1], env))
            if out not in depths:
                depths[out] = d + 1
                agenda.append(out)
    return depths


def audit_query(theory: dict, row: dict, depth_map: dict) -> list[str]:
    errors: list[str] = []
    pred, args_list = row["query"]
    args = tuple(args_list)
    phase = {e: i + 1 for i, e in enumerate(theory["entities"])}
    owners = {p: i % row["partitions"] for i, p in enumerate(sorted(
        theory["predicates"]["unary"] + theory["predicates"]["binary"]))}
    facts = {(p, tuple(a)) for p, a in theory["facts"]}
    by_conseq: dict[str, list[dict]] = defaultdict(list)
    for rule in theory["rules"]:
        by_conseq[rule["consequent"][0]].append(rule)

    # Derive the event stream independently, then compare the stored summary.
    todo = deque([(pred, args, 0, tuple(phase[x] for x in args))])
    best: dict[tuple[str, tuple[str, ...]], int] = {}
    expanded = messages = pruned = 0
    answer_depth = None
    expected_trace: list[dict] = []
    while todo:
        current_pred, current_args, depth, markers = todo.popleft()
        key = (current_pred, current_args)
        budget = MAX_DEPTH - depth
        if best.get(key, -1) >= budget:
            pruned += 1
            continue
        best[key] = budget
        expanded += 1
        if key in facts:
            answer_depth = depth
            break
        if depth >= MAX_DEPTH:
            continue
        for rule in by_conseq[current_pred]:
            env = unify(rule["consequent"][1], current_args)
            if env is None:
                continue
            ant_pred = rule["antecedent"][0]
            ant_args = ground(rule["antecedent"][1], env)
            ant_markers = tuple(phase[x] for x in ant_args)
            expected_trace.append({"rule_id": rule["id"],
                                   "from_partition": owners[current_pred],
                                   "to_partition": owners[ant_pred],
                                   "marker_phases": list(ant_markers),
                                   "depth": depth + 1})
            messages += 1
            todo.append((ant_pred, ant_args, depth + 1, ant_markers))
    if expected_trace != row["message_trace"]:
        errors.append("message_trace_mismatch")
    if (expanded, messages, pruned) != (row["states_expanded"], row["messages"], row["duplicates_suppressed"]):
        errors.append("event_count_mismatch")
    if len(best) != expanded:
        errors.append("expansion_invariant_violation")
    if (answer_depth is not None) != row["prediction"] or answer_depth != row["answer_depth"]:
        errors.append("answer_witness_mismatch")
    oracle_depth = depth_map.get((pred, args))
    if oracle_depth != row["oracle_min_depth"]:
        errors.append("oracle_depth_mismatch")
    if (oracle_depth is not None) != row["expected"] or row["expected"] != row["prediction"]:
        errors.append("oracle_parity_mismatch")
    if not all(markers_valid(m, phase) for m in row["message_trace"]):
        errors.append("invalid_phase_marker")
    return errors


def markers_valid(event: dict, phase: dict[str, int]) -> bool:
    return all(v in phase.values() for v in event["marker_phases"])


def main() -> int:
    theory_data = json.loads((ARCHIVE / "theories.json").read_text())
    rows = [json.loads(line) for line in (ARCHIVE / "query_results.jsonl").read_text().splitlines()]
    checks = {}
    for line in (ARCHIVE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        observed = sha256(ARCHIVE / name)
        checks[name] = expected == observed
    theories = {t["seed"]: t for t in theory_data}
    closures = {seed: closure(theory) for seed, theory in theories.items()}
    errors = []
    counts = defaultdict(int)
    seen = set()
    for row in rows:
        key = (row["seed"], row["partitions"], row["query_id"])
        if key in seen:
            errors.append((key, ["duplicate_record_key"]))
        seen.add(key)
        counts[row["partitions"]] += 1
        e = audit_query(theories[row["seed"]], row, closures[row["seed"]])
        if e:
            errors.append((key, e))
    expected_count = len(SEEDS) * len(PARTITIONS) * 1088
    passed = not errors and all(checks.values()) and len(rows) == expected_count and set(theories) == SEEDS
    result = {"status": "TRACE_AUDIT_PASS" if passed else "TRACE_AUDIT_FAIL",
              "rows": len(rows), "expected_rows": expected_count,
              "rows_by_partition": dict(sorted(counts.items())),
              "distinct_record_keys": len(seen), "checksum_checks": checks,
              "failure_count": len(errors), "first_failures": errors[:20],
              "python": platform.python_version(), "platform": platform.platform(),
              "verifier": str(Path(__file__).relative_to(ROOT))}
    print(json.dumps(result, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
