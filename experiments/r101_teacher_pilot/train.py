"""Fit the preregistered per-program R101 teacher seeds on fit/dev only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from experiments.r101_teacher_pilot.common import MODEL_SEEDS, PROGRAM_SEEDS, read_jsonl, sha256_file, verify_freeze
from experiments.r101_teacher_pilot.model import QueryRelationalTeacher, collate_clusters

MAX_EPOCHS = 60
PATIENCE = 8
BATCH_CLUSTERS = 8
CPU_BUDGET_SECONDS = 4 * 60 * 60


def source_commit():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def read_split(program_dir: Path, split: str):
    requests = list(read_jsonl(program_dir / f"{split}_requests.jsonl"))
    targets = list(read_jsonl(program_dir / f"{split}_targets.jsonl"))
    target_by_graph = {row["graph_id"]: row["targets"] for row in targets}
    if len(requests) != 1200 or set(target_by_graph) != {row["graph_id"] for row in requests}:
        raise ValueError(f"{program_dir.name}/{split}: request/target coverage mismatch")
    labels = {}
    for row in requests:
        target_rows = target_by_graph[row["graph_id"]]
        by_id = {x["query_id"]: bool(x["answer"]) for x in target_rows}
        query_ids = [x["query_id"] for x in row["queries"]]
        if len(query_ids) != 8 or set(query_ids) != set(by_id):
            raise ValueError(f"{row['graph_id']}: label/query IDs mismatch")
        labels[row["graph_id"]] = [float(by_id[qid]) for qid in query_ids]
    return requests, labels


@torch.inference_mode()
def dev_loss(model, rows, labels):
    model.eval()
    total, count = 0.0, 0
    for start in range(0, len(rows), BATCH_CLUSTERS):
        chunk = rows[start:start + BATCH_CLUSTERS]
        batch = collate_clusters(chunk, labels)
        logits = model(*batch[:-1])
        loss = F.binary_cross_entropy_with_logits(logits, batch[-1], reduction="sum")
        total += float(loss.item())
        count += int(batch[-1].numel())
    return total / count


def fit_one(program_seed, model_seed, train_rows, train_labels, dev_rows, dev_labels, out_dir):
    random.seed(model_seed)
    np.random.seed(model_seed % (2**32))
    torch.manual_seed(model_seed)
    model = QueryRelationalTeacher()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    best_state, best_loss, best_epoch, stale = None, float("inf"), 0, 0
    history = []
    seed_start = time.process_time()
    try:
        for epoch in range(1, MAX_EPOCHS + 1):
            model.train()
            order = list(range(len(train_rows)))
            random.Random(model_seed * 1000 + epoch).shuffle(order)
            total_loss, total_queries = 0.0, 0
            for start in range(0, len(order), BATCH_CLUSTERS):
                chunk = [train_rows[i] for i in order[start:start + BATCH_CLUSTERS]]
                batch = collate_clusters(chunk, train_labels)
                optimizer.zero_grad(set_to_none=True)
                logits = model(*batch[:-1])
                loss = F.binary_cross_entropy_with_logits(logits, batch[-1])
                loss.backward()
                optimizer.step()
                total_loss += float(loss.detach().item()) * int(batch[-1].numel())
                total_queries += int(batch[-1].numel())
            validation_loss = dev_loss(model, dev_rows, dev_labels)
            row = {"epoch": epoch, "fit_bce": total_loss / total_queries,
                   "development_bce": validation_loss}
            history.append(row)
            if validation_loss < best_loss - 1e-10:
                best_loss, best_epoch, stale = validation_loss, epoch, 0
                best_state = {name: tensor.detach().cpu().clone()
                              for name, tensor in model.state_dict().items()}
            else:
                stale += 1
                if stale >= PATIENCE:
                    break
            if time.process_time() - GLOBAL_START_CPU > CPU_BUDGET_SECONDS:
                raise RuntimeError("registered four core-hour training CPU-time cap exceeded")
    except BaseException:
        partial_dir = out_dir / "partial"
        partial_dir.mkdir(parents=True, exist_ok=True)
        (partial_dir / f"program_{program_seed}_seed_{model_seed}.json").write_text(
            json.dumps({"status": "INTERRUPTED_OR_FAILED", "epoch_history": history,
                        "process_cpu_seconds": time.process_time() - seed_start},
                       indent=2, sort_keys=True) + "\n")
        raise
    if best_state is None:
        raise RuntimeError("no development-selected checkpoint")
    model.load_state_dict(best_state)
    target_dir = out_dir / f"program_{program_seed}"
    target_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = target_dir / f"model_seed_{model_seed}.pt"
    torch.save(best_state, checkpoint)
    elapsed = time.process_time() - seed_start
    return {
        "program_seed": program_seed,
        "model_seed": model_seed,
        "selected_epoch": best_epoch,
        "epochs_run": len(history),
        "selected_development_bce": best_loss,
        "process_cpu_seconds": elapsed,
        "parameters": sum(p.numel() for p in model.parameters()),
        "checkpoint_path": str(checkpoint.name),
        "checkpoint_bytes": checkpoint.stat().st_size,
        "checkpoint_sha256": sha256_file(checkpoint),
        "history": history,
    }


GLOBAL_START_CPU = 0.0


def train(data_root: Path, out_dir: Path):
    global GLOBAL_START_CPU
    freeze = verify_freeze(data_root / "code_freeze.json")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"refusing to overwrite nonempty output: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    GLOBAL_START_CPU = time.process_time()
    results = []
    source_files = {}
    for path in (Path("experiments/r101_teacher_pilot/model.py"),
                 Path("experiments/r101_teacher_pilot/train.py"),
                 Path("experiments/r101_teacher_pilot/common.py")):
        source_files[str(path)] = sha256_file(path)
    for program_seed in PROGRAM_SEEDS:
        program_dir = data_root / f"program_{program_seed}"
        fit_rows, fit_labels = read_split(program_dir, "fit")
        dev_rows, dev_labels = read_split(program_dir, "development")
        for model_seed in MODEL_SEEDS:
            results.append(fit_one(program_seed, model_seed, fit_rows, fit_labels,
                                   dev_rows, dev_labels, out_dir))
            if time.process_time() - GLOBAL_START_CPU > CPU_BUDGET_SECONDS:
                raise RuntimeError("registered four core-hour training CPU-time cap exceeded")
    report = {
        "study_id": "R101_TEACHER_DEPTH_PILOT_001",
        "status": "TEACHERS_FIT_DEV_BCE_SELECTED",
        "data_label_manifest_sha256": sha256_file(data_root / "label_manifest.json"),
        "code_freeze_sha256": sha256_file(data_root / "code_freeze.json"),
        "frozen_source_commit": freeze["git_commit"],
        "source_commit": source_commit(),
        "source_files_sha256": source_files,
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "cpu_count_visible": os.cpu_count(),
        "torch_intraop_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
        "device": "cpu",
        "precision": "FP32",
        "wall_seconds": time.time() - WALL_START,
        "process_cpu_seconds": time.process_time() - GLOBAL_START_CPU,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "models": results,
    }
    (out_dir / "training_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "models": len(results),
                      "process_cpu_seconds": report["process_cpu_seconds"]}, sort_keys=True))


WALL_START = time.time()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--independent-audit", required=True)
    args = parser.parse_args()
    audit = json.loads(Path(args.independent_audit).read_text())
    data_root = Path(args.data)
    if audit.get("status") != "PASS" or audit.get("errors") or not audit.get("label_manifest_sha256"):
        raise RuntimeError("independent full label/depth audit must PASS before training")
    if audit.get("label_manifest_sha256") != sha256_file(data_root / "label_manifest.json"):
        raise RuntimeError("training data do not match the independent label-audit report")
    if audit.get("code_freeze_sha256") != sha256_file(data_root / "code_freeze.json"):
        raise RuntimeError("independent audit does not bind current code freeze")
    train(data_root, Path(args.out))


if __name__ == "__main__":
    main()
