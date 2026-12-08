#!/usr/bin/env python3
"""Data-free fixtures for the independent R107 input/path/table auditor."""
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import auditor, contracts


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

    return {
        "status": "PASS_MECHANICS_ONLY",
        "auditor_module_imports_generator_or_dfa": False,
        "regex_position_oracle_path_cases": checked,
        "canonical_bytes_match": True,
        "hand_calculated_ref_ref_proposal": "Reference Resolution",
        "duplicate_input_rejected": True,
        "registered_graphs_created": 0,
        "labels_or_models_created": 0,
        "semantic_gold_claim": False,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
