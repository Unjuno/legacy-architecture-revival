#!/usr/bin/env python3
"""Data-free arithmetic resource estimate for the R107 draft.

This script creates no graph, edge list, label, random tensor, model, or prediction.
It derives tensor shapes and operation counts from the explicitly recorded
R107 draft architecture. It is not a runtime benchmark or an RSS measurement.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
from pathlib import Path
import re


N = 80
FACTS = {"sparse": 160, "dense": 640}
RELATIONS = 12
WIDTH = 64
LAYERS = 8
FEATURES = 4
MARKERS = 12
TARGETS = 16
QUERY_PAIRS = MARKERS * (MARKERS - 1) // 2
QUERIES_PER_GRAPH = QUERY_PAIRS * TARGETS
QUERY_HIDDEN = 128
OUTPUTS = 6
Q_SETTINGS = (1, 16, 64, 256)
BATCH_GRAPHS = 4
EPOCHS = 50
TRAIN_GRAPHS = 500
MODEL_SEEDS = 3
BOOTSTRAP_REPEATS = 10
F32 = 4


def build_report() -> dict:
    # Explicit candidate implementation: relation-specific W_r and one self
    # transform per layer, sum aggregation, residual, LayerNorm, ReLU.
    input_projection_params = FEATURES * WIDTH + WIDTH
    per_layer_params = (RELATIONS + 1) * WIDTH * WIDTH + 2 * WIDTH
    query_head_params = (3 * WIDTH) * QUERY_HIDDEN + QUERY_HIDDEN
    query_head_params += QUERY_HIDDEN * OUTPUTS + OUTPUTS
    total_params = input_projection_params + LAYERS * per_layer_params + query_head_params

    # Forward MACs per graph, before additions, norms, activations and backward.
    node_relation_projection_macs = N * (RELATIONS + 1) * WIDTH * WIDTH
    encoder_forward_macs = LAYERS * node_relation_projection_macs
    query_head_macs_per_row = (3 * WIDTH) * QUERY_HIDDEN + QUERY_HIDDEN * OUTPUTS
    query_head_macs_all_queries = QUERIES_PER_GRAPH * query_head_macs_per_row
    training_graph_passes = TRAIN_GRAPHS * EPOCHS * MODEL_SEEDS
    max_training_query_rows = training_graph_passes * QUERIES_PER_GRAPH

    memory = {}
    for density, fact_count in FACTS.items():
        directed_traversal_edges = 2 * fact_count
        batch_nodes = BATCH_GRAPHS * N
        relation_projection_bytes = BATCH_GRAPHS * N * RELATIONS * WIDTH * F32
        # Edge messages are materialized at most as a single layer-sized tensor
        # in the conservative shape estimate; actual kernels may fuse/scatter.
        edge_message_bytes = BATCH_GRAPHS * directed_traversal_edges * WIDTH * F32
        hidden_activations_all_layers_bytes = (
            BATCH_GRAPHS * N * WIDTH * LAYERS * F32
        )
        full_query_features_bytes = (
            BATCH_GRAPHS * QUERIES_PER_GRAPH * (3 * WIDTH) * F32
        )
        full_query_hidden_bytes = (
            BATCH_GRAPHS * QUERIES_PER_GRAPH * QUERY_HIDDEN * F32
        )
        memory[density] = {
            "primitive_facts_per_graph": fact_count,
            "forward_plus_inverse_edge_occurrences_per_graph": directed_traversal_edges,
            "batch_nodes": batch_nodes,
            "one_layer_relation_projection_bytes": relation_projection_bytes,
            "one_layer_edge_message_bytes": edge_message_bytes,
            "eight_layer_node_hidden_bytes_if_retained": hidden_activations_all_layers_bytes,
            "all_queries_head_input_bytes_per_batch_if_materialized": full_query_features_bytes,
            "all_queries_head_hidden_bytes_per_batch_if_materialized": full_query_hidden_bytes,
            "encoder_forward_macs_per_graph": encoder_forward_macs,
            "edge_aggregation_additions_per_graph": (
                LAYERS * directed_traversal_edges * WIDTH
            ),
        }

    cpu_model = None
    try:
        cpu_info = Path("/proc/cpuinfo").read_text(errors="replace")
        match = re.search(r"^model name\s*:\s*(.+)$", cpu_info, flags=re.MULTILINE)
        cpu_model = match.group(1).strip() if match else None
    except OSError:
        pass
    mem_snapshot = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith(("MemTotal:", "MemAvailable:")):
                key, value = line.split(":", 1)
                mem_snapshot[key] = value.strip()
    except OSError:
        pass

    return {
        "status": "DATA_FREE_STATIC_ESTIMATE_ONLY",
        "created_graphs": 0,
        "created_labels": 0,
        "created_model_or_predictions": 0,
        "measured_runtime": False,
        "measured_peak_rss": False,
        "architecture_assumption": (
            "8 relational-sum layers; each layer has 12 relation-specific 64x64 "
            "linear maps plus one 64x64 self map; residual + LayerNorm + ReLU; "
            "no dropout; 4-to-64 input projection; 192-to-128-to-6 query MLP"
        ),
        "shape_constants": {
            "nodes": N,
            "relations": RELATIONS,
            "width": WIDTH,
            "layers": LAYERS,
            "node_features": FEATURES,
            "markers": MARKERS,
            "candidate_targets": TARGETS,
            "queries_per_graph": QUERIES_PER_GRAPH,
            "query_hidden_width": QUERY_HIDDEN,
            "batch_graphs": BATCH_GRAPHS,
            "max_epochs": EPOCHS,
            "fit_graphs": TRAIN_GRAPHS,
            "model_seeds": MODEL_SEEDS,
        },
        "parameters": {
            "input_projection": input_projection_params,
            "one_encoder_layer": per_layer_params,
            "eight_encoder_layers": LAYERS * per_layer_params,
            "query_head": query_head_params,
            "total": total_params,
            "f32_inference_weight_bytes": total_params * F32,
            "f32_training_parameter_grad_adam_state_bytes_minimum": (
                total_params * 4 * F32
            ),
        },
        "compute_arithmetic": {
            "encoder_forward_macs_per_graph": encoder_forward_macs,
            "query_head_forward_macs_per_query": query_head_macs_per_row,
            "query_head_forward_macs_per_graph_all_1056_queries": query_head_macs_all_queries,
            "max_training_graph_passes_all_seeds_epochs": training_graph_passes,
            "encoder_forward_macs_fit_upper_bound": encoder_forward_macs * training_graph_passes,
            "fit_query_rows_upper_bound": max_training_query_rows,
            "query_head_forward_macs_fit_upper_bound": query_head_macs_per_row * max_training_query_rows,
            "max_timing_graph_encodes_marker_and_three_gnn_seeds": (
                TRAIN_GRAPHS * (1 + MODEL_SEEDS) * BOOTSTRAP_REPEATS * len(Q_SETTINGS)
            ),
            "max_timing_graph_encodes_per_q_setting_marker_and_three_gnn_seeds": (
                TRAIN_GRAPHS * (1 + MODEL_SEEDS) * BOOTSTRAP_REPEATS
            ),
            "timing_q_settings": list(Q_SETTINGS),
            "alternative_graph_encodes_if_four_q_sizes_share_one_graph_setup": (
                TRAIN_GRAPHS * (1 + MODEL_SEEDS) * BOOTSTRAP_REPEATS
            ),
            "timing_query_head_rows_three_seeds_ten_repeats_qsum337": (
                TRAIN_GRAPHS * MODEL_SEEDS * BOOTSTRAP_REPEATS * (1 + 16 + 64 + 256)
            ),
        },
        "major_tensor_shape_bytes_by_density": memory,
        "host_snapshot": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "cpu_model": cpu_model,
            "visible_cpu_count": os.cpu_count(),
            "affinity_cpu_count": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "memory_snapshot": mem_snapshot,
            "torch_installed_not_imported_or_run": True,
            "note": "Host availability snapshot is not an architecture benchmark.",
        },
        "limitations": [
            "Arithmetic excludes backward-pass multiplier, optimizer kernels, parsing, graph construction, Python/runtime overhead, and allocator fragmentation.",
            "Tensor byte counts are shape calculations, not measured peak memory.",
            "The matrix implementation is an explicit refinement of the draft, not an optimized kernel choice; freeze or amend before any data generation.",
            "No speed, energy, quality, or feasibility pass/fail is inferred.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"refusing to overwrite existing result: {args.output}; choose a new attempt path")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(build_report(), indent=2) + "\n")
    print(json.dumps(build_report(), indent=2))


if __name__ == "__main__":
    main()
