#!/usr/bin/env python3
"""Shape-only CPU training-step profile for the proposed R107 GNN.

Uses deterministic arithmetic tensors and regular edge indices only. Creates no
R107 graph records, labels, checkpoints, predictions, or semantic task examples.
"""
from __future__ import annotations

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

N, R, H, L, FEATURES, BATCH = 80, 12, 64, 8, 4, 4
DENSITIES = {"sparse": 160, "dense": 640}
Q = 1056
WARMUPS, REPEATS = 2, 7


def patterned(shape: tuple[int, ...], modulus: int = 97) -> torch.Tensor:
    n = 1
    for value in shape:
        n *= value
    return ((torch.arange(n, dtype=torch.float32) % modulus) / modulus).reshape(shape)


def edges(facts: int):
    src, dst, rel, batch = [], [], [], []
    fact_universe = N * (N - 1) * 6
    for b in range(BATCH):
        fact_ids = [(b * facts * 97 + i) % fact_universe for i in range(facts)]
        for fact_id in fact_ids:
            pair_id, label = divmod(fact_id, 6)
            source, target_offset = divmod(pair_id, N - 1)
            target = target_offset + int(target_offset >= source)
            src.extend((source, target))
            dst.extend((target, source))
            rel.extend((label, label + 6))
            batch.extend((b, b))
    occurrences = list(zip(batch, src, rel, dst))
    if any(source == target for _b, source, _r, target in occurrences):
        raise AssertionError("shape edge generator produced a self-loop")
    if len(occurrences) != len(set(occurrences)):
        raise AssertionError("shape edge generator produced duplicate channel arcs")
    return tuple(torch.tensor(x, dtype=torch.long) for x in (src, dst, rel, batch))


def make_parameters():
    return {
        "w_in": torch.nn.Parameter(patterned((FEATURES, H))),
        "w_rel": torch.nn.Parameter(patterned((L, R, H, H))),
        "w_self": torch.nn.Parameter(patterned((L, H, H))),
        "ln_w": torch.nn.Parameter(torch.ones((L, H))),
        "ln_b": torch.nn.Parameter(torch.zeros((L, H))),
        "w_q1": torch.nn.Parameter(patterned((3 * H, 128))),
        "b_q1": torch.nn.Parameter(torch.zeros(128)),
        "w_q2": torch.nn.Parameter(patterned((128, 6))),
        "b_q2": torch.nn.Parameter(torch.zeros(6)),
    }


def train_step(params, facts: int):
    x = patterned((BATCH, N, FEATURES))
    src, dst, rel, batch = edges(facts)
    qrows = [(a, b, t) for a, b in combinations(range(12), 2) for t in range(12, 28)]
    qa, qb, qt = (torch.tensor([row[i] for row in qrows], dtype=torch.long) for i in range(3))
    h = x @ params["w_in"]
    for layer in range(L):
        projected = torch.einsum("bnh,rhk->bnrk", h, params["w_rel"][layer])
        msg = projected[batch, src, rel]
        agg = torch.zeros((BATCH * N, H), dtype=torch.float32)
        agg.index_add_(0, batch * N + dst, msg)
        self_msg = h @ params["w_self"][layer]
        h = F.layer_norm(
            agg.reshape(BATCH, N, H) + self_msg + h,
            (H,), params["ln_w"][layer], params["ln_b"][layer],
        ).relu()
    ha, hb, ht = h[:, qa, :], h[:, qb, :], h[:, qt, :]
    qv = torch.cat((ha + hb, torch.abs(ha - hb), ht), dim=-1)
    logits = (qv @ params["w_q1"] + params["b_q1"]).relu() @ params["w_q2"] + params["b_q2"]
    # Fixed deterministic targets solely to exercise BCE backward and optimizer.
    target = (torch.arange(logits.numel(), dtype=torch.float32) % 2).reshape(logits.shape)
    loss = F.binary_cross_entropy_with_logits(logits, target)
    loss.backward()


def run(output: Path):
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    cells = []
    for density, fact_count in DENSITIES.items():
        params = make_parameters()
        optimizer = torch.optim.AdamW(params.values(), lr=3e-4, weight_decay=1e-4)
        for i in range(WARMUPS + REPEATS):
            optimizer.zero_grad(set_to_none=True)
            t0 = time.perf_counter_ns()
            train_step(params, fact_count)
            optimizer.step()
            elapsed = time.perf_counter_ns() - t0
            if i >= WARMUPS:
                cells.append((density, i - WARMUPS, elapsed))
    rows = []
    for density in DENSITIES:
        samples = [elapsed for name, _, elapsed in cells if name == density]
        rows.append({
            "density_shape": density,
            "primitive_fact_count_shape_only": DENSITIES[density],
            "batch_graphs": BATCH,
            "query_rows_per_graph": Q,
            "warmups": WARMUPS,
            "repeats": REPEATS,
            "median_batch_step_ms": statistics.median(samples) / 1e6,
            "median_ms_per_graph": statistics.median(samples) / 1e6 / BATCH,
            "samples_ns": samples,
        })
    report = {
        "status": "SHAPE_ONLY_TRAINING_STEP_PREFLIGHT_NOT_R107_TRAINING",
        "created_graph_records": 0,
        "created_labels": 0,
        "created_checkpoints": 0,
        "semantic_training_examples": 0,
        "measurement": {
            "device": "CPU",
            "torch_version": torch.__version__,
            "threads": torch.get_num_threads(),
            "timer": "perf_counter_ns",
            "optimizer": "AdamW(lr=3e-4, weight_decay=1e-4)",
        "loss": "binary_cross_entropy_with_logits with alternating 0/1 target pattern",
            "memory_maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "host": {"python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(), "visible_cpus": os.cpu_count()},
        "shape_constants": {"nodes": N, "relations": R, "width": H, "layers": L, "features": FEATURES, "batch_graphs": BATCH, "queries_per_graph": Q, "densities": DENSITIES},
        "cells": rows,
        "shape_edge_invariants": {
            "self_loops": 0,
            "duplicate_batch_relation_arcs": 0,
            "primitive_facts_per_graph": list(DENSITIES.values()),
            "forward_inverse_occurrences_per_fact": 2,
        },
        "limitations": [
            "Indices represent unique non-self directed labeled facts with explicit forward/inverse channels, but have regular, unrealistic degree patterns and are not R107 graph records.",
            "The alternating target is not a task label and no model quality is assessed.",
            "This measures one forward/backward/optimizer step at batch four; it does not include data loading, validation, checkpoint selection, Python training loop overhead, or a full 50-epoch run.",
            "Multiplying this step time by the registered graph/epoch count is only a rough projection because batches, sampled fit-row counts, and parameter states vary.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    output.write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.output), indent=2))
