#!/usr/bin/env python3
"""Data-free R101 pilot schema check and training-budget microprofile."""
from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import subprocess
import time
from pathlib import Path

import numpy as np
import torch

from experiments.r101_teacher_pilot.common import PROGRAM_SEEDS, make_program
from experiments.r101_teacher_pilot.generate_inputs import make_graph
from experiments.r101_teacher_pilot.model import QueryRelationalTeacher, collate_clusters


def _cpu_quota():
    try:
        return subprocess.check_output(
            ["bash", "-lc", "cat /sys/fs/cgroup/cpu.max 2>/dev/null || true"],
            text=True).strip() or None
    except Exception:
        return None


def oracle_with_depth(edges, rules):
    facts = {tuple(map(int, edge)): 0 for edge in edges}
    changed = True
    while changed:
        changed = False
        snapshot = list(facts.items())
        by_source = {}
        for (source, relation, target), depth in snapshot:
            by_source.setdefault((source, relation), []).append((target, depth))
        for rule in rules:
            a, b = map(int, rule["body"])
            head = int(rule["head"])
            for (source, relation, middle), da in snapshot:
                if relation != a:
                    continue
                for target, db in by_source.get((middle, b), []):
                    candidate = (source, head, target)
                    new_depth = max(da, db) + 1
                    if candidate not in facts or new_depth < facts[candidate]:
                        facts[candidate] = new_depth
                        changed = True
    return facts


def schema_check():
    report = []
    for seed in PROGRAM_SEEDS:
        program = make_program(seed)
        rng = np.random.Generator(np.random.PCG64(700000 + seed))
        graph, meta = make_graph(program, "smoke", 0, rng)
        edges = {tuple(map(int, edge)) for edge in graph["edges"]}
        path = list(map(int, meta["witness_path"]))
        relation_by_pair = {}
        for item in program["rules"]:
            relation_by_pair[int(item["head"])] = tuple(map(int, item["body"]))
        endpoint_map = {int(k): tuple(map(int, v)) for k, v in meta["witness_endpoints"].items()}
        # The isolated five-edge witness must have the registered depth in all four strata.
        witness_edges = []
        d0_start = endpoint_map[4][0]
        pos = path.index(d0_start)
        d0_body = relation_by_pair[4]
        witness_edges.extend([(path[pos], d0_body[0], path[pos + 1]),
                              (path[pos + 1], d0_body[1], path[pos + 2])])
        for head in (5, 6, 7):
            prior = head - 1
            left, right = relation_by_pair[head]
            p0, p1 = endpoint_map[prior]
            h0, h1 = endpoint_map[head]
            witness_edges.append((p1, right, h1) if left == prior else (h0, left, p0))
        isolated = oracle_with_depth(witness_edges, program["rules"])
        observed = {}
        for depth in (1, 2, 3, 4):
            head = 3 + depth
            pair = endpoint_map[head]
            observed[str(depth)] = isolated.get((pair[0], head, pair[1]))
            if observed[str(depth)] != depth:
                raise ValueError(f"program {seed}: isolated witness depth {depth} mismatch: {observed}")
        if len({tuple(map(tuple, graph["candidate_pairs"][str(head)])) for head in range(4, 8)}) != 4:
            # Pools need not be mutually disjoint; only require internal uniqueness below.
            pass
        for head in range(4, 8):
            pool = [tuple(map(int, pair)) for pair in graph["candidate_pairs"][str(head)]]
            if len(pool) != 32 * 31 or len(set(pool)) != 32 * 31 or pool[0] != endpoint_map[head]:
                raise ValueError(f"program {seed}: candidate-pool mechanics mismatch")
        report.append({"program_seed": seed, "witness_shortest_depths": observed,
                       "nodes": graph["nodes"], "edges": len(graph["edges"]),
                       "candidate_pairs_per_head": 32 * 31})
    return report


def model_profile():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    program = make_program(PROGRAM_SEEDS[0])
    rng = np.random.Generator(np.random.PCG64(710101))
    graph, _ = make_graph(program, "profile", 0, rng)
    head_rows = []
    for head in range(4, 8):
        pairs = graph["candidate_pairs"][str(head)]
        for pair in pairs[:2]:
            head_rows.append({"query_id": f"q{len(head_rows)}", "source": int(pair[0]),
                              "relation": head, "target": int(pair[1])})
    row_template = {"nodes": graph["nodes"], "edges": graph["edges"], "queries": head_rows}
    rows = []
    labels = {}
    for idx in range(8):
        row = {**row_template, "graph_id": f"profile_{idx}"}
        rows.append(row)
        labels[row["graph_id"]] = [0.0, 1.0] * 4
    model = QueryRelationalTeacher()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    train_batch = collate_clusters(rows, labels)
    steps = 12
    start = time.process_time()
    for _ in range(steps):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        logits = model(*train_batch[:-1])
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, train_batch[-1])
        loss.backward()
        optimizer.step()
    train_step_cpu = (time.process_time() - start) / steps
    eval_batch = collate_clusters(rows)
    start = time.process_time()
    with torch.inference_mode():
        for _ in range(steps):
            model.eval()
            model(*eval_batch[:-1])
    eval_step_cpu = (time.process_time() - start) / steps
    train_steps = 9 * 60 * (1200 // 8)
    dev_steps = train_steps
    projected_cpu = train_steps * train_step_cpu + dev_steps * eval_step_cpu
    return {
        "parameters": sum(p.numel() for p in model.parameters()),
        "profile_batch_clusters": 8,
        "queries_per_batch": 64,
        "nodes_per_query_graph": 32,
        "train_step_cpu_seconds_mean": train_step_cpu,
        "dev_step_cpu_seconds_mean": eval_step_cpu,
        "worst_case_train_steps_9_models": train_steps,
        "worst_case_development_steps_9_models": dev_steps,
        "worst_case_projected_cpu_seconds": projected_cpu,
        "registered_cap_cpu_seconds": 4 * 60 * 60,
        "within_budget_projection": projected_cpu <= 4 * 60 * 60,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    started = time.process_time()
    schema = schema_check()
    profile = model_profile()
    result = {
        "status": "PASS_DATA_FREE_SCHEMA_AND_BUDGET" if profile["within_budget_projection"] else "NOT_RUN_INFEASIBLE_BUDGET",
        "schema_programs": schema,
        "compute_projection": profile,
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "processor": platform.processor(), "visible_cpus": os.cpu_count(),
                        "cpu_quota": _cpu_quota(),
                        "torch": torch.__version__, "numpy": np.__version__,
                        "threads": torch.get_num_threads(),
                        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                        "profile_cpu_seconds": time.process_time() - started},
        "data_rows_generated": 0,
        "model_training_performed": False,
    }
    Path(args.report).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "projected_cpu_seconds": profile[
        "worst_case_projected_cpu_seconds"]}, sort_keys=True))
    if result["status"] != "PASS_DATA_FREE_SCHEMA_AND_BUDGET":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
