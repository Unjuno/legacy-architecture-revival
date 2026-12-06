#!/usr/bin/env python3
"""Data-free comparison of R75's relational oracle with the fixed marker engine."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_minimal.marker_states import propagate, propose_collisions
from experiments.faustus_r75 import fixtures
from experiments.faustus_r75.oracle import (
    answer_concretion,
    concretion_targets,
    parse_query,
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def marker_targets_by_suggestion_class(edges, elab_origin, filler_origin):
    graph = {}
    for source, label, target in edges:
        graph.setdefault(source, []).append((label, False, target))
        graph.setdefault(target, []).append((label, True, source))
    accepted = propagate(graph, {"m_elab": elab_origin, "m_filler": filler_origin})
    proposals = propose_collisions(accepted)
    by_class = {}
    for row in proposals:
        if {row["marker_a"], row["marker_b"]} != {"m_elab", "m_filler"}:
            continue
        by_class.setdefault(row["suggestion_class"], set()).add(row["concept"])
    return by_class


def main():
    parsed = parse_query(fixtures.QUERY)
    assert parsed == ("origin_e", "origin_f", "target"), parsed
    cases = {
        "positive_with_two_D_steps_cycle_and_duplicate": (fixtures.POSITIVE_D_CYCLE_DUPLICATE, True),
        "two_distinct_collision_targets": (fixtures.TWO_COLLISION_TARGETS, True),
        "missing_F_edge": (fixtures.MISSING_FILLER, False),
        "wrong_C_type": (fixtures.WRONG_CONSTRAINT, False),
        "filler_ends_at_different_target": (fixtures.FILLER_OTHER_TARGET, False),
    }
    results = {}
    for name, (edges, expected) in cases.items():
        oracle_set = concretion_targets(edges, "origin_e", "origin_f")
        oracle_answer = answer_concretion(edges, "origin_e", "origin_f", "target")
        engine_by_class = marker_targets_by_suggestion_class(edges, "origin_e", "origin_f")
        engine_set = engine_by_class.get("Concretion", set())
        assert oracle_answer is expected, (name, oracle_set, oracle_answer)
        assert oracle_set == engine_set, (name, oracle_set, engine_set)
        relation_concretion_set = engine_by_class.get("Relation Concretion", set())
        assert relation_concretion_set == engine_set, (name, engine_by_class)
        if expected:
            assert set(engine_by_class) == {"Concretion", "Relation Concretion"}, (name, engine_by_class)
        else:
            assert not engine_by_class, (name, engine_by_class)
        results[name] = {
            "expected_candidate_collision": expected,
            "oracle_candidate_collision_targets": sorted(oracle_set),
            "marker_targets_by_suggestion_class": {
                cls: sorted(targets) for cls, targets in sorted(engine_by_class.items())
            },
            "both_table3_suggestion_classes_share_targets": relation_concretion_set == engine_set,
        }

    same_origin = concretion_targets(fixtures.POSITIVE_D_CYCLE_DUPLICATE, "origin_e", "origin_e")
    assert same_origin == set(), same_origin
    two_targets = concretion_targets(fixtures.TWO_COLLISION_TARGETS, "origin_e", "origin_f")
    assert two_targets == {"target", "target_2"}, two_targets
    assert parse_query("Do marker origin_e and origin_f collide at target?") is None
    report = {
        "status": "PASS",
        "scope": "hand-authored mechanics fixtures only; no R75 corpus rows generated",
        "endpoint_interpretation": "shared Table-3 Elaboration/Filler candidate-collision targets; not accepted-inference evaluation",
        "source_crosswalk": "Norvig 1989 Table 1-3, Fig. 8, §8.2",
        "independent_oracle_uses": "relation joins and D-star fixed-point closure",
        "existing_engine_uses": "nine-state marker propagation and Table-3 collision proposer",
        "query_parser": "fixed registered grammar, exact parse",
        "source_sha256": sha(ROOT / "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md"),
        "scope_audit_sha256": sha(ROOT / "research/R75_SOURCE_SCOPE_AUDIT_20261206.md"),
        "amendment_003_sha256": sha(ROOT / "research/R75_PREREGISTRATION_AMENDMENT_003.md"),
        "registry_audit_spec_sha256": sha(ROOT / "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md"),
        "oracle_sha256": sha(ROOT / "experiments/faustus_r75/oracle.py"),
        "fixture_sha256": sha(ROOT / "experiments/faustus_r75/fixtures.py"),
        "marker_engine_sha256": sha(ROOT / "experiments/faustus_minimal/marker_states.py"),
        "verifier_sha256": sha(__file__),
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "same_marker_origin_answer": sorted(same_origin),
        "cases": results,
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
