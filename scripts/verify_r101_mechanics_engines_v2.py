#!/usr/bin/env python3
"""Verify R101 C/G/O mechanics on frozen fixtures and a tiny exhaustive domain."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/r101_mechanics"))
sys.path.insert(0, str(ROOT / "scripts"))

from audit_r101_mechanics_contract import fixture_specs, literal_round_closure  # noqa: E402
import bfs  # noqa: E402
import oracle  # noqa: E402
import worklist  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_acyclic(relations: tuple[str, ...], rules: tuple[tuple[str, str, str], ...]) -> bool:
    outgoing = {relation: set() for relation in relations}
    for left, right, head in rules:
        outgoing[left].add(head)
        outgoing[right].add(head)
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return False
        if node in visited:
            return True
        visiting.add(node)
        for child in outgoing[node]:
            if not visit(child):
                return False
        visiting.remove(node)
        visited.add(node)
        return True

    return all(visit(relation) for relation in relations)


def check_ground_queries(entities, relations, closure, rules, facts):
    mismatches = []
    count = 0
    for relation in relations:
        for source in entities:
            for target in entities:
                goal = (relation, source, target)
                observed, _ = bfs.query(entities, facts, rules, goal)
                expected = goal in closure
                count += 1
                if observed != expected:
                    mismatches.append(
                        {"goal": goal, "expected": expected, "observed": observed}
                    )
    return count, mismatches


def verify_fixtures():
    rows = []
    errors = []
    explicit_query_count = 0
    all_ground_query_count = 0
    for spec in fixture_specs():
        entities = tuple(spec["entities"])
        facts = tuple(tuple(fact) for fact in spec["facts"])
        rules = tuple(tuple(rule) for rule in spec["rules"])
        expected = set(tuple(fact) for fact in spec["expected_facts"])
        ref_closure, ref_rounds = literal_round_closure(entities, facts, rules)
        c_closure, c_stats = worklist.closure(entities, facts, rules)
        o_closure, o_stats = oracle.closure(entities, facts, rules)
        local_errors = []
        for name, closure in (("C", c_closure), ("O", o_closure), ("literal", ref_closure)):
            if closure != expected:
                local_errors.append(f"{name}_expected_closure_mismatch")
        if c_closure != o_closure or c_closure != ref_closure:
            local_errors.append("C_O_literal_closure_disagreement")

        explicit_rows = []
        for query_spec in spec["queries"]:
            goal = tuple(query_spec["fact"])
            expected_answer = query_spec["expected"]
            c_answer = goal in c_closure
            o_answer = goal in o_closure
            g_answer, g_stats = bfs.query(entities, facts, rules, goal)
            ref_answer = goal in ref_closure
            explicit_query_count += 1
            if not (c_answer == o_answer == g_answer == ref_answer == expected_answer):
                local_errors.append(f"explicit_query_mismatch:{goal}")
            explicit_rows.append(
                {
                    "goal": list(goal),
                    "expected": expected_answer,
                    "C": c_answer,
                    "G": g_answer,
                    "O": o_answer,
                    "G_states_expanded": g_stats["states_expanded"],
                }
            )

        relation_set = sorted(
            {fact[0] for fact in facts}
            | {symbol for rule in rules for symbol in rule}
        )
        all_q_count, g_errors = check_ground_queries(
            entities, relation_set, o_closure, rules, facts
        )
        all_ground_query_count += all_q_count
        if g_errors:
            local_errors.append("all_ground_G_query_mismatch")

        # The same set must be invariant to row order; duplicate rows must not
        # change the closure. These checks are performed on all routes.
        reverse_c, _ = worklist.closure(entities, reversed(facts), rules)
        reverse_o, _ = oracle.closure(entities, reversed(facts), rules)
        if reverse_c != c_closure or reverse_o != o_closure:
            local_errors.append("input_order_invariance_failure")
        duplicate_rows = facts + facts[:1]
        duplicate_c, _ = worklist.closure(entities, duplicate_rows, rules)
        duplicate_o, _ = oracle.closure(entities, duplicate_rows, rules)
        if duplicate_c != c_closure or duplicate_o != o_closure:
            local_errors.append("duplicate_input_idempotence_failure")

        row = {
            "fixture_id": spec["id"],
            "status": "PASS" if not local_errors else "FAIL",
            "errors": local_errors,
            "expected_fact_count": len(expected),
            "C_fact_count": len(c_closure),
            "O_fact_count": len(o_closure),
            "literal_fact_count": len(ref_closure),
            "literal_rounds_including_empty": ref_rounds,
            "explicit_queries": explicit_rows,
            "all_ground_query_count": all_q_count,
            "all_ground_G_errors": g_errors,
            "C_counters": c_stats,
            "O_counters": o_stats,
        }
        if local_errors:
            errors.append({"fixture_id": spec["id"], "errors": local_errors})
        rows.append(row)
    return rows, errors, explicit_query_count, all_ground_query_count


def exhaustive_tiny_domain():
    relations = ("R0", "R1", "R2")
    entities = ("a", "b")
    ordered_pairs = tuple(itertools.product(relations, repeat=2))
    output_options = (None,) + relations
    possible_facts = tuple(
        (relation, source, target)
        for relation in relations
        for source in entities
        for target in entities
    )

    rule_tables = 0
    program_case_count = 0
    ground_query_count = 0
    monotone_pairs = 0
    errors = []
    for outputs in itertools.product(output_options, repeat=len(ordered_pairs)):
        rules = tuple(
            (left, right, head)
            for (left, right), head in zip(ordered_pairs, outputs)
            if head is not None
        )
        if not is_acyclic(relations, rules):
            continue
        rule_tables += 1
        closures_by_input: dict[int, set[tuple[str, str, str]]] = {}
        for mask in range(1 << len(possible_facts)):
            facts = tuple(
                fact
                for bit, fact in enumerate(possible_facts)
                if mask & (1 << bit)
            )
            c_closure, _ = worklist.closure(entities, facts, rules)
            o_closure, _ = oracle.closure(entities, facts, rules)
            ref_closure, _ = literal_round_closure(entities, facts, rules)
            program_case_count += 1
            if not (c_closure == o_closure == ref_closure):
                errors.append(
                    {
                        "rule_table": rules,
                        "input_mask": mask,
                        "error": "closure_disagreement",
                    }
                )
                if len(errors) >= 10:
                    break

            closures_by_input[mask] = o_closure
            for relation in relations:
                for source in entities:
                    for target in entities:
                        goal = (relation, source, target)
                        g_answer, _ = bfs.query(entities, facts, rules, goal)
                        ground_query_count += 1
                        if g_answer != (goal in o_closure):
                            errors.append(
                                {
                                    "rule_table": rules,
                                    "input_mask": mask,
                                    "goal": goal,
                                    "error": "BFS_query_mismatch",
                                }
                            )
                            if len(errors) >= 10:
                                break
                    if len(errors) >= 10:
                        break
                if len(errors) >= 10:
                    break
            if len(errors) >= 10:
                break

        if errors:
            break

        # Adding one absent ground input fact must not remove derived facts.
        for mask, closure in closures_by_input.items():
            for bit, fact in enumerate(possible_facts):
                if mask & (1 << bit):
                    continue
                superset_mask = mask | (1 << bit)
                if not closure.issubset(closures_by_input[superset_mask]):
                    errors.append(
                        {
                            "rule_table": rules,
                            "input_mask": mask,
                            "added_fact": fact,
                            "error": "monotonicity_failure",
                        }
                    )
                    break
                monotone_pairs += 1
            if errors:
                break
        if errors:
            break

    return {
        "status": "PASS" if not errors else "FAIL",
        "relation_count": len(relations),
        "entity_count": len(entities),
        "rule_table_candidate_count_before_acyclic_filter": len(output_options) ** len(ordered_pairs),
        "acyclic_rule_tables_enumerated": rule_tables,
        "input_fact_subsets_per_rule_table": 1 << len(possible_facts),
        "rule_table_input_graph_cases": program_case_count,
        "all_ground_queries_checked": ground_query_count,
        "monotonicity_pairs_checked": monotone_pairs,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output_path = Path(args.output)
    if output_path.exists():
        raise FileExistsError(output_path)

    fixture_rows, fixture_errors, explicit_queries, all_ground_queries = verify_fixtures()
    tiny = exhaustive_tiny_domain()
    overall_errors = fixture_errors + tiny["errors"]
    report = {
        "study_id": "R101_MECHANICS_CGO_VERIFICATION_V2",
        "status": "PASS_MECHANICS_FIXTURES_AND_TINY_DOMAIN" if not overall_errors and tiny["status"] == "PASS" else "FAIL",
        "scope": "data-free mechanics only; no benchmark data, model, or performance comparison",
        "preregistration_sha256": sha256(ROOT / "research/R101_MECHANICS_AMENDMENT_001.md"),
        "routes": {
            "C": "incremental forward worklist with relation/endpoint indexes",
            "G": "goal-directed BFS over canonical pending ground-goal sets",
            "O": "bottom-up all-pairs-per-round relational joins",
            "reference": "separate literal all-entity-triples round enumerator from audit_r101_mechanics_contract.py",
        },
        "script_sha256": sha256(Path(__file__)),
        "worklist_sha256": sha256(ROOT / "experiments/r101_mechanics/worklist.py"),
        "bfs_sha256": sha256(ROOT / "experiments/r101_mechanics/bfs.py"),
        "oracle_sha256": sha256(ROOT / "experiments/r101_mechanics/oracle.py"),
        "literal_reference_sha256": sha256(ROOT / "scripts/audit_r101_mechanics_contract.py"),
        "fixture_summary": {
            "fixtures": len(fixture_rows),
            "fixture_errors": fixture_errors,
            "explicit_queries": explicit_queries,
            "all_ground_queries": all_ground_queries,
        },
        "fixtures": fixture_rows,
        "tiny_domain": tiny,
        "errors": overall_errors,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "fixtures": len(fixture_rows), "tiny_cases": tiny["rule_table_input_graph_cases"], "errors": len(overall_errors)}, sort_keys=True))
    return 0 if report["status"] == "PASS_MECHANICS_FIXTURES_AND_TINY_DOMAIN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
