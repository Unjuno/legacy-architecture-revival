#!/usr/bin/env python3
"""Exhaust all supported D* lengths for each two-path R107 witness pairing.

This calls only the pure witness path emitter. It does not call generate_record,
sample a seed/RNG, add noise, assign a graph identity, or create a dataset row.
"""
from __future__ import annotations

from itertools import product
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r107 import auditor, contracts, generator  # noqa: E402


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expanded_tokens(property_name: str, lengths: tuple[int, ...]) -> tuple[tuple[str, bool], ...]:
    pattern = generator.PATH_PATTERNS[property_name]
    result = []
    length_i = 0
    for label, inverse in pattern:
        if label == "D*":
            result.extend(("D", inverse) for _ in range(lengths[length_i]))
            length_i += 1
        else:
            result.append((label, inverse))
    if length_i != len(lengths):
        raise AssertionError("D* assignment does not match the pattern")
    return tuple(result)


def independent_manual_emission(path, tokens, first_interior):
    node = path.origin_node
    next_interior = first_interior
    facts = []
    for step, (label, inverse) in enumerate(tokens):
        final = step == len(tokens) - 1
        target = path.target_node if final else next_interior
        if not final:
            next_interior += 1
        facts.append((target, label, node) if inverse else (node, label, target))
        node = target
    return facts, next_interior


def main() -> None:
    # Check that the independently transcribed auditor and oracle expose the same
    # path vocabulary while retaining separate algorithms.
    for prop, pattern in generator.PATH_PATTERNS.items():
        normalized = tuple((label, int(inverse)) for label, inverse in pattern)
        if auditor.PATHS[prop] != normalized:
            raise AssertionError(f"generator/auditor path transcription differs: {prop}")
        if contracts.REGEX_PATHS[prop] != tuple((label, bool(inverse)) for label, inverse in pattern):
            raise AssertionError(f"generator/oracle path transcription differs: {prop}")
    if generator.WITNESS_PAIRINGS != auditor.WITNESS_PAIRINGS:
        raise AssertionError("generator/auditor witness pairings differ")

    by_pairing = {}
    total_combinations = 0
    mismatch = None
    max_interior_nodes = 0
    for pairing_index, pairing in enumerate(generator.WITNESS_PAIRINGS):
        left_prop, right_prop, left_marker, right_marker, target, expected_outputs = pairing
        left_stars = sum(label == "D*" for label, _inverse in generator.PATH_PATTERNS[left_prop])
        right_stars = sum(label == "D*" for label, _inverse in generator.PATH_PATTERNS[right_prop])
        checked = 0
        for left_lengths in product(range(3), repeat=left_stars):
            for right_lengths in product(range(3), repeat=right_stars):
                paths = (
                    generator.PathInstance(pairing_index, 0, left_prop, left_marker,
                                           int(left_marker[1:]), target),
                    generator.PathInstance(pairing_index, 1, right_prop, right_marker,
                                           int(right_marker[1:]), target),
                )
                token_rows = (
                    expanded_tokens(left_prop, left_lengths),
                    expanded_tokens(right_prop, right_lengths),
                )
                facts = []
                next_interior = 28
                all_interiors = set()
                for path, tokens in zip(paths, token_rows):
                    emitted, next_after, interiors = generator.emit_path_facts(
                        path, tokens, next_interior
                    )
                    manual, manual_next = independent_manual_emission(path, tokens, next_interior)
                    if emitted != manual or next_after != manual_next:
                        mismatch = {
                            "pairing_index": pairing_index,
                            "left_lengths": list(left_lengths),
                            "right_lengths": list(right_lengths),
                            "kind": "emitter_vs_manual_path",
                        }
                        break
                    if len(interiors) != len(tokens) - 1 or all_interiors.intersection(interiors):
                        raise AssertionError("interior-node allocation is not path-disjoint")
                    all_interiors.update(interiors)
                    facts.extend(emitted)
                    next_interior = next_after
                if mismatch:
                    break
                if len(facts) != len(set(facts)):
                    mismatch = {"pairing_index": pairing_index, "kind": "duplicate_witness_fact"}
                    break
                max_interior_nodes = max(max_interior_nodes, len(all_interiors))
                record = {
                    "node_count": 80,
                    "primitive_facts": tuple(facts),
                    "marker_origins": ((left_marker, paths[0].origin_node),
                                       (right_marker, paths[1].origin_node)),
                    "candidate_targets": (target,),
                }
                accepted = auditor.enumerate_halves(record)
                oracle_graph = contracts.primitive_facts_to_traversal_graph(facts, 80)
                oracle_accepted = contracts.regex_position_oracle(
                    oracle_graph,
                    {left_marker: paths[0].origin_node, right_marker: paths[1].origin_node},
                )
                query = tuple(sorted((left_marker, right_marker))) + (target,)
                actual_bits = auditor.candidate_vector(record, query, accepted)
                oracle_bits = contracts.table3_bits_for_query(oracle_accepted, query)
                if accepted != oracle_accepted or actual_bits != oracle_bits:
                    mismatch = {
                        "pairing_index": pairing_index,
                        "left_lengths": list(left_lengths),
                        "right_lengths": list(right_lengths),
                        "kind": "path_or_candidate_parity",
                        "accepted_symmetric_difference": [list(x) for x in sorted(accepted ^ oracle_accepted)],
                        "auditor_bits": list(actual_bits),
                        "oracle_bits": list(oracle_bits),
                    }
                    break
                found_outputs = {
                    name for name, bit in zip(contracts.OUTPUT_CLASSES, oracle_bits) if bit
                }
                if not set(expected_outputs).issubset(found_outputs):
                    mismatch = {
                        "pairing_index": pairing_index,
                        "left_lengths": list(left_lengths),
                        "right_lengths": list(right_lengths),
                        "kind": "planted_candidate_missing",
                        "expected": list(expected_outputs),
                        "found": sorted(found_outputs),
                    }
                    break
                checked += 1
                total_combinations += 1
            if mismatch:
                break
        by_pairing[str(pairing_index)] = {
            "properties": [left_prop, right_prop],
            "possible_length_assignments": 3 ** (left_stars + right_stars),
            "checked_length_assignments": checked,
        }
        if mismatch:
            break

    result = {
        "status": "PASS_ALL_WITNESS_PAIR_LENGTHS" if mismatch is None else "FAIL_WITNESS_MECHANICS",
        "pairing_count": len(by_pairing),
        "pairings": by_pairing,
        "length_assignments_checked": total_combinations,
        "expected_total_length_assignments": sum(
            3 ** sum(label == "D*" for prop in pairing[:2]
                     for label, _inverse in generator.PATH_PATTERNS[prop])
            for pairing in generator.WITNESS_PAIRINGS
        ),
        "max_unique_interior_nodes_in_any_pair": max_interior_nodes,
        "full_generate_record_called": False,
        "noise_or_node_permutation_used": False,
        "rng_or_split_identity_used": False,
        "registered_or_quarantined_ids_used": False,
        "shared_specification_limit": "The generator, auditor, and oracle encode the same explicit witness/Table-2/Table-3 specification; parity does not validate the source semantics.",
        "mismatch": mismatch,
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "sha256": {
            "generator.py": file_sha256(ROOT / "experiments/faustus_r107/generator.py"),
            "auditor.py": file_sha256(ROOT / "experiments/faustus_r107/auditor.py"),
            "contracts.py": file_sha256(ROOT / "experiments/faustus_r107/contracts.py"),
            "check_r107_witness_pair_space.py": file_sha256(Path(__file__).resolve()),
        },
    }
    out = ROOT / "results/r107_witness_pair_space_20261208_r1/witness_pair_space.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    if mismatch:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
