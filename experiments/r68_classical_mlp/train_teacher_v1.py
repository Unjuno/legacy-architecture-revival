#!/usr/bin/env python3
"""Fit the frozen R68 CPU query-marked R-GCN teacher on training clusters only."""
import argparse
import hashlib
import json
import os
import platform
import random
import sys
import time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import torch
from torch import nn

from model_v1 import QueryMarkedRGCN, collate_queries


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def batches(rows, size, rng=None):
    indices = np.arange(len(rows))
    if rng is not None:
        rng.shuffle(indices)
    for start in range(0, len(indices), size):
        yield [rows[int(i)] for i in indices[start:start + size]]


def evaluate(model, rows, batch_size=32):
    model.eval()
    loss_sum, correct, total = 0.0, 0, 0
    cluster_accuracy = []
    with torch.no_grad():
        for chunk in batches(rows, batch_size):
            data = collate_queries(chunk)
            logits = model(*data[:-1])
            labels = data[-1]
            loss_sum += float(nn.functional.binary_cross_entropy_with_logits(logits, labels, reduction="sum").item())
            pred = logits >= 0
            right = pred == labels.bool()
            correct += int(right.sum().item())
            total += int(labels.numel())
            offset = 0
            for row in chunk:
                n = len(row["queries"])
                cluster_accuracy.append(float(right[offset:offset + n].float().mean().item()))
                offset += n
    return {"bce": loss_sum / total, "query_accuracy": correct / total, "cluster_accuracy": cluster_accuracy}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--train", required=True)
    p.add_argument("--development", required=True)
    p.add_argument("--config", required=True, help="program-specific teacher_config.json from the audited R68 corpus")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    config = json.loads(Path(args.config).read_text())
    train, dev = read(args.train), read(args.development)
    out = Path(args.output)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite nonempty output directory: {out}")
    (out / "models").mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    seed_results = {}
    study_wall_start = time.perf_counter()
    for seed in config["teacher"]["seeds"]:
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        model = QueryMarkedRGCN(hidden=config["teacher"]["width"])
        opt = torch.optim.Adam(model.parameters(), lr=config["teacher"]["learning_rate"], betas=tuple(config["teacher"]["adam_betas"]), eps=config["teacher"]["adam_epsilon"], weight_decay=config["teacher"]["weight_decay"])
        best_loss, best_epoch, stale = float("inf"), None, 0
        best_state = None
        epoch_log = []
        t0 = time.perf_counter()
        for epoch in range(config["teacher"]["maximum_epochs"]):
            model.train()
            rng = np.random.default_rng(seed * 1000 + epoch)
            train_losses = []
            for chunk in batches(train, config["teacher"]["batch_clusters"], rng):
                data = collate_queries(chunk)
                opt.zero_grad(set_to_none=True)
                logits = model(*data[:-1])
                loss = nn.functional.binary_cross_entropy_with_logits(logits, data[-1])
                loss.backward()
                opt.step()
                train_losses.append(float(loss.detach().item()))
            dev_metrics = evaluate(model, dev, config["teacher"]["batch_clusters"])
            epoch_log.append({"epoch": epoch + 1, "train_bce": float(np.mean(train_losses)), "dev_bce": dev_metrics["bce"], "dev_query_accuracy": dev_metrics["query_accuracy"]})
            if dev_metrics["bce"] < best_loss - 1e-10:
                best_loss = dev_metrics["bce"]
                best_epoch = epoch + 1
                stale = 0
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            else:
                stale += 1
                if stale >= config["teacher"]["early_stopping_patience"]:
                    break
        if best_state is None:
            raise RuntimeError("no checkpoint selected")
        model.load_state_dict(best_state)
        train_metrics = evaluate(model, train, config["teacher"]["batch_clusters"])
        dev_metrics = evaluate(model, dev, config["teacher"]["batch_clusters"])
        file = out / "models" / f"rgcn_seed{seed}.pt"
        torch.save(best_state, file)
        seed_results[str(seed)] = {
            "selected_epoch": best_epoch,
            "epochs_run": len(epoch_log),
            "fit_seconds": time.perf_counter() - t0,
            "train": {k: v for k, v in train_metrics.items() if k != "cluster_accuracy"},
            "development": dev_metrics,
            "epoch_log": epoch_log,
            "checkpoint_bytes": file.stat().st_size,
        }
    report = {
        "study_id": "R68",
        "status": "TEACHERS_FIT_DEV_SCORED",
        "config_sha256": sha(args.config),
        "train_sha256": sha(args.train),
        "development_sha256": sha(args.development),
        "teacher_source_sha256": sha(Path(__file__).with_name("model_v1.py")),
        "python": sys.version,
        "platform": platform.platform(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "seeds": seed_results,
        "training_wall_seconds": time.perf_counter() - study_wall_start,
        "thread_count": torch.get_num_threads(),
        "device": "cpu",
    }
    (out / "teacher_training.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "development_accuracy": {k: v["development"]["query_accuracy"] for k, v in seed_results.items()}, "epochs": {k: v["selected_epoch"] for k, v in seed_results.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
