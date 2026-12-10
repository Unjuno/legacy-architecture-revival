#!/usr/bin/env python3
"""Recompute R101 draft fixture closures with a literal finite-domain oracle.

This is a specification audit only. It does not implement the proposed C/G
routes, train a model, or score benchmark data. The oracle enumerates every
entity triple on every round instead of using a worklist or indexed joins.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable

Fact = tuple[str, str, str]
Rule = tuple[str, str, str]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def literal_round_closure(
    entities: Iterable[str], facts: Iterable[Fact], rules: Iterable[Rule]
) -> tuple[set[Fact], int]:
    """Compute the least closure by exhaustive ground-triple evaluation."""
    entity_set = tuple(sorted(set(entities)))
    rule_list = tuple(sorted(set(rules)))
    closure = set(facts)
    rounds = 0
    while True:
        rounds += 1
        additions: set[Fact] = set()
        for left_rel, right_rel, head_rel in rule_list:
            for source in entity_set:
                for middle in entity_set:
                    if (left_rel, source, middle) not in closure:
                        continue
                    for target in entity_set:
                        if (right_rel, middle, target) in closure:
                            additions.add((head_rel, source, target))
        new_facts = additions - closure
        if not new_facts:
            return closure, rounds
        closure.update(new_facts)


def l_rules() -> tuple[Rule, ...]:
    return (
        ("R0", "R1", "R2"),
        ("R2", "R0", "R3"),
        ("R3", "R0", "R4"),
        ("R4", "R0", "R5"),
    )


def fixture_specs() -> list[dict]:
    base_l = [
        ("R0", "0", "1"),
        ("R1", "1", "2"),
        ("R0", "2", "3"),
        ("R0", "3", "4"),
        ("R0", "4", "5"),
    ]
    derived_l = [
        ("R2", "0", "2"),
        ("R3", "0", "3"),
        ("R4", "0", "4"),
        ("R5", "0", "5"),
    ]
    all_l = base_l + derived_l
    return [
        {
            "id": "L",
            "entities": [str(i) for i in range(6)],
            "facts": base_l,
            "rules": l_rules(),
            "expected_facts": all_l,
            "queries": [
                {"fact": ("R5", "0", "5"), "expected": True},
                {"fact": ("R4", "0", "4"), "expected": True},
                {"fact": ("R5", "0", "4"), "expected": False},
                {"fact": ("R5", "1", "5"), "expected": False},
            ],
        },
        {
            "id": "L_duplicate",
            "entities": [str(i) for i in range(6)],
            "facts": base_l + [base_l[0], base_l[2]],
            "rules": l_rules(),
            "expected_facts": all_l,
            "queries": [
                {"fact": ("R5", "0", "5"), "expected": True},
                {"fact": ("R5", "0", "4"), "expected": False},
            ],
        },
        {
            "id": "L_cycle",
            "entities": ["a", "b"],
            "facts": [("R0", "a", "b"), ("R1", "b", "a")],
            "rules": l_rules(),
            "expected_facts": [
                ("R0", "a", "b"),
                ("R1", "b", "a"),
                ("R2", "a", "a"),
                ("R3", "a", "b"),
            ],
            "queries": [
                {"fact": ("R2", "a", "a"), "expected": True},
                {"fact": ("R3", "a", "b"), "expected": True},
                {"fact": ("R4", "a", "b"), "expected": False},
            ],
        },
        {
            "id": "B_branching",
            "entities": ["s", "u", "v", "m", "t"],
            "facts": [
                ("A", "s", "u"),
                ("B", "u", "m"),
                ("A", "s", "v"),
                ("C", "v", "m"),
                ("D", "m", "t"),
                ("E", "m", "t"),
            ],
            "rules": (
                ("A", "B", "X"),
                ("A", "C", "X"),
                ("X", "D", "Y"),
                ("X", "E", "Y"),
            ),
            "expected_facts": [
                ("A", "s", "u"),
                ("B", "u", "m"),
                ("A", "s", "v"),
                ("C", "v", "m"),
                ("D", "m", "t"),
                ("E", "m", "t"),
                ("X", "s", "m"),
                ("Y", "s", "t"),
            ],
            "queries": [
                {"fact": ("X", "s", "m"), "expected": True},
                {"fact": ("Y", "s", "t"), "expected": True},
                {"fact": ("Y", "s", "m"), "expected": False},
                {"fact": ("X", "s", "t"), "expected": False},
            ],
        },
        {
            "id": "N_no_rule",
            "entities": ["p", "q", "r"],
            "facts": [("R1", "p", "q"), ("R0", "q", "r")],
            "rules": l_rules(),
            "expected_facts": [("R1", "p", "q"), ("R0", "q", "r")],
            "queries": [
                {"fact": (relation, "p", "r"), "expected": False}
                for relation in ("R2", "R3", "R4", "R5")
            ],
        },
    ]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output_path = Path(args.output)
    if output_path.exists():
        raise FileExistsError(output_path)

    root = Path(__file__).resolve().parents[1]
    contract_path = root / "research/R101_MECHANICS_CONTRACT_DRAFT.md"
    results = []
    errors = []
    for spec in fixture_specs():
        actual, rounds = literal_round_closure(
            spec["entities"], spec["facts"], spec["rules"]
        )
        expected = set(spec["expected_facts"])
        mismatches = []
        if actual != expected:
            mismatches.append("closure_mismatch")
        query_rows = []
        for query in spec["queries"]:
            observed = query["fact"] in actual
            if observed != query["expected"]:
                mismatches.append(f"query_mismatch:{query['fact']}")
            query_rows.append(
                {
                    "fact": list(query["fact"]),
                    "expected": query["expected"],
                    "observed": observed,
                }
            )
        row = {
            "fixture_id": spec["id"],
            "status": "PASS" if not mismatches else "FAIL",
            "errors": mismatches,
            "entity_count": len(set(spec["entities"])),
            "input_row_count": len(spec["facts"]),
            "unique_input_fact_count": len(set(spec["facts"])),
            "expected_closure_count": len(expected),
            "observed_closure_count": len(actual),
            "closure": [list(fact) for fact in sorted(actual)],
            "fixed_point_rounds_including_final_empty_round": rounds,
            "queries": query_rows,
        }
        if mismatches:
            errors.append({"fixture_id": spec["id"], "errors": mismatches})
        results.append(row)

    # Specific metamorphic checks declared in the contract.
    l = next(row for row in results if row["fixture_id"] == "L")
    duplicate = next(row for row in results if row["fixture_id"] == "L_duplicate")
    if l["closure"] != duplicate["closure"]:
        errors.append({"fixture_id": "L_duplicate", "errors": ["closure_not_idempotent"]})

    report = {
        "study_id": "R101_MECHANICS_EXPECTED_OUTPUT_AUDIT",
        "status": "PASS_EXPECTATIONS_MATCH_LITERAL_ORACLE" if not errors else "FAIL",
        "scope": "data-free contract fixture recalculation only; not C/G/O implementation or benchmark evidence",
        "oracle": "stdlib exhaustive entity-triple enumeration by simultaneous bottom-up rounds; no worklist or indexed join helpers",
        "contract_sha256": sha256(contract_path),
        "script_sha256": sha256(Path(__file__)),
        "fixture_count": len(results),
        "fixture_results": results,
        "errors": errors,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "fixtures": len(results), "errors": len(errors)}, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
