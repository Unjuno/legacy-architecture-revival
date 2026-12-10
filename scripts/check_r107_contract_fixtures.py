#!/usr/bin/env python3
"""Run only small hand-authored, data-free R107 contract fixtures."""
import hashlib
import itertools
import json
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/faustus_minimal"))
sys.path.insert(0, str(ROOT / "experiments/faustus_r107"))

import marker_states as marker
import contracts
import networkx


def make_path(tokens):
    node = 0
    facts = []
    for target, (label, inverse) in enumerate(tokens, start=1):
        facts.append((target, label, node) if inverse else (node, label, target))
        node = target
    return facts, node


def make_record(uid, facts, origins, targets):
    split, seed, index = uid.split("/")
    return {
        "schema": contracts.SCHEMA,
        "node_count": 5,
        "primitive_facts": facts,
        "marker_origins": origins,
        "candidate_targets": targets,
        "density": "sparse",
        "split": split,
        "cluster_root_seed": int(seed),
        "graph_index": int(index),
        "graph_uid": uid,
    }


def run():
    path_fixture_rows = []
    for prop, pattern in contracts.REGEX_PATHS.items():
        star_positions = [i for i, item in enumerate(pattern) if item[0] == "D*"]
        for counts in itertools.product(range(3), repeat=len(star_positions)):
            expanded = []
            count_index = 0
            for label, inverse in pattern:
                if label == "D*":
                    expanded.extend([("D", inverse)] * counts[count_index])
                    count_index += 1
                else:
                    expanded.append((label, inverse))
            facts, end = make_path(expanded)
            graph = contracts.primitive_facts_to_traversal_graph(facts, end + 1)
            accepted = contracts.regex_position_oracle(graph, {"m00": 0})
            dfa = marker.propagate(graph, {"m00": 0})
            dfa_accepted = {
                (marker_id, node, shape)
                for node, entries in dfa.items()
                for marker_id, shape, _path in entries
            }
            assert accepted == dfa_accepted, (prop, counts, accepted, dfa_accepted)
            assert ("m00", end, prop) in accepted, (prop, counts)
            path_fixture_rows.append({"property": prop, "star_counts": counts, "fact_count": len(facts)})

    expected = {
        ("Elaboration", "Elaboration"): ("Double Elaboration",),
        ("Elaboration", "Ref"): ("Elaboration",),
        ("Ref", "Ref"): ("Reference Resolution",),
        ("Constraint", "View"): ("View Application",),
        ("Elaboration", "Filler"): ("Concretion", "Relation Concretion"),
    }
    for (left, right), labels in expected.items():
        got = contracts.table3_classes_for_query(
            {("m00", 7, left), ("m01", 7, right)}, ("m00", "m01", 7)
        )
        assert got == tuple(x for x in contracts.OUTPUT_CLASSES if x in labels)
        assert contracts.table3_classes_for_query(
            {("m00", 7, right), ("m01", 7, left)}, ("m00", "m01", 7)
        ) == got

    record_a = make_record("fit/13/0", [(0, "I", 2), (1, "F", 3)], [("m00", 0), ("m01", 1)], [2, 3])
    record_b = make_record("dev/13/0", [(4, "I", 2), (3, "F", 1)], [("m00", 4), ("m01", 3)], [2, 1])
    assert contracts.role_graph_prefilter_hash(record_a) == contracts.role_graph_prefilter_hash(record_b)
    iso = contracts.find_role_preserving_isomorphism(record_a, record_b)
    assert iso is not None
    transported = contracts.transport_query_through_isomorphism(("m00", "m01", 2), record_a, record_b, iso)
    assert set(transported[:2]) == {"m00", "m01"} and transported[2] == iso[2]

    graph_hash = contracts.canonical_graph_sha256(record_a)
    queries = (("m00", "m01", 2), ("m00", "m01", 3))
    assert contracts.hash_ordered_queries(graph_hash, iter(queries)) == contracts.hash_ordered_queries(graph_hash, queries)
    try:
        contracts.hash_ordered_queries(graph_hash, iter((queries[0], queries[0])))
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate iterator queries were accepted")

    stream_a = contracts.SHA256CounterStream("fit", 13, 0, "fixture")
    stream_b = contracts.SHA256CounterStream("fit", 13, 0, "fixture")
    assert [stream_a.randbelow(17) for _ in range(20)] == [stream_b.randbelow(17) for _ in range(20)]

    # Known answers were computed from the written amendment equations in a
    # separate minimal reference calculation, then frozen as literals here.
    known_stream = contracts.SHA256CounterStream("fit", 13, 0, "fixture")
    assert known_stream.stream_key.hex() == "667da3f8ec0b3a47bcbcf4d08fad801787bbbed5a4911dd1ab4c7070823ec910"
    assert [known_stream.randbelow(17) for _ in range(8)] == [5, 13, 14, 2, 14, 13, 11, 1]
    permutation_stream = contracts.SHA256CounterStream("fit", 13, 0, "node_permutation")
    assert contracts.fisher_yates_permutation(7, permutation_stream) == [0, 2, 3, 5, 1, 4, 6]
    known_query_digest = contracts.query_digest("0" * 64, ("m00", "m01", 12)).hex()
    assert known_query_digest == "96d8ed325d32f25a159fc7c362f1abc6cf516cc8354c0a6466924772250e377e"
    known_record = {
        "schema": contracts.SCHEMA,
        "node_count": 4,
        "primitive_facts": [[0, "I", 2], [1, "F", 3]],
        "marker_origins": [["m00", 0], ["m01", 1]],
        "candidate_targets": [2, 3],
        "density": "sparse",
        "split": "fit",
        "cluster_root_seed": 13,
        "graph_index": 0,
        "graph_uid": "fit/13/0",
    }
    assert contracts.canonical_graph_sha256(known_record) == "3c2e5205f3a19cd50142bedd3f71e84e97be171f6379eb36adc62e7894d27e65"

    positive = (True, False, False, False, False, False)
    negative = (False,) * 6
    fit_rows = contracts.select_fit_rows(graph_hash, {queries[0]: positive, queries[1]: negative}, negative_limit=1)
    assert set(fit_rows) == set(queries)
    class_weights = contracts.positive_class_weights([
        (True, False, False, False, False, False),
        (False, True, True, True, True, True),
    ])
    assert class_weights == (1.0,) * 6
    for invalid in (0, 1, "false", None):
        try:
            contracts.select_fit_rows(graph_hash, {queries[0]: (invalid, False, False, False, False, False)})
        except ValueError:
            pass
        else:
            raise AssertionError(f"non-boolean fit bit accepted: {invalid!r}")
        try:
            contracts.positive_class_weights([(invalid, True, True, True, True, True)])
        except ValueError:
            pass
        else:
            raise AssertionError(f"non-boolean class-weight bit accepted: {invalid!r}")

    return {
        "status": "PASS_MECHANICS_ONLY",
        "networkx_version": networkx.__version__,
        "path_fixture_count": len(path_fixture_rows),
        "path_counts_by_property": {
            prop: sum(row["property"] == prop for row in path_fixture_rows)
            for prop in contracts.REGEX_PATHS
        },
        "table3_pairings": len(expected),
        "graph_isomorphism_and_query_transport": "PASS",
        "iterator_query_order_and_duplicate_rejection": "PASS",
        "fit_sampling_and_strict_boolean_validation": "PASS",
        "counter_rng_repeatability": "PASS",
        "rng_permutation_query_and_canonical_known_answers": "PASS",
        "fixture_definition_sha256": hashlib.sha256(
            json.dumps(path_fixture_rows, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "limitations": [
            "Both the DFA and regex oracle implement the same transcription of Norvig (1989) Table 2; the oracle is algorithmically separate, not an independent semantic annotation.",
            "Positive hand-authored paths and Table-3 pairings do not test false positives, exhaustive graph behavior, or semantic validity.",
            "No graph corpus, labels, model, predictions, accuracy, throughput, or architecture comparison was produced.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
