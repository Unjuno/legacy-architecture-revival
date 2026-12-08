#!/usr/bin/env python3
"""Shape-only CPU operator preflight for the proposed R107 GNN.

No graph record, labels, random values, checkpoint, or trained model is made.
The temporary edge-index tensors are regular synthetic index patterns used only
to exercise message gather/scatter at the registered tensor shapes. They are
not graph examples, are never serialized, and have no semantic paths.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import statistics
import time
from itertools import combinations
from pathlib import Path

import torch
import torch.nn.functional as F


N, R, H, L, FEATURES = 80, 12, 64, 8, 4
DENSITIES, QS = {"sparse": 160, "dense": 640}, (1, 16, 64, 256, 1056)
WARMUPS, REPEATS = 2, 5


def patterned(shape: tuple[int, ...], modulus: int = 97) -> torch.Tensor:
    n = 1
    for x in shape:
        n *= x
    return ((torch.arange(n, dtype=torch.float32) % modulus) / modulus).reshape(shape)


def make_shape_indices(facts: int, batch_size: int):
    # Each primitive fact contributes one forward and one inverse occurrence.
    total = 2 * facts
    base, rem = divmod(total, R)
    src, dst, rel, batch = [], [], [], []
    for b in range(batch_size):
        for r in range(R):
            count = base + int(r < rem)
            for i in range(count):
                src.append((i * 7 + r * 3 + b) % N)
                dst.append((i * 11 + r * 5 + b + 1) % N)
                rel.append(r)
                batch.append(b)
    return tuple(torch.tensor(x, dtype=torch.long) for x in (src, dst, rel, batch))


def build_query_indices(q: int):
    all_rows = [(a, b, t) for a, b in combinations(range(12), 2) for t in range(12, 28)]
    rows = all_rows[:q]
    return tuple(torch.tensor([row[i] for row in rows], dtype=torch.long) for i in range(3))


def run_once(q: int, tensors: dict) -> None:
    x, w_in, w_rel, w_self, ln_w, ln_b, edge = (tensors[k] for k in (
        "x", "w_in", "w_rel", "w_self", "ln_w", "ln_b", "edge"
    ))
    src, dst, rel, batch = edge
    batch_size = tensors["batch_size"]
    h = x @ w_in
    for _ in range(L):
        projected = torch.einsum("bnh,rhk->bnrk", h, w_rel)
        msg = projected[batch, src, rel]
        agg = torch.zeros((batch_size * N, H), dtype=torch.float32)
        agg.index_add_(0, batch * N + dst, msg)
        self_msg = h @ w_self
        h = F.layer_norm(
            agg.reshape(batch_size, N, H) + self_msg + h,
            (H,),
            ln_w,
            ln_b,
        ).relu()
    qa, qb, qt = (tensors[k] for k in ("qa", "qb", "qt"))
    ha = h[:, qa, :]
    hb = h[:, qb, :]
    ht = h[:, qt, :]
    qv = torch.cat((ha + hb, torch.abs(ha - hb), ht), dim=-1)
    z = (qv @ tensors["w_q1"] + tensors["b_q1"]).relu()
    _ = z @ tensors["w_q2"] + tensors["b_q2"]


def vmhwm_kib() -> int | None:
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1])
    except OSError:
        return None
    return None


def make_tensors(facts: int, q: int, batch_size: int):
    x = patterned((batch_size, N, FEATURES))
    w_in = patterned((FEATURES, H))
    w_rel = patterned((R, H, H))
    w_self = patterned((H, H))
    qa, qb, qt = build_query_indices(q)
    return {
        "x": x,
        "w_in": w_in,
        "w_rel": w_rel,
        "w_self": w_self,
        "ln_w": torch.ones(H),
        "ln_b": torch.zeros(H),
        "edge": make_shape_indices(facts, batch_size),
        "batch_size": batch_size,
        "qa": qa,
        "qb": qb,
        "qt": qt,
        "w_q1": patterned((3 * H, 128)),
        "b_q1": torch.zeros(128),
        "w_q2": patterned((128, 6)),
        "b_q2": torch.zeros(6),
    }


def run(output: Path, batch_sizes: tuple[int, ...]) -> dict:
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    rows = []
    with torch.inference_mode():
        for density, facts in DENSITIES.items():
            for batch_size in batch_sizes:
                for q in QS:
                    tensors = make_tensors(facts, q, batch_size)
                    for _ in range(WARMUPS):
                        run_once(q, tensors)
                    samples = []
                    for _ in range(REPEATS):
                        t0 = time.perf_counter_ns()
                        run_once(q, tensors)
                        samples.append(time.perf_counter_ns() - t0)
                    rows.append({
                        "density_shape": density,
                        "primitive_fact_count_shape_only": facts,
                        "batch_graphs": batch_size,
                        "queries_per_graph": q,
                        "warmups": WARMUPS,
                        "repeats": REPEATS,
                        "batch_median_ms": statistics.median(samples) / 1e6,
                        "slowest_of_repeats_batch_ms": sorted(samples)[-1] / 1e6,
                        "median_ms_per_graph": statistics.median(samples) / 1e6 / batch_size,
                        "samples_ns": samples,
                    })
    report = {
        "status": "SHAPE_ONLY_OPERATOR_PREFLIGHT_NOT_R107_BENCHMARK",
        "created_graph_records": 0,
        "created_labels": 0,
        "created_checkpoints": 0,
        "trained_parameters": 0,
        "synthetic_index_pattern_is_semantic_graph": False,
        "architecture": "8x 12-relation projection + sparse gather/index_add + self transform + residual LayerNorm/ReLU; 4->64 node projection; 192->128->6 query head",
        "shape_constants": {"nodes": N, "relations": R, "hidden": H, "layers": L, "features": FEATURES, "batch_sizes": list(batch_sizes), "Q": list(QS), "densities": DENSITIES},
        "measurement": {"device": "CPU", "torch_version": torch.__version__, "threads": torch.get_num_threads(), "warmups_per_cell": WARMUPS, "repeats_per_cell": REPEATS, "timer": "perf_counter_ns", "memory_metric_process_vmhwm_kib": vmhwm_kib(), "resource_maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
        "host": {"python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(), "visible_cpus": os.cpu_count()},
        "cells": rows,
        "excluded_from_timing": ["graph file read and JSON parsing", "real graph feature/channel construction", "marker DFA", "training/backprop/optimizer", "model loading", "output file serialization", "process startup"],
        "limitations": ["Only tensor operator costs are measured; no R107 graph or real query was evaluated.", "Indices are deterministic regular shape patterns, not sampled or semantic graph topology.", "No model quality, end-to-end latency, architecture speedup, or full-route feasibility claim follows.", "Peak RSS is one process maximum covering all cells, not a per-route measurement."],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--batch-sizes", default="1,4", help="comma-separated shape batches; use 4 to reproduce attempt001")
    args = ap.parse_args()
    if args.output.exists():
        ap.error(f"refusing to overwrite result: {args.output}; use a new attempt path")
    batch_sizes = tuple(int(x) for x in args.batch_sizes.split(","))
    if not batch_sizes or any(x not in (1, 4) for x in batch_sizes):
        ap.error("batch sizes are limited to the registered shape-only options 1 and 4")
    report = run(args.output, batch_sizes)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
