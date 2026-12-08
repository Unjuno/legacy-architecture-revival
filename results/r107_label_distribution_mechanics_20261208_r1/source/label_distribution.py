"""Fit/dev-only candidate-collision distribution diagnostics for R107."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Mapping, Sequence

from . import auditor


def _all_query_vectors(record: Mapping, halves) -> dict[tuple[str, str, int], tuple[bool, ...]]:
    marker_ids = sorted(marker for marker, _node in record["marker_origins"])
    target_ids = sorted(record["candidate_targets"])
    output = {}
    for left, right in combinations(marker_ids, 2):
        for target in target_ids:
            query = (left, right, target)
            output[query] = auditor.candidate_vector(record, query, halves=halves)
    return output


def _witness_only_record(record: Mapping, manifest: Mapping) -> dict:
    old_to_new = manifest["node_permutation_old_to_new"]
    facts: set[tuple[int, str, int]] = set()
    for path in manifest["witness_paths"]:
        nodes = [path["origin_node_pre_permutation"], *path["interior_nodes_pre_permutation"], path["target_node_pre_permutation"]]
        tokens = path["tokens"]
        if len(nodes) != len(tokens) + 1:
            raise ValueError("manifest witness path node/token length mismatch")
        for position, (label, inverse) in enumerate(tokens):
            source, target = nodes[position], nodes[position + 1]
            pre_fact = (target, label, source) if inverse else (source, label, target)
            facts.add((old_to_new[pre_fact[0]], pre_fact[1], old_to_new[pre_fact[2]]))
    witness = dict(record)
    witness["primitive_facts"] = [list(fact) for fact in sorted(facts)]
    return witness


def summarize_fit_dev_records(
    pairs: Sequence[tuple[Mapping, Mapping]], *, allow_nonregistered_fixture: bool = False
) -> dict:
    """Summarize candidate bits; intentionally refuses confirmation records."""
    split_names = {record.get("split") for record, _manifest in pairs}
    if not split_names or not split_names <= {"fit", "dev"}:
        raise ValueError("label-distribution diagnostics accept fit/dev only; confirmation is sealed")
    full_counts = Counter()
    witness_counts = Counter()
    new_bit_counts = Counter()
    full_mask_counts = Counter()
    witness_mask_counts = Counter()
    by_density = Counter()
    graph_summaries = []
    query_count = 0
    for record, manifest in pairs:
        replay = auditor.audit_generated_record(
            record, manifest, allow_nonregistered_fixture=allow_nonregistered_fixture
        )
        if replay["status"] != "PASS_GENERATOR_PROVENANCE_AND_PLANTED_CANDIDATES":
            raise ValueError("independent manifest provenance replay did not pass")
        full_halves = auditor.enumerate_halves(record)
        witness_record = _witness_only_record(record, manifest)
        witness_halves = auditor.enumerate_halves(witness_record)
        full_vectors = _all_query_vectors(record, full_halves)
        witness_vectors = _all_query_vectors(witness_record, witness_halves)
        if full_vectors.keys() != witness_vectors.keys() or len(full_vectors) != 1056:
            raise ValueError("query universe does not match the frozen 1,056-query contract")
        new_for_graph = Counter()
        full_for_graph = Counter()
        witness_for_graph = Counter()
        full_masks = Counter()
        witness_masks = Counter()
        for query, full_bits in full_vectors.items():
            witness_bits = witness_vectors[query]
            full_set = {i for i, bit in enumerate(full_bits) if bit}
            witness_set = {i for i, bit in enumerate(witness_bits) if bit}
            if not witness_set <= full_set:
                raise ValueError("adding noise facts removed a witness-only candidate bit")
            full_mask = sum(1 << i for i in full_set)
            witness_mask = sum(1 << i for i in witness_set)
            full_masks[full_mask] += 1
            witness_masks[witness_mask] += 1
            for i in full_set:
                full_counts[i] += 1
                full_for_graph[i] += 1
            for i in witness_set:
                witness_counts[i] += 1
                witness_for_graph[i] += 1
            for i in full_set - witness_set:
                new_bit_counts[i] += 1
                new_for_graph[i] += 1
        full_mask_counts.update(full_masks)
        witness_mask_counts.update(witness_masks)
        by_density[(record["split"], record["density"])] += 1
        query_count += len(full_vectors)
        graph_summaries.append({
            "graph_uid": record["graph_uid"], "split": record["split"], "density": record["density"],
            "candidate_query_tuples": {"full": sum(n for m, n in full_masks.items() if m),
                                       "witness_only": sum(n for m, n in witness_masks.items() if m)},
            "class_bit_counts": {
                name: {"full": full_for_graph[i], "witness_only": witness_for_graph[i],
                       "full_minus_witness_only": new_for_graph[i]}
                for i, name in enumerate(auditor.CLASS_ORDER)
            },
            "nonzero_full_masks": {str(mask): count for mask, count in sorted(full_masks.items()) if mask},
        })
    return {
        "status": "CANDIDATE_PROPOSAL_DISTRIBUTION_ONLY",
        "split_names": sorted(split_names), "graphs": len(pairs), "query_tuples": query_count,
        "class_bit_denominators": {name: query_count for name in auditor.CLASS_ORDER},
        "full_candidate_bit_counts": {name: full_counts[i] for i, name in enumerate(auditor.CLASS_ORDER)},
        "witness_only_candidate_bit_counts": {name: witness_counts[i] for i, name in enumerate(auditor.CLASS_ORDER)},
        "new_bits_in_full_graph_vs_witness_only": {name: new_bit_counts[i] for i, name in enumerate(auditor.CLASS_ORDER)},
        "full_nonzero_mask_frequencies": {str(mask): count for mask, count in sorted(full_mask_counts.items()) if mask},
        "witness_only_nonzero_mask_frequencies": {str(mask): count for mask, count in sorted(witness_mask_counts.items()) if mask},
        "record_counts_by_split_density": {f"{split}/{density}": count for (split, density), count in sorted(by_density.items())},
        "graph_summaries": graph_summaries,
        "confirmation_labels_or_counts_read": False,
        "semantic_gold_claim": False,
        "limitations": [
            "All outputs are Table-3 candidate-collision proposals, not accepted semantic inferences.",
            "Full-minus-witness-only counts only newly positive bits; it misses extra noisy derivations of bits already positive in the witness-only graph.",
            "The independent path oracle and marker executor share the source-transcribed semantics.",
            "This function does not compute cluster bootstrap intervals; production reporting must aggregate cluster-level summaries separately.",
        ],
    }
