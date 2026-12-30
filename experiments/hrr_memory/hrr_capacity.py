#!/usr/bin/env python3
"""Registered HRR capacity characterization; no learned model or test split."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import subprocess
import time
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import scipy
from threadpoolctl import threadpool_limits

from experiments.hrr_memory.hrr_assoc import E, R, generate_episode, conv, corr, cpu_model

threadpool_limits(limits=1)
DIMS = (128, 256, 512, 1024, 2048)
COUNTS = (1, 2, 4, 8, 16, 32)
SEEDS = (17, 23, 29)
EPISODES_PER_COUNT = 300
EPISODE_SEED = 20261205


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def codebook(seed: int, dim: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    ent = rng.choice(np.array([-1, 1], dtype=np.float32), size=(E, dim)) / np.sqrt(dim)
    rel = rng.choice(np.array([-1, 1], dtype=np.float32), size=(R, dim)) / np.sqrt(dim)
    return ent, rel


def retrieve(ent: np.ndarray, rel: np.ndarray, ep: dict) -> tuple[list[int], float]:
    dim = ent.shape[1]
    start = time.perf_counter()
    mem = np.zeros(dim, dtype=np.float32)
    for s, r, o in ep["facts"]:
        mem += conv(conv(ent[s], rel[r]), ent[o])
    pred = []
    for s, r, _ in ep["queries"]:
        estimate = corr(conv(ent[s], rel[r]), mem)
        pred.append(int(np.argmax(ent @ estimate)))
    return pred, time.perf_counter() - start


def bootstrap_ci(values: np.ndarray, rng: np.random.Generator, reps: int = 3000) -> list[float]:
    means = np.empty(reps)
    for i in range(reps):
        means[i] = values[rng.integers(0, len(values), len(values))].mean()
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def run(out: Path, commit: str) -> dict:
    status = subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if status or head != commit:
        raise RuntimeError(f"frozen clean commit required: expected {commit}, got {head}; dirty={bool(status)}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(EPISODE_SEED)
    episodes = [generate_episode(rng, n, 4) for n in COUNTS for _ in range(EPISODES_PER_COUNT)]
    records = out / "episodes.jsonl"
    records.write_text("\n".join(json.dumps(ep, separators=(",", ":")) for ep in episodes) + "\n")
    outputs = []
    timing = []
    for dim in DIMS:
        for seed in SEEDS:
            ent, rel = codebook(seed, dim)
            # One untimed warm-up per codebook.
            retrieve(ent, rel, episodes[0])
            for n in COUNTS:
                subset = [ep for ep in episodes if ep["n_facts"] == n]
                correct, total, elapsed = [], 0, 0.0
                for ei, ep in enumerate(subset):
                    pred, dt = retrieve(ent, rel, ep)
                    gold = [q[2] for q in ep["queries"]]
                    hits = [int(a == b) for a, b in zip(pred, gold)]
                    correct.append(float(np.mean(hits)))
                    total += len(gold)
                    elapsed += dt
                    for qi, (p, y, ok) in enumerate(zip(pred, gold, hits)):
                        outputs.append({"dim": dim, "seed": seed, "n_facts": n, "episode": ei, "query": qi, "prediction": p, "gold": y, "correct": ok})
                arr = np.asarray(correct)
                boot_rng = np.random.default_rng(EPISODE_SEED + dim * 100 + seed + n)
                timing.append({"dim": dim, "seed": seed, "n_facts": n, "episodes": len(subset), "queries": total,
                               "accuracy": float(arr.mean()), "episode_bootstrap_95ci": bootstrap_ci(arr, boot_rng),
                               "elapsed_s": elapsed, "ms_per_query": elapsed / total * 1000,
                               "queries_per_s": total / elapsed})
    predpath = out / "predictions.jsonl"
    predpath.write_text("\n".join(json.dumps(row, separators=(",", ":")) for row in outputs) + "\n")
    exact = {(d, n): float(np.mean([r["accuracy"] for r in timing if r["dim"] == d and r["n_facts"] == n])) for d in DIMS for n in COUNTS}
    summary = {"status": "CAPACITY_DIAGNOSTIC", "confirmatory_h3": False, "h1_h2": False,
               "test_split": False, "dimension_monotonic_at_16_32_by_seed": {}, "count_monotonic_at_1024_by_seed": {},
               "pipeline_peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
               "cells": timing,
               "persistent_codebook_bytes_by_dim": {str(d): int(codebook(SEEDS[0], d)[0].nbytes + codebook(SEEDS[0], d)[1].nbytes) for d in DIMS},
               "episodic_memory_vector_bytes_by_dim": {str(d): int(d * 4) for d in DIMS},
               "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                               "platform": platform.platform(), "cpu_model": cpu_model(), "threads": 1,
                               "dims": DIMS, "counts": COUNTS, "seeds": SEEDS, "episodes_per_count": EPISODES_PER_COUNT}}
    for seed in SEEDS:
        seq = [np.mean([r["accuracy"] for r in timing if r["seed"] == seed and r["dim"] == d and r["n_facts"] in (16, 32)]) for d in DIMS]
        summary["dimension_monotonic_at_16_32_by_seed"][str(seed)] = all(a <= b for a, b in zip(seq, seq[1:]))
        seqn = [np.mean([r["accuracy"] for r in timing if r["seed"] == seed and r["dim"] == 1024 and r["n_facts"] == n]) for n in COUNTS]
        summary["count_monotonic_at_1024_by_seed"][str(seed)] = all(a >= b for a, b in zip(seqn, seqn[1:]))
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "environment.json").write_text(json.dumps({"head": head, "plan": "research/R4_HRR_CAPACITY_PLAN.md", "code": "experiments/hrr_memory/hrr_capacity.py", "episode_sha256": digest(records), "prediction_sha256": digest(predpath)}, indent=2) + "\n")
    files = [f"{digest(p)}  {p.relative_to(out).as_posix()}" for p in sorted(out.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
    (out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("registered_commit")
    args = parser.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), indent=2))


if __name__ == "__main__":
    main()
