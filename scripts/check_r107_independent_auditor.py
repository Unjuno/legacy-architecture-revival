#!/usr/bin/env python3
"""Data-free fixtures for the independent R107 input/path/table auditor."""
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import auditor, contracts

AUDITOR_LOADS_NO_GENERATOR_OR_DFA = (
    "experiments.faustus_r107.generator" not in sys.modules
    and "marker_states" not in sys.modules
)
assert AUDITOR_LOADS_NO_GENERATOR_OR_DFA


PATTERNS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}


def make_record(facts, node_count, origins=(('m00', 0),), targets=(1,)):
    return {
        "schema": "r107-graph-v1",
        "node_count": node_count,
        "primitive_facts": [list(row) for row in facts],
        "marker_origins": [list(row) for row in origins],
        "candidate_targets": list(targets),
        "density": "sparse",
        "split": "fit",
        "cluster_root_seed": 0,
        "graph_index": 0,
        "graph_uid": "fit/0/0",
    }


def make_path(tokens):
    node, facts = 0, []
    for nxt, (label, inverse) in enumerate(tokens, start=1):
        facts.append((nxt, label, node) if inverse else (node, label, nxt))
        node = nxt
    return facts, node


def run():
    checked = 0
    for property_name, pattern in PATTERNS.items():
        star_count = sum(label == "D*" for label, _inverse in pattern)
        for counts in itertools.product(range(3), repeat=star_count):
            tokens = []
            count_index = 0
            for label, inverse in pattern:
                if label == "D*":
                    tokens.extend([("D", inverse)] * counts[count_index])
                    count_index += 1
                else:
                    tokens.append((label, inverse))
            facts, end = make_path(tokens)
            record = make_record(facts, end + 1, targets=(end,))
            expected = contracts.regex_position_oracle(
                contracts.primitive_facts_to_traversal_graph(facts, end + 1), {"m00": 0}
            )
            got = auditor.enumerate_halves(record)
            assert got == expected, (property_name, counts, got, expected)
            assert ("m00", end, property_name) in got
            checked += 1

    # Canonical byte agreement on one small hand-authored record.
    record = make_record([(0, "I", 2), (1, "F", 3)], 4, (('m00', 0), ('m01', 1)), (2, 3))
    assert auditor.canonical_input_bytes(record) == contracts.canonical_graph_bytes(record)

    # A hand-calculated Ref+Ref collision proposal; this is not semantic acceptance.
    ref_pair = make_record([(0, "I", 2), (1, "I", 2)], 3, (('m00', 0), ('m01', 1)), (2,))
    q = ("m00", "m01", 2)
    bits = auditor.candidate_vector(ref_pair, q)
    assert bits == (False, False, True, False, False, False)
    assert bits == contracts.table3_bits_for_query(
        contracts.regex_position_oracle(
            contracts.primitive_facts_to_traversal_graph(ref_pair["primitive_facts"], 3),
            dict(ref_pair["marker_origins"]),
        ), q
    )

    malformed = dict(ref_pair)
    malformed["primitive_facts"] = [(0, "I", 2), (0, "I", 2)]
    try:
        auditor.canonical_input_bytes(malformed)
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate primitive fact was accepted")

    graph_a = make_record([(0, "I", 2), (1, "F", 3)], 5, (('m00', 0), ('m01', 1)), (2,))
    graph_b = make_record([(4, "I", 2), (3, "F", 1)], 5, (('m00', 4), ('m01', 3)), (2,))
    graph_b["split"], graph_b["cluster_root_seed"], graph_b["graph_uid"] = "dev", 1, "dev/1/0"
    graph_c = make_record([(4, "I", 2), (3, "V", 1)], 5, (('m00', 4), ('m01', 3)), (2,))
    graph_c["split"], graph_c["cluster_root_seed"], graph_c["graph_uid"] = "confirm", 2, "confirm/2/0"
    iso = auditor.role_preserving_isomorphism(graph_a, graph_b)
    assert iso is not None and iso[0] == 4 and iso[1] == 3 and iso[2] == 2
    assert auditor.role_preserving_isomorphism(graph_a, graph_c) is None
    duplicate_rows = auditor.duplicate_pairs((graph_a, graph_b, graph_c))
    assert duplicate_rows == [(0, 1, "role_preserving_isomorphism")]

    return {
        "status": "PASS_MECHANICS_ONLY",
        "auditor_module_imports_generator_or_dfa": not AUDITOR_LOADS_NO_GENERATOR_OR_DFA,
        "regex_position_oracle_path_cases": checked,
        "canonical_bytes_match": True,
        "hand_calculated_ref_ref_proposal": "Reference Resolution",
        "duplicate_input_rejected": True,
        "role_colored_duplicate_pair_detection": "PASS",
        "registered_graphs_created": 0,
        "labels_or_models_created": 0,
        "semantic_gold_claim": False,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
