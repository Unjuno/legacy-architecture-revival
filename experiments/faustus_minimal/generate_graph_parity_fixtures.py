#!/usr/bin/env python3
"""Generate frozen, synthetic graph fixtures for the R1 parity audit."""
from __future__ import annotations
import argparse
import hashlib
import json
import random
import subprocess
import platform
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (17, 29, 43)
GRAPHS_PER_SEED = 400
LABELS = ("I", "D", "S", "C", "F", "V", "=", "#", "X")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_graph(seed: int, index: int) -> dict:
    rng = random.Random(f"r1-graph-parity-v1:{seed}:{index}")
    count = rng.randint(6, 14)
    prefix = f"s{seed}_g{index:04d}"
    nodes = [f"{prefix}_n{i:02d}" for i in range(count)]
    edge_count = rng.randint(count, 4 * count)
    edges = []
    for _ in range(edge_count):
        src = rng.choice(nodes)
        dst = rng.choice(nodes)
        label = rng.choice(LABELS)
        inverse = bool(rng.getrandbits(1))
        edges.append([src, label, inverse, dst])
        if rng.random() < 0.04:
            edges.append([src, label, inverse, dst])
    # Make cycle handling observable in every seventh graph, without forcing
    # any accepting path language.
    if index % 7 == 0:
        order = rng.sample(nodes, min(3, count))
        for a, b in zip(order, order[1:] + order[:1]):
            edges.append([a, rng.choice(LABELS), bool(rng.getrandbits(1)), b])
    origin_count = rng.randint(2, min(4, count))
    origin_nodes = rng.sample(nodes, origin_count)
    origins = {f"{prefix}_m{i:02d}": node for i, node in enumerate(origin_nodes)}
    return {"graph_id": f"r1-gp-s{seed}-{index:04d}", "seed": seed,
            "nodes": nodes, "edges": edges, "origins": origins}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--registered-commit", required=True)
    args = ap.parse_args()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != args.registered_commit or dirty:
        raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
    if args.output.exists():
        raise SystemExit("REFUSE_EXISTING_OUTPUT")
    args.output.mkdir(parents=True)
    input_path = args.output / "graphs.jsonl"
    n_graphs = n_nodes = n_edges = n_origins = 0
    with input_path.open("w", encoding="utf-8") as f:
        for seed in SEEDS:
            for index in range(GRAPHS_PER_SEED):
                row = make_graph(seed, index)
                f.write(json.dumps(row, sort_keys=True) + "\n")
                n_graphs += 1
                n_nodes += len(row["nodes"])
                n_edges += len(row["edges"])
                n_origins += len(row["origins"])
    summary = {
        "status": "GENERATED_UNSCORED_MECHANICS_FIXTURES",
        "registered_commit": head,
        "generator_sha256": sha(Path(__file__).resolve()),
        "plan_sha256": sha(ROOT / "research/R1_MARKER_GRAPH_PARITY_AUDIT_PLAN.md"),
        "python": __import__("sys").version.split()[0],
        "platform": platform.platform(),
        "logical_cpus": os.cpu_count(),
        "cpu_model": next((z.split(":", 1)[1].strip() for z in Path("/proc/cpuinfo").read_text().splitlines() if z.startswith("model name")), "unknown"),
        "cpu_governor": next((p.read_text().strip() for p in Path("/sys/devices/system/cpu").glob("cpu0/cpufreq/scaling_governor")), "unavailable"),
        "seeds": list(SEEDS), "graphs_per_seed": GRAPHS_PER_SEED,
        "graphs": n_graphs, "nodes_total": n_nodes,
        "edges_total_including_parallel_duplicates": n_edges,
        "origins_total": n_origins,
        "graphs_sha256": sha(input_path),
    }
    (args.output / "generation.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
