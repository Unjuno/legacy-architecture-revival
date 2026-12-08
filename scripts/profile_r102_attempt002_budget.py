#!/usr/bin/env python3
"""Data-free in-memory runtime projection for R102 attempt 002."""
from __future__ import annotations

import argparse
import gc
import json
import random
import resource
import statistics
import tempfile
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from experiments.faustus_r102.common import m0_accepted, validate_request
from experiments.faustus_r102.generate import generate_graph
from experiments.faustus_r102.metrics import confusion, metrics_from_counts, target_array
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor
from experiments.faustus_r102.model_prefix import PrefixSupervisionView
from experiments.faustus_r102.prefix_targets import cumulative_prefix_records
from experiments.faustus_r102.route import run_gnn_file

CELLS = ((256, 2), (256, 8), (800, 2), (800, 8))
SHAPE_CELLS = CELLS + ((800, 32), (1600, 8))
PROBE_SEEDS = tuple(range(780001, 780009))
MAX_EPOCHS = 30
MODEL_COUNT = 10
SAFETY_FACTOR = 1.25


def build_records():
    records = []
    for index, (seed, cell) in enumerate(zip(PROBE_SEEDS, (c for c in CELLS for _ in range(2)))):
        n_nodes, degree = cell
        request, _audit = generate_graph(seed, n_nodes, degree)
        validated = validate_request(request)
        full = target_array({"accepted": [list(row) for row in m0_accepted(validated)]},
                            validated[2], validated[0])
        prefixes = cumulative_prefix_records(validated, 15)
        records.append({"cell": cell, "validated": validated,
                        "edges": edge_indices(validated),
                        "origins": origin_tensor(validated), "gold": full,
                        "request": request,
                        "prefix": {step: target_array(
                            {"accepted": [list(row) for row in rows]},
                            validated[2], validated[0])
                            for step, rows in prefixes.items()}})
    return records


def run_epoch(mode, model, optimizer, records, pos_weight, seed):
    model.train()
    rng = random.Random(seed)
    start = time.perf_counter()
    for record in records:
        depth = rng.choice((8, 16))
        model.zero_grad(set_to_none=True)
        if mode == "P":
            logits = model.forward_steps(record["validated"][0], record["origins"],
                                         record["edges"], depth)
            full_loss = F.binary_cross_entropy_with_logits(
                logits[-1], torch.from_numpy(record["gold"].astype(np.float32)),
                pos_weight=pos_weight)
            prefix_losses = [F.binary_cross_entropy_with_logits(
                logits[step - 1], torch.from_numpy(record["prefix"][step].astype(np.float32)),
                pos_weight=pos_weight) for step in range(1, depth)]
            loss = 0.5 * (full_loss + torch.stack(prefix_losses).mean())
        else:
            logits = model(record["validated"][0], record["origins"],
                           record["edges"], depth)
            loss = F.binary_cross_entropy_with_logits(
                logits, torch.from_numpy(record["gold"].astype(np.float32)),
                pos_weight=pos_weight)
        loss.backward()
        optimizer.step()
    return time.perf_counter() - start


@torch.inference_mode()
def run_dev_pass(model, records):
    model.eval()
    start = time.perf_counter()
    for record in records:
        for depth in (8, 16):
            logits = model(record["validated"][0], record["origins"],
                           record["edges"], depth)
            _ = logits.sigmoid().cpu().numpy() >= 0.5
    return time.perf_counter() - start


def run_dev_timing_harness(model, records, thresholds, input_paths, seed):
    rng = random.Random(seed)
    start = time.perf_counter()
    for record, path in zip(records, input_paths):
        for depth in (8, 16):
            run_gnn_file(path, model, depth, thresholds)
        for _ in range(5):
            depths = [8, 16]
            rng.shuffle(depths)
            for depth in depths:
                run_gnn_file(path, model, depth, thresholds)
    return time.perf_counter() - start


def profile():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    records = build_records()
    positives = np.zeros(5, dtype=np.int64)
    total = 0
    for record in records:
        positives += record["gold"].sum(axis=(0, 1))
        total += record["gold"].shape[0] * record["gold"].shape[1]
    pos_weight = torch.tensor(((total - positives) / positives).astype(np.float32))
    measurements = {}
    projected = 0.0
    scale_fit = 80 / len(records)
    scale_dev = 40 / len(records)
    with tempfile.TemporaryDirectory(prefix="r102-attempt002-budget-") as temp_dir:
        input_paths = []
        for index, record in enumerate(records):
            path = Path(temp_dir) / f"probe_{index}.json"
            path.write_text(json.dumps(record["request"], sort_keys=True) + "\n")
            input_paths.append(path)
        for mode in ("E", "P"):
            torch.manual_seed(789001)
            model = PrefixSupervisionView(16) if mode == "P" else RecurrentRelationalGNN(16)
            optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
            run_epoch(mode, model, optimizer, records, pos_weight, 789002)  # warmup, excluded
            fit_rows, dev_rows, timing_rows = [], [], []
            for repeat in range(3):
                fit_rows.append(run_epoch(mode, model, optimizer, records, pos_weight, 789010 + repeat))
                dev_rows.append(run_dev_pass(model, records))
                timing_rows.append(run_dev_timing_harness(
                    model, records, [0.5] * 5, input_paths, 789020 + repeat))
            measurements[mode] = {
                "fit_epoch_8_graphs_seconds": fit_rows,
                "fit_epoch_8_graphs_median_seconds": statistics.median(fit_rows),
                "dev_pass_8_graphs_seconds": dev_rows,
                "dev_pass_8_graphs_median_seconds": statistics.median(dev_rows),
                "postfit_dev_timing_harness_8_graphs_seconds": timing_rows,
                "postfit_dev_timing_harness_8_graphs_median_seconds": statistics.median(timing_rows),
            }
            per_epoch = (measurements[mode]["fit_epoch_8_graphs_median_seconds"] * scale_fit
                         + measurements[mode]["dev_pass_8_graphs_median_seconds"] * scale_dev)
            postfit = (measurements[mode]["dev_pass_8_graphs_median_seconds"]
                       + measurements[mode]["postfit_dev_timing_harness_8_graphs_median_seconds"]) * scale_dev
            model_total = (per_epoch * MAX_EPOCHS + postfit) * 5
            measurements[mode]["projected_30_epochs_5_models_seconds_including_postfit_dev"] = model_total
            projected += model_total
    projected_with_safety = projected * SAFETY_FACTOR
    fit_probe_graph_count = len(records)
    del model, optimizer, records
    gc.collect()
    rss_before_shape_probe = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    shape_rows = []
    torch.manual_seed(789101)
    shape_model = RecurrentRelationalGNN(16).eval()
    with torch.inference_mode():
        for (nodes, degree), seed in zip(SHAPE_CELLS, (770001, 770003, 770007, 770009, 770011, 770013)):
            request, _audit = generate_graph(seed, nodes, degree)
            validated = validate_request(request)
            edges = edge_indices(validated)
            origins = origin_tensor(validated)
            # Exclude one warmup call and record three model-forward passes.
            shape_model(nodes, origins, edges, 16)
            timings = []
            for _ in range(3):
                begin = time.perf_counter()
                shape_model(nodes, origins, edges, 16)
                timings.append(time.perf_counter() - begin)
            shape_rows.append({"nodes": nodes, "degree": degree,
                               "edge_count": len(validated[1]),
                               "markers": len(validated[2]),
                               "k16_model_forward_seconds": timings,
                               "k16_model_forward_median_seconds": statistics.median(timings)})
    rss_after_shape_probe = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "status": "PASS_BUDGET_PROJECTION" if projected_with_safety <= 14_400 else "EXCEEDS_BUDGET",
        "scope": "in-memory synthetic shape/runtime probe only; no benchmark files or registered seeds",
        "probe_seeds": list(PROBE_SEEDS), "cells": [list(x) for x in CELLS],
        "graph_count": fit_probe_graph_count, "fit_graphs_registered": 80,
        "development_graphs_registered": 40,
        "profile_method": "one exact-loss/update epoch and both-depth dev forward pass; 3 repeats after warmup",
        "thread_count": 1, "deterministic_algorithms": True,
        "cgroup_cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                          if Path("/sys/fs/cgroup/cpu.max").exists() else None,
        "training_cap_seconds": 14_400, "safety_factor": SAFETY_FACTOR,
        "projected_seconds_without_safety": projected,
        "projected_seconds_with_safety": projected_with_safety,
        "per_arm": measurements,
        "confirmation_shape_probe": {
            "conditions": shape_rows,
            "peak_rss_before_platform_units": rss_before_shape_probe,
            "peak_rss_after_platform_units": rss_after_shape_probe,
            "peak_rss_increase_platform_units": max(0, rss_after_shape_probe - rss_before_shape_probe),
            "available_cgroup_memory_bytes": int(Path("/sys/fs/cgroup/memory.max").read_text())
                                                if Path("/sys/fs/cgroup/memory.max").exists()
                                                and Path("/sys/fs/cgroup/memory.max").read_text().strip().isdigit()
                                                else None,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = profile()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
