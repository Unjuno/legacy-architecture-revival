#!/usr/bin/env python3
"""Fit R85 GNN seeds using fit.jsonl only; the CLI has no dev/confirm input."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import resource
import subprocess
import time
import traceback
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import torch
from torch.nn import functional as F

try:
    from .model import QueryReachabilityGNN
    from .common import sha_file, verify_code_lock
except ImportError:
    from model import QueryReachabilityGNN
    from common import sha_file, verify_code_lock


SEEDS = (8517, 8529, 8543)
WIDTH = 64
BATCH_THEORIES = 16
EPOCHS = 100


def read_fit(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 1000 or any(row.get("split") != "fit" for row in rows):
        raise ValueError("train accepts exactly the registered fit split")
    return rows


def collate(theories: list[dict]) -> tuple[torch.Tensor, ...]:
    incoming, outgoing, facts, targets, labels = [], [], [], [], []
    for theory in theories:
        adjacency_in = torch.zeros((16, 16), dtype=torch.float32)
        adjacency_out = torch.zeros_like(adjacency_in)
        if theory["edges"]:
            source = torch.tensor([edge[0] for edge in theory["edges"]], dtype=torch.long)
            destination = torch.tensor([edge[1] for edge in theory["edges"]], dtype=torch.long)
            adjacency_in[destination, source] = 1.0
            adjacency_out[source, destination] = 1.0
        queries = [query for stratum in sorted(theory["queries_by_stratum"]) for query in theory["queries_by_stratum"][stratum]]
        if len(queries) != 32:
            raise ValueError(f"wrong query count: {theory['theory_id']}")
        for query in queries:
            fact_mask = torch.zeros(16, dtype=torch.float32)
            fact_mask[query["facts"]] = 1.0
            target_mask = torch.zeros(16, dtype=torch.float32)
            target_mask[query["target"]] = 1.0
            incoming.append(adjacency_in)
            outgoing.append(adjacency_out)
            facts.append(fact_mask)
            targets.append(target_mask)
            labels.append(float(query["label"]))
    return torch.stack(incoming), torch.stack(outgoing), torch.stack(facts), torch.stack(targets), torch.tensor(labels, dtype=torch.float32)


def train_seed(rows: list[dict], seed: int, model_dir: Path) -> dict:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    model = QueryReachabilityGNN(width=WIDTH)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=0.0001)
    epoch_logs = []
    start_total = time.perf_counter()
    for epoch in range(EPOCHS):
        model.train()
        rng = np.random.default_rng(seed + 1000 * epoch)
        order = rng.permutation(len(rows)).tolist()
        loss_sum, correct, count, steps = 0.0, 0, 0, 0
        epoch_start = time.perf_counter()
        for start in range(0, len(order), BATCH_THEORIES):
            batch_rows = [rows[index] for index in order[start:start + BATCH_THEORIES]]
            inputs = collate(batch_rows)
            optimizer.zero_grad(set_to_none=True)
            logits = model(*inputs[:4])
            loss = F.binary_cross_entropy_with_logits(logits, inputs[4])
            if not torch.isfinite(loss):
                raise FloatingPointError(f"non-finite fit loss at seed={seed}, epoch={epoch}")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            loss_sum += float(loss.detach()) * len(inputs[4])
            correct += int(((logits.detach() >= 0) == inputs[4].bool()).sum())
            count += len(inputs[4])
            steps += 1
        epoch_logs.append({"epoch": epoch + 1, "fit_bce": loss_sum / count, "fit_accuracy": correct / count,
                           "optimizer_steps": steps, "seconds": time.perf_counter() - epoch_start})
    elapsed = time.perf_counter() - start_total
    checkpoint = model_dir / f"seed_{seed}.pt"
    torch.save({"state_dict": model.state_dict(), "seed": seed, "width": WIDTH, "rounds": 8}, checkpoint)
    return {
        "seed": seed,
        "checkpoint": checkpoint.name,
        "checkpoint_sha256": sha_file(checkpoint),
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
        "epochs": EPOCHS,
        "optimizer_steps": sum(item["optimizer_steps"] for item in epoch_logs),
        "fit_seconds": elapsed,
        "epoch_log": epoch_logs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit", type=Path, required=True)
    parser.add_argument("--models-out", type=Path, required=True)
    parser.add_argument("--code-lock", type=Path, required=True)
    parser.add_argument("--data-audit", type=Path, required=True)
    args = parser.parse_args()
    if not args.fit.is_file():
        raise SystemExit("missing fit split")
    if args.models_out.exists():
        raise SystemExit(f"refusing existing output path: {args.models_out}")
    lock = verify_code_lock(args.code_lock)
    if "experiments/r85_gnn_adequacy/train.py" not in lock:
        raise SystemExit("code lock missing trainer")
    generation_manifest_path = args.fit.parent / "generation_manifest.json"
    generation_manifest = json.loads(generation_manifest_path.read_text(encoding="utf-8"))
    data_audit = json.loads(args.data_audit.read_text(encoding="utf-8"))
    if generation_manifest.get("files", {}).get(args.fit.name, {}).get("sha256") != sha_file(args.fit):
        raise ValueError("fit split hash does not match generation manifest")
    if generation_manifest.get("code_lock_sha256") != sha_file(args.code_lock):
        raise ValueError("trainer lock does not match fit/dev generation lock")
    if (data_audit.get("status") != "PASS_DATA_AUDIT" or
            data_audit.get("input_hashes", {}).get("fit.jsonl") != sha_file(args.fit) or
            data_audit.get("code_lock_sha256") != sha_file(args.code_lock)):
        raise ValueError("independent fit/dev data audit is absent, failed, or for different inputs")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    rows = read_fit(args.fit)
    args.models_out.mkdir(parents=True)
    progress_path = args.models_out / "training_progress.json"
    progress = {
        "status": "TRAINING_IN_PROGRESS",
        "fit_sha256": sha_file(args.fit),
        "code_lock_sha256": sha_file(args.code_lock),
        "data_audit_sha256": sha_file(args.data_audit),
        "completed_seeds": [],
        "pending_seeds": list(SEEDS),
        "warning": "Partial training outputs are preserved and must not be treated as a completed run.",
    }
    progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    results = []
    for seed in SEEDS:
        try:
            result = train_seed(rows, seed, args.models_out)
            results.append(result)
            progress["completed_seeds"].append(result)
            progress["pending_seeds"].remove(seed)
            progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        except Exception as exc:
            progress.update({
                "status": "TRAINING_FAILED_PARTIAL_DO_NOT_USE",
                "failed_seed": seed,
                "error_type": type(exc).__name__,
                "error": str(exc),
                "traceback": traceback.format_exc(),
            })
            for artifact in sorted(args.models_out.iterdir()):
                if artifact.is_file() and artifact.name != "training_progress.json":
                    progress.setdefault("partial_artifacts", {})[artifact.name] = sha_file(artifact)
            progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            raise
    manifest = {
        "status": "FIT_ONLY_COMPLETE_DEV_NOT_EVALUATED",
        "fit_path": str(args.fit),
        "fit_sha256": sha_file(args.fit),
        "source_commit": generation_manifest.get("source_commit"),
        "code_lock_sha256": sha_file(args.code_lock),
        "data_audit_sha256": sha_file(args.data_audit),
        "dev_path_accepted": False,
        "confirmation_path_accepted": False,
        "model": "8-round directed relational message passing; width=64; query fact-sum readout",
        "optimizer": "Adam(lr=0.001, weight_decay=0.0001)",
        "batch_theories": BATCH_THEORIES,
        "queries_per_theory": 32,
        "max_batch_query_rows": BATCH_THEORIES * 32,
        "epochs": EPOCHS,
        "gradient_norm_clip": 1.0,
        "checkpoint_rule": "final epoch only",
        "shuffle": "numpy.default_rng(seed + 1000*epoch).permutation(theory_indices)",
        "model_seeds": list(SEEDS),
        "torch": torch.__version__,
        "threads": {"intra_op": torch.get_num_threads(), "inter_op": torch.get_num_interop_threads()},
        "deterministic_algorithms": True,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "runs": results,
    }
    progress.update({"status": "FIT_ONLY_COMPLETE_DEV_NOT_EVALUATED", "pending_seeds": []})
    progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.models_out / "training_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    artifact_lines = []
    for path in sorted(args.models_out.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS":
            artifact_lines.append(f"{sha_file(path)}  {path.name}")
    (args.models_out / "SHA256SUMS").write_text("\n".join(artifact_lines) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in manifest.items() if key != "runs"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
