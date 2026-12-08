#!/usr/bin/env python3
"""Data-free, hand-authored mechanics checks for R107 generator components.

Does not call generate_record and creates no R107 graph record or label.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import generator


def expect_error(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def run():
    paths = generator.ordered_path_instances()
    assert len(paths) == 10
    assert [(p.pairing_index, p.side_index, p.property_name) for p in paths] == [
        (0, 0, "Elaboration"), (0, 1, "Elaboration"), (1, 0, "Elaboration"),
        (4, 0, "Elaboration"), (1, 1, "Ref"), (2, 0, "Ref"),
        (2, 1, "Ref"), (4, 1, "Filler"), (3, 1, "View"), (3, 0, "Constraint"),
    ]
    d_star_slots = sum(label == "D*" for name in generator.PROPERTY_ORDER for label, _inverse in generator.PATH_PATTERNS[name])
    assert d_star_slots == 7

    # Explicit endpoint-order fixtures for the source,label,target universe.
    assert generator.primitive_fact_from_universe_index(0) == (0, "I", 1)
    assert generator.primitive_fact_from_universe_index(78) == (0, "I", 79)
    assert generator.primitive_fact_from_universe_index(79) == (0, "D", 1)
    assert generator.primitive_fact_from_universe_index(generator.NOISE_UNIVERSE_SIZE - 1) == (79, "V", 78)
    expect_error(lambda: generator.primitive_fact_from_universe_index(generator.NOISE_UNIVERSE_SIZE))

    new_to_old = [2, 0, 3, 1]
    old_to_new = generator.invert_permutation(new_to_old)
    assert old_to_new == [1, 3, 0, 2]
    assert [old_to_new[old] for old in new_to_old] == list(range(4))
    expect_error(lambda: generator.invert_permutation([0, 0]))

    # Hand-authored two-edge path: forward I then inverse F.
    path = generator.PathInstance(0, 0, "Elaboration", "m00", 0, 3)
    facts, next_node, interiors = generator.emit_path_facts(path, (("I", False), ("F", True)), 28)
    assert facts == [(0, "I", 28), (3, "F", 28)]
    assert next_node == 29 and interiors == [28]

    return {
        "status": "PASS_MECHANICS_ONLY",
        "witness_path_instances": len(paths),
        "total_d_star_slots_over_all_witness_instances": sum(
            sum(label == "D*" for label, _inverse in generator.PATH_PATTERNS[p.property_name])
            for p in paths
        ),
        "noise_universe_endpoints": "PASS",
        "permutation_orientation_and_inverse": "PASS",
        "forward_inverse_fact_emission": "PASS",
        "generate_record_called": False,
        "created_graph_records": 0,
        "created_labels": 0,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
