#!/usr/bin/env python3
"""Longer-window data-free profile for R101 pilot 002.

This script is governed by research/R101_PILOT002_PROFILE_REPEATABILITY_PLAN_002.md.
It reads no task rows/targets and does not modify the frozen R101 implementation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from experiments.r101_teacher_pilot002.mechanics import build_graph, make_program
from experiments.r101_teacher_pilot002.model import QueryRelationalTeacher, collate
from scripts.smoke_r101_teacher_pilot002 import schema_smoke


EXPECTED_SHA256 = {
    "experiments/r101_teacher_pilot002/mechanics.py": "579692cd3888b4b3f6ad234bae75076ca7427c5cf5e75481733266189ed6ba9e",
    "experiments/r101_teacher_pilot002/model.py": "3984ab6add0d95b0653e3110a72cee61b81da743725f35b15d8b015288392d26",
    "scripts/audit_r101_teacher_pilot002_mechanics.py": "2be465e5d3eaf74197b22ddd341b92966e927c3ba94ff83cf3b6e20bf7d85335",
    "scripts/smoke_r101_teacher_pilot002.py": "08b4b39f00ae43062c2eeaf8e61ae0635b26fdc05ce06c85f7b2099f58f01cf3",
}
ROUNDS = 30
SEED = 1_904_041


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cpu_profile():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    np.random.seed(SEED % (2 ** 32))
    torch.manual_seed(SEED)

    program = make_program(404)
    graph, _ = build_graph(program, np.random.Generator(np.random.PCG64(990404)))
    graphs = [graph] * 8
    queries = []
    from experiments.r101_teacher_pilot002.mechanics import STRATA
    for graph_i in range(8):
        for query_i in range(20):
            head, _depth = STRATA[query_i // 2]
            queries.append((graph_i, query_i % 5, head, (query_i % 5) + 10))

    # Build a deliberately unoptimized, independent feature/tensor reference.
    features = []
    edge_src, edge_rel, edge_dst = [], [], []
    query_src, query_dst, query_head = [], [], []
    offset = 0
    for graph_i, source, head, target in queries:
        edges = [tuple(map(int, row)) for row in graphs[graph_i]["edges"]]
        counts = np.zeros((64, 16), dtype=np.float32)
        for src, rel, dst in edges:
            counts[dst, rel] += 1.0
            counts[src, 8 + rel] += 1.0
        base = np.concatenate((np.ones((64, 1), np.float32), np.log1p(counts)), axis=1)
        feat = np.concatenate((base, np.zeros((64, 2), np.float32)), axis=1)
        feat[source, -2] = 1.0
        feat[target, -1] = 1.0
        features.append(feat)
        edge_src.extend(offset + src for src, _, _ in edges)
        edge_rel.extend(rel for _, rel, _ in edges)
        edge_dst.extend(offset + dst for _, _, dst in edges)
        query_src.append(offset + source)
        query_dst.append(offset + target)
        query_head.append(head - 4)
        offset += 64
    reference = (
        torch.as_tensor(np.concatenate(features), dtype=torch.float32),
        torch.as_tensor(edge_src, dtype=torch.long),
        torch.as_tensor(edge_rel, dtype=torch.long),
        torch.as_tensor(edge_dst, dtype=torch.long),
        torch.as_tensor(query_src, dtype=torch.long),
        torch.as_tensor(query_dst, dtype=torch.long),
        torch.as_tensor(query_head, dtype=torch.long),
    )
    batch = collate(graphs, queries)
    if any(not torch.equal(left, right) for left, right in zip(reference, batch)):
        raise AssertionError("optimized collator differs from independent reference tensors")

    model = QueryRelationalTeacher()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    targets = torch.as_tensor(([0.0, 1.0] * 10) * 8, dtype=torch.float32)
    train_started = time.process_time()
    for _ in range(ROUNDS):
        batch = collate(graphs, queries)
        optimizer.zero_grad(set_to_none=True)
        logits = model(*batch)
        loss = F.binary_cross_entropy_with_logits(logits, targets)
        loss.backward()
        grad = model.head_embedding.weight.grad
        if grad is None or not torch.isfinite(grad).all():
            raise AssertionError("query-head gradient is absent or non-finite")
        optimizer.step()
    train_step = (time.process_time() - train_started) / ROUNDS

    dev_started = time.process_time()
    with torch.inference_mode():
        for _ in range(ROUNDS):
            batch = collate(graphs, queries)
            model(*batch)
    dev_step = (time.process_time() - dev_started) / ROUNDS

    projected_steps = 9 * 60 * (800 // 8)
    total = projected_steps * (train_step + dev_step)
    return {
        "parameters": sum(p.numel() for p in model.parameters()),
        "profile_graphs": 8,
        "queries_per_graph": 20,
        "queries_per_batch": len(queries),
        "nodes_per_query": 64,
        "measurement_rounds_train": ROUNDS,
        "measurement_rounds_dev": ROUNDS,
        "train_step_cpu_seconds": train_step,
        "development_step_cpu_seconds": dev_step,
        "projected_steps_each": projected_steps,
        "projected_total_cpu_seconds": total,
        "collator_equivalence_checked": True,
        "head_gradient_finite": True,
        "cap_seconds": 14_400,
        "within_cap": total <= 14_400,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    output = Path(args.report)
    if output.exists():
        raise FileExistsError(output)

    actual_hashes = {path: sha256(path) for path in EXPECTED_SHA256}
    if actual_hashes != EXPECTED_SHA256:
        raise RuntimeError(f"frozen implementation hashes changed: {actual_hashes}")
    schema = schema_smoke()
    profile = cpu_profile()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip())
    try:
        quota = Path("/sys/fs/cgroup/cpu.max").read_text().strip()
    except OSError:
        quota = None
    report = {
        "study_id": "R101_PILOT002_PROFILE_REPEATABILITY_002",
        "status": "PASS_DATA_FREE_SCHEMA_AND_BUDGET" if profile["within_cap"] else "NOT_RUN_INFEASIBLE_BUDGET",
        "schema": schema,
        "profile": profile,
        "source": {
            "git_commit": commit,
            "working_tree_dirty": dirty,
            "sha256": actual_hashes,
            "profile_script_sha256": sha256(Path(__file__)),
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "cpu_count_visible": os.cpu_count(),
            "cpu_quota": quota,
            "torch": torch.__version__,
            "numpy": np.__version__,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "task_rows_generated": 0,
        "labels_generated": False,
        "model_fits": 0,
        "predictions_generated": 0,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"],
                      "probe_pairs": 192,
                      "profile_rounds": ROUNDS,
                      "projected_cpu_seconds": profile["projected_total_cpu_seconds"],
                      "report": str(output)}, sort_keys=True))


if __name__ == "__main__":
    main()
