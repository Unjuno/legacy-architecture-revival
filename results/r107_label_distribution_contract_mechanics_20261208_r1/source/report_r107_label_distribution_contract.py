#!/usr/bin/env python3
"""Arithmetic-only R107 candidate-bit support and sampling baseline."""
import json


def run() -> dict:
    graphs_per_split = 500
    queries_per_graph = 1056
    planted_pair_types_per_graph = 5
    planted_positive_bits_per_graph = 6
    negatives_sampled_per_graph = 256
    classes = [
        "Double Elaboration", "Elaboration", "Reference Resolution",
        "View Application", "Concretion", "Relation Concretion",
    ]
    query_count = graphs_per_split * queries_per_graph
    bits_per_split = query_count * len(classes)
    min_positive_per_class = graphs_per_split
    min_positive_query_tuples = graphs_per_split * planted_pair_types_per_graph
    sampled_negatives = graphs_per_split * negatives_sampled_per_graph
    min_train_rows = min_positive_query_tuples + sampled_negatives
    return {
        "status": "PASS_ARITHMETIC_ONLY_NOT_LABEL_RESULT",
        "registered_records_or_labels_created": 0,
        "graphs_per_split": graphs_per_split,
        "queries_per_graph": queries_per_graph,
        "query_tuples_per_split": query_count,
        "class_bits_per_split": bits_per_split,
        "planted_pair_types_per_graph": planted_pair_types_per_graph,
        "planted_positive_bits_per_graph": planted_positive_bits_per_graph,
        "minimum_planted_positive_bits_by_class_per_split": {
            name: min_positive_per_class for name in classes
        },
        "minimum_planted_positive_query_tuples_per_split": min_positive_query_tuples,
        "minimum_per_class_query_prevalence": min_positive_per_class / query_count,
        "minimum_overall_positive_bit_prevalence": (
            graphs_per_split * planted_positive_bits_per_graph / bits_per_split
        ),
        "fit_sampling_contract": {
            "all_positive_query_tuples_included": True,
            "all_negative_query_tuples_sampled_per_graph": negatives_sampled_per_graph,
            "sampled_negative_rows_per_split": sampled_negatives,
            "minimum_positive_query_rows_per_split": min_positive_query_tuples,
            "minimum_total_fit_rows_per_split": min_train_rows,
            "positive_weight_cap": 10,
            "sampled_negative_to_minimum_class_positive_ratio": sampled_negatives / min_positive_per_class,
            "class_positive_count_at_weight_cap_boundary": sampled_negatives / 10,
        },
        "interpretation": (
            "Candidate-proposal support lower bounds only. Noise may add positives; this does not define "
            "semantic correctness, actual prevalence, model adequacy, or an acceptance threshold."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
