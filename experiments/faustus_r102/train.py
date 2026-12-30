"""Fit registered R102 GNNs and perform development-only model selection."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import statistics
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from experiments.faustus_r102.common import load_request, PROPERTIES
from experiments.faustus_r102.metrics import (
    choose_property_thresholds, confusion, metrics_from_counts, target_array,
    threshold_prediction,
)
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor
from experiments.faustus_r102.route import run_gnn_file, save_model
from experiments.faustus_r102.generate import verify_freeze

FIT_SEEDS = tuple(range(91001, 91040, 2))
DEV_SEEDS = tuple(range(92001, 92020, 2))
MODEL_SEEDS = (94001, 94003, 94007, 94009, 94011)
DEPTHS = (8, 16)
FIT_DEV_CELLS = ((256, 2), (256, 8), (800, 2), (800, 8))


def configure_cpu():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)


def sha256_file(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_records(data_root: Path, split: str, seeds: tuple[int, ...], cells):
    records = []
    for seed in seeds:
        for n_nodes, degree in cells:
            stem = f"s{seed}_n{n_nodes}_d{degree}.json"
            input_path = data_root / "inputs" / split / stem
            target_path = data_root / "targets" / split / stem
            raw, validated = load_request(input_path)
            target = json.loads(target_path.read_text())
            gold = target_array(target, validated[2], validated[0])
            records.append({
                "seed": seed,
                "cell": (n_nodes, degree),
                "input_path": input_path,
                "raw": raw,
                "validated": validated,
                "edges": edge_indices(validated),
                "origins": origin_tensor(validated),
                "gold": gold,
            })
    return records


@torch.inference_mode()
def dev_probabilities(model, records):
    result = {depth: [] for depth in DEPTHS}
    model.eval()
    for record in records:
        n_nodes = record["validated"][0]
        for depth in DEPTHS:
            probs = model(n_nodes, record["origins"], record["edges"], depth).sigmoid().cpu().numpy()
            result[depth].append((record, probs))
    return result


def property_thresholds(prob_rows):
    rows = {
        depth: [(probs, record["gold"]) for record, probs in values]
        for depth, values in prob_rows.items()
    }
    return choose_property_thresholds(rows)


def score_dev(prob_rows, thresholds):
    metrics = {}
    for depth, values in prob_rows.items():
        cell_counts = {}
        for record, probs in values:
            cell = record["cell"]
            pred = threshold_prediction(probs, thresholds[depth])
            c = confusion(pred, record["gold"])
            if cell not in cell_counts:
                cell_counts[cell] = {"tp": np.zeros(len(PROPERTIES), dtype=np.int64),
                                     "fp": np.zeros(len(PROPERTIES), dtype=np.int64),
                                     "fn": np.zeros(len(PROPERTIES), dtype=np.int64),
                                     "exact_correct": 0, "exact_total": 0}
            total = cell_counts[cell]
            for key in ("tp", "fp", "fn"):
                total[key] += c[key]
            total["exact_correct"] += c["exact_correct"]
            total["exact_total"] += c["exact_total"]
        cell_metrics = {cell: metrics_from_counts(counts) for cell, counts in cell_counts.items()}
        metrics[depth] = cell_metrics
    return metrics


def macro_cells(metrics_by_cell, key):
    return statistics.mean(metrics_by_cell[cell][key] for cell in FIT_DEV_CELLS)


def evaluate_epoch(model, dev_records):
    probs = dev_probabilities(model, dev_records)
    cells = {}
    for depth, rows in probs.items():
        counts = {cell: {"tp": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "fp": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "fn": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "exact_correct": 0, "exact_total": 0}
                  for cell in FIT_DEV_CELLS}
        for record, p in rows:
            c = confusion(p >= 0.5, record["gold"])
            acc = counts[record["cell"]]
            for key in ("tp", "fp", "fn"):
                acc[key] += c[key]
            acc["exact_correct"] += c["exact_correct"]
            acc["exact_total"] += c["exact_total"]
        cells[depth] = {cell: metrics_from_counts(c) for cell, c in counts.items()}
    return statistics.mean(macro_cells(cells[d], "micro_f1") for d in DEPTHS), cells


def fit_one(data_root: Path, out_dir: Path, seed: int, fit_records, dev_records, pos_weight):
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)
    rng = random.Random(seed)
    model = RecurrentRelationalGNN(hidden_dim=16)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    pos_weight_t = torch.tensor(pos_weight, dtype=torch.float32)
    best_score = -1.0
    best_epoch = 0
    best_state = None
    stale = 0
    history = []
    started = time.perf_counter()
    for epoch in range(1, 31):
        model.train()
        order = list(range(len(fit_records)))
        rng.shuffle(order)
        total_loss = 0.0
        for idx in order:
            record = fit_records[idx]
            depth = rng.choice(DEPTHS)
            model.zero_grad(set_to_none=True)
            logits = model(record["validated"][0], record["origins"], record["edges"], depth)
            gold = torch.from_numpy(record["gold"].astype(np.float32))
            loss = F.binary_cross_entropy_with_logits(logits, gold, pos_weight=pos_weight_t)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.detach())
        model.eval()
        dev_score, _ = evaluate_epoch(model, dev_records)
        history.append({"epoch": epoch, "fit_loss_mean": total_loss / len(order),
                        "dev_mean_micro_f1_at_0_5": dev_score})
        if dev_score > best_score + 1e-12:
            best_score, best_epoch = dev_score, epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            stale = 0
        else:
            stale += 1
            if stale >= 5:
                break
    if best_state is None:
        raise RuntimeError("training failed to produce checkpoint")
    model.load_state_dict(best_state)
    model.eval()
    checkpoint = out_dir / f"model_seed_{seed}.pt"
    save_model(checkpoint, model, seed, best_epoch)
    elapsed = time.perf_counter() - started

    probs = dev_probabilities(model, dev_records)
    thresholds = property_thresholds(probs)
    metrics = score_dev(probs, thresholds)

    timing_rows = {depth: [] for depth in DEPTHS}
    timer_rng = random.Random(seed + 100003)
    for record in dev_records:
        order_depths = list(DEPTHS)
        timer_rng.shuffle(order_depths)
        for depth in order_depths:
            run_gnn_file(record["input_path"], model, depth, thresholds[depth])
        for rep in range(5):
            order_depths = list(DEPTHS)
            timer_rng.shuffle(order_depths)
            for depth in order_depths:
                _, timer = run_gnn_file(record["input_path"], model, depth, thresholds[depth])
                timing_rows[depth].append({"seed": record["seed"], "cell": record["cell"],
                                           "rep": rep, "full_ns": timer["full_ns"]})
    return {
        "model_seed": seed,
        "best_epoch": best_epoch,
        "best_dev_checkpoint_score": best_score,
        "training_seconds": elapsed,
        "checkpoint": checkpoint.name,
        "checkpoint_sha256": sha256_file(checkpoint),
        "history": history,
        "thresholds": {str(k): v for k, v in thresholds.items()},
        "dev_metrics": {str(k): {f"{n}_{d}": v for (n, d), v in cell_metrics.items()}
                        for k, cell_metrics in metrics.items()},
        "dev_timing_rows": {str(k): v for k, v in timing_rows.items()},
    }


def run(data_root: str, out_path: str):
    configure_cpu()
    training_started = time.perf_counter()
    root = Path(data_root)
    freeze = verify_freeze(root / "code_freeze.json")
    if freeze["git_commit"] != json.loads((root / "generation_manifest.json").read_text())["frozen_code_commit"]:
        raise RuntimeError("training code freeze differs from generated dataset")
    verification_path = root / "data_verification.json"
    if not verification_path.is_file() or json.loads(verification_path.read_text()).get("status") != "PASS":
        raise RuntimeError("independent data verification must PASS before fit")
    out = Path(out_path)
    out.mkdir(parents=True, exist_ok=False)
    fit_records = load_records(root, "fit", FIT_SEEDS, FIT_DEV_CELLS)
    dev_records = load_records(root, "development", DEV_SEEDS, FIT_DEV_CELLS)
    positives = np.zeros(len(PROPERTIES), dtype=np.int64)
    total = 0
    for record in fit_records:
        positives += record["gold"].sum(axis=(0, 1))
        total += record["gold"].shape[0] * record["gold"].shape[1]
    negatives = total - positives
    if np.any(positives <= 0):
        raise RuntimeError("fit data missing a registered positive property")
    pos_weight = (negatives / positives).astype(np.float32)
    model_summaries = []
    for seed in MODEL_SEEDS:
        model_summaries.append(fit_one(root, out, seed, fit_records, dev_records, pos_weight))

    selection = {}
    for depth in DEPTHS:
        per_seed = []
        graph_medians = []
        for model_result in model_summaries:
            cell_metrics = model_result["dev_metrics"][str(depth)]
            f1s, exacts = [], []
            for n_nodes, degree in FIT_DEV_CELLS:
                cell = f"{n_nodes}_{degree}"
                f1s.append(cell_metrics[cell]["micro_f1"])
                exacts.append(cell_metrics[cell]["exact_per_marker_accuracy"])
            per_seed.append({"micro_f1_macro_cells": statistics.mean(f1s),
                             "exact_accuracy_macro_cells": statistics.mean(exacts)})
            grouped_times = {}
            for row in model_result["dev_timing_rows"][str(depth)]:
                key = (row["seed"], tuple(row["cell"]))
                grouped_times.setdefault(key, []).append(row["full_ns"])
            graph_medians.extend(statistics.median(values) for values in grouped_times.values())
        avg_micro = statistics.mean(x["micro_f1_macro_cells"] for x in per_seed)
        avg_exact = statistics.mean(x["exact_accuracy_macro_cells"] for x in per_seed)
        selection[str(depth)] = {
            "mean_micro_f1": avg_micro,
            "mean_exact_per_marker_accuracy": avg_exact,
            "qualifies": avg_micro >= 0.99 and avg_exact >= 0.99,
            "median_dev_full_route_ns": statistics.median(graph_medians),
            "model_seed_metrics": per_seed,
        }
    qualifying = [int(k) for k, v in selection.items() if v["qualifies"]]
    chosen = min(qualifying, key=lambda k: (selection[str(k)]["median_dev_full_route_ns"], k)) if qualifying else None
    result = {
        "status": "DEV_QUALIFIED" if chosen is not None else "DEV_SCREEN_FAIL",
        "chosen_depth": chosen,
        "selection": selection,
        "positive_weights_fit_only": pos_weight.tolist(),
        "training_models": model_summaries,
        "training_total_seconds": time.perf_counter() - training_started,
        "environment": {"python": __import__("sys").version,
                        "torch": torch.__version__, "platform": platform.platform(),
                        "threads_intra": torch.get_num_threads(),
                        "threads_inter": torch.get_num_interop_threads(),
                        "device": "cpu"},
    }
    (out / "development_screen.json").write_text(json.dumps(result, indent=2) + "\n")
    if chosen is not None:
        config = {
            "selected_depth": chosen,
            "model_seeds": list(MODEL_SEEDS),
            "checkpoints": [{"model_seed": x["model_seed"], "filename": x["checkpoint"],
                             "sha256": x["checkpoint_sha256"],
                             "thresholds": x["thresholds"][str(chosen)]}
                            for x in model_summaries],
            "selection_rule": "development protocol 001, amendments 001-002",
        }
        (out / "selected_config.json").write_text(json.dumps(config, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "chosen_depth": chosen, "selection": selection}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run(args.data, args.out)


if __name__ == "__main__":
    main()
