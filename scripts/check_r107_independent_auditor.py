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

REFERENCE_STREAM = auditor._ReferenceCounterStream("fit", 13, 0, "fixture")
assert REFERENCE_STREAM.key.hex() == "667da3f8ec0b3a47bcbcf4d08fad801787bbbed5a4911dd1ab4c7070823ec910"
assert [REFERENCE_STREAM.randbelow(17) for _ in range(8)] == [5, 13, 14, 2, 14, 13, 11, 1]
assert auditor._fact_from_noise_index(0) == (0, "I", 1)
assert auditor._fact_from_noise_index(78) == (0, "I", 79)
assert auditor._fact_from_noise_index(79) == (0, "D", 1)
assert auditor._fact_from_noise_index(80 * 6 * 79 - 1) == (79, "V", 78)


def hand_authored_manifest_fixture():
    """Construct a non-registered record/manifest without calling generator code."""
    split, seed, graph_index = "fit", 0, 0
    streams = {
        name: auditor._ReferenceCounterStream(split, seed, graph_index, name)
        for name in ("witness_lengths", "noise_facts", "node_permutation")
    }
    paths = []
    facts = set()
    next_interior = 28
    for pairing_index, side_index, prop, marker, origin, target in auditor._expected_witness_path_rows():
        tokens = []
        for label, inverse in auditor.PATHS[prop]:
            if label == "D*":
                tokens.extend([["D", bool(inverse)]] * streams["witness_lengths"].randbelow(3))
            else:
                tokens.append([label, bool(inverse)])
        interiors = list(range(next_interior, next_interior + len(tokens) - 1))
        next_interior += len(interiors)
        nodes = [origin, *interiors, target]
        for i, (label, inverse) in enumerate(tokens):
            source, dest = nodes[i], nodes[i + 1]
            facts.add((dest, label, source) if inverse else (source, label, dest))
        paths.append({
            "pairing_index": pairing_index, "side_index": side_index, "property": prop,
            "marker_id": marker, "origin_node_pre_permutation": origin,
            "target_node_pre_permutation": target, "tokens": tokens,
            "interior_nodes_pre_permutation": interiors,
        })
    witness_fact_count = len(facts)
    noise_indices = []
    while len(facts) < 160:
        index = streams["noise_facts"].randbelow(80 * 6 * 79)
        noise_indices.append(index)
        facts.add(auditor._fact_from_noise_index(index))

    base = {
        "schema": "r107-graph-v1", "node_count": 80,
        "primitive_facts": [list(row) for row in sorted(facts)],
        "marker_origins": [[f"m{i:02d}", i] for i in range(12)],
        "candidate_targets": list(range(12, 28)), "density": "sparse",
        "split": split, "cluster_root_seed": seed, "graph_index": graph_index,
        "graph_uid": f"{split}/{seed}/{graph_index}",
    }
    pre_hash = auditor.hashlib.sha256(auditor.canonical_input_bytes(base)).hexdigest()
    new_to_old = auditor._reference_permutation(streams["node_permutation"])
    old_to_new = [0] * 80
    for new, old in enumerate(new_to_old):
        old_to_new[old] = new
    record = dict(base)
    record["primitive_facts"] = [
        [old_to_new[s], label, old_to_new[t]] for s, label, t in base["primitive_facts"]
    ]
    record["marker_origins"] = [[f"m{i:02d}", old_to_new[i]] for i in range(12)]
    record["candidate_targets"] = [old_to_new[i] for i in range(12, 28)]
    post_hash = auditor.hashlib.sha256(auditor.canonical_input_bytes(record)).hexdigest()
    manifest = {
        "graph_uid": record["graph_uid"], "density": "sparse", "target_fact_count": 160,
        "witness_pairings": [
            {"pairing_index": i, "markers": [row[2], row[3]],
             "target_pre_permutation": row[4], "outputs": list(row[5])}
            for i, row in enumerate(auditor.WITNESS_PAIRINGS)
        ],
        "witness_paths": paths, "noise_draw_indices": noise_indices,
        "noise_rejected_existing_fact_count": len(noise_indices) - (160 - witness_fact_count),
        "node_permutation_new_to_old": new_to_old,
        "node_permutation_old_to_new": old_to_new,
        "pre_permutation_graph_sha256": pre_hash,
        "post_permutation_graph_sha256": post_hash,
        "stream_summaries": {key: stream.summary() for key, stream in streams.items()},
    }
    return record, manifest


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

    fixture_record, fixture_manifest = hand_authored_manifest_fixture()
    manifest_replay = auditor.audit_generated_record(fixture_record, fixture_manifest, allow_nonregistered_fixture=True)
    assert manifest_replay["primitive_facts"] == 160
    assert manifest_replay["witness_paths"] == 10

    return {
        "status": "PASS_MECHANICS_ONLY",
        "auditor_module_imports_generator_or_dfa": not AUDITOR_LOADS_NO_GENERATOR_OR_DFA,
        "regex_position_oracle_path_cases": checked,
        "canonical_bytes_match": True,
        "hand_calculated_ref_ref_proposal": "Reference Resolution",
        "duplicate_input_rejected": True,
        "role_colored_duplicate_pair_detection": "PASS",
        "manifest_reference_rng_and_noise_index_known_answers": "PASS",
        "generated_record_provenance_replay_executed": True,
        "generated_record_provenance_fixture": "HAND_AUTHORED_NON_REGISTERED_RECORD_AND_MANIFEST",
        "generator_imported_or_called": False,
        "registered_graphs_created": 0,
        "registered_records_or_label_rows_created": 0,
        "semantic_gold_claim": False,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
