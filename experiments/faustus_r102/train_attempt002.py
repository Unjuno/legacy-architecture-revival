"""Paired E/P fit-development screen for R102 preregistration 002."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from experiments.faustus_r102.common import load_request, PROPERTIES
from experiments.faustus_r102.generate_attempt002 import FIT_DEV_CELLS
from experiments.faustus_r102.metrics import (
    choose_property_thresholds, confusion, metrics_from_counts,
    target_array, threshold_prediction,
)
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor
from experiments.faustus_r102.model_prefix import PrefixSupervisionView
from experiments.faustus_r102.route import run_gnn_file

MODEL_SEEDS = (104001, 104003, 104007, 104009, 104011)
DEPTHS = (8, 16)
MAX_TRAIN_WALL_SECONDS = 22_000
PATIENCE = 5
MAX_EPOCHS = 30


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path: Path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, path)


def configure_cpu():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)


def install_confirmation_file_guard():
    """Fail closed if training attempts to open a confirmation-path file."""
    def guard(event, args):
        if event != "open" or not args:
            return
        name = args[0]
        if not isinstance(name, (str, bytes, os.PathLike)):
            return
        parts = Path(os.fsdecode(name)).parts
        if any("confirmation" in part.lower() for part in parts):
            raise PermissionError("R102 attempt-002 training is forbidden to open confirmation files")
    sys.addaudithook(guard)


def load_records(root: Path, split: str, include_prefix: bool):
    manifest = json.loads((root / f"inputs_manifest_{split}.json").read_text())
    target_manifest = json.loads((root / f"targets_manifest_{split}.json").read_text())
    targets = {row["path"]: row for row in target_manifest}
    prefixes = {}
    if include_prefix:
        prefix_manifest = json.loads((root / "prefix_targets_manifest_fit.json").read_text())
        prefixes = {row["input_path"]: row for row in prefix_manifest}
    records = []
    for item in manifest:
        input_path = root / item["path"]
        if sha(input_path) != item["sha256"]:
            raise RuntimeError(f"input hash mismatch: {item['path']}")
        target_item = targets.get(item["path"].replace("inputs/", "targets/"))
        if target_item is None:
            raise RuntimeError(f"missing {split} full target for {item['path']}")
        target_path = root / target_item["path"]
        if sha(target_path) != target_item["sha256"]:
            raise RuntimeError(f"target hash mismatch: {target_item['path']}")
        raw, validated = load_request(input_path)
        target = json.loads(target_path.read_text())
        record = {
            "seed": item["seed"], "cell": (item["nodes"], item["degree"]),
            "input_path": input_path, "raw": raw, "validated": validated,
            "edges": edge_indices(validated), "origins": origin_tensor(validated),
            "gold": target_array(target, validated[2], validated[0]),
        }
        if include_prefix:
            prefix_item = prefixes.get(item["path"])
            if prefix_item is None:
                raise RuntimeError(f"missing fit-only prefix labels for {item['path']}")
            prefix_path = root / prefix_item["path"]
            if sha(prefix_path) != prefix_item["sha256"]:
                raise RuntimeError(f"prefix-label hash mismatch: {prefix_item['path']}")
            payload = json.loads(prefix_path.read_text())
            record["prefix"] = {
                int(step): target_array({"accepted": rows}, validated[2], validated[0])
                for step, rows in payload["prefix"].items()
            }
        records.append(record)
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


def score_dev(prob_rows, thresholds):
    metrics = {}
    for depth, values in prob_rows.items():
        counts = {cell: {"tp": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "fp": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "fn": np.zeros(len(PROPERTIES), dtype=np.int64),
                         "exact_correct": 0, "exact_total": 0}
                  for cell in FIT_DEV_CELLS}
        for record, probs in values:
            c = confusion(threshold_prediction(probs, thresholds[depth]), record["gold"])
            acc = counts[record["cell"]]
            for key in ("tp", "fp", "fn"):
                acc[key] += c[key]
            acc["exact_correct"] += c["exact_correct"]
            acc["exact_total"] += c["exact_total"]
        metrics[depth] = {cell: metrics_from_counts(c) for cell, c in counts.items()}
    return metrics


def selection_metrics(metrics):
    result = {}
    for depth, cells in metrics.items():
        result[depth] = {
            "micro_f1_macro_cells": statistics.mean(cells[cell]["micro_f1"] for cell in FIT_DEV_CELLS),
            "exact_accuracy_macro_cells": statistics.mean(cells[cell]["exact_per_marker_accuracy"]
                                                            for cell in FIT_DEV_CELLS),
        }
    return result


def fit_one(mode: str, seed: int, fit_records, dev_records, pos_weight, model_dir: Path,
            start_wall: float):
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)
    rng = random.Random(seed)
    model = PrefixSupervisionView(hidden_dim=16) if mode == "P" else RecurrentRelationalGNN(hidden_dim=16)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    pos_weight_t = torch.tensor(pos_weight, dtype=torch.float32)
    best_score, best_epoch, best_state, stale = -1.0, 0, None, 0
    history = []
    started = time.perf_counter()
    deadline = start_wall + MAX_TRAIN_WALL_SECONDS
    budget_hit = False
    checkpoint = model_dir / f"{mode.lower()}_seed_{seed}.pt"
    partial_checkpoint = model_dir / f"{mode.lower()}_seed_{seed}.partial.pt"
    epoch_log = model_dir / f"{mode.lower()}_seed_{seed}_epochs.jsonl"
    initial_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    torch.save({"state_dict": initial_state, "model_seed": seed, "epochs": 0,
                "hidden_dim": 16, "protocol": "R102_PREREGISTRATION_002",
                "mode": mode}, partial_checkpoint)
    for epoch in range(1, MAX_EPOCHS + 1):
        model.train()
        order = list(range(len(fit_records)))
        rng.shuffle(order)
        total_loss = 0.0
        for idx in order:
            if time.monotonic() >= deadline:
                budget_hit = True
                break
            record = fit_records[idx]
            depth = rng.choice(DEPTHS)
            model.zero_grad(set_to_none=True)
            if mode == "P":
                step_logits = model.forward_steps(record["validated"][0], record["origins"],
                                                  record["edges"], depth)
                final_logits = step_logits[-1]
                full = torch.from_numpy(record["gold"].astype(np.float32))
                full_loss = F.binary_cross_entropy_with_logits(final_logits, full,
                                                                pos_weight=pos_weight_t)
                aux_losses = []
                for step in range(1, depth):
                    prefix = torch.from_numpy(record["prefix"][step].astype(np.float32))
                    aux_losses.append(F.binary_cross_entropy_with_logits(step_logits[step - 1], prefix,
                                                                         pos_weight=pos_weight_t))
                loss = 0.5 * (full_loss + torch.stack(aux_losses).mean())
            else:
                logits = model(record["validated"][0], record["origins"], record["edges"], depth)
                full = torch.from_numpy(record["gold"].astype(np.float32))
                loss = F.binary_cross_entropy_with_logits(logits, full, pos_weight=pos_weight_t)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.detach())

        if budget_hit or time.monotonic() >= deadline:
            budget_hit = True
            break

        dev_score = evaluate_early_stopping(model, dev_records)
        history.append({"epoch": epoch, "fit_loss_mean": total_loss / len(order),
                        "dev_mean_micro_f1_at_0_5": dev_score})
        with epoch_log.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"mode": mode, "model_seed": seed, **history[-1]},
                                    sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        if dev_score > best_score + 1e-12:
            best_score, best_epoch = dev_score, epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            temporary = partial_checkpoint.with_suffix(".partial.tmp")
            torch.save({"state_dict": best_state, "model_seed": seed, "epochs": best_epoch,
                        "hidden_dim": 16, "protocol": "R102_PREREGISTRATION_002",
                        "mode": mode}, temporary)
            os.replace(temporary, partial_checkpoint)
            stale = 0
        else:
            stale += 1
        if time.monotonic() >= deadline:
            budget_hit = True
            break
        if stale >= PATIENCE:
            break
    if best_state is None and budget_hit:
        best_state = initial_state
    if best_state is None:
        raise RuntimeError(f"no checkpoint produced for mode={mode}, seed={seed}")
    model.load_state_dict(best_state)
    model.eval()
    if not partial_checkpoint.is_file():
        raise RuntimeError("best checkpoint was not persisted")
    os.replace(partial_checkpoint, checkpoint)

    if budget_hit:
        return {
            "mode": mode, "model_seed": seed, "best_epoch": best_epoch,
            "best_dev_checkpoint_score": best_score if best_epoch else None,
            "training_seconds": time.perf_counter() - started,
            "budget_hit": True, "checkpoint": checkpoint.name,
            "checkpoint_sha256": sha(checkpoint), "thresholds": {},
            "dev_metrics": {}, "dev_timing_rows": {}, "selection": {},
            "history": history, "train_elapsed_total_seconds": time.monotonic() - start_wall,
            "postfit_development_evaluation": "SKIPPED_BUDGET_EXHAUSTED",
        }

    probs = dev_probabilities(model, dev_records)
    thresholds = choose_property_thresholds({
        depth: [(p, record["gold"]) for record, p in rows]
        for depth, rows in probs.items()
    })
    metrics = score_dev(probs, thresholds)
    timing_rows = {depth: [] for depth in DEPTHS}
    timer_rng = random.Random(seed + (200003 if mode == "P" else 100003))
    for record in dev_records:
        depths = list(DEPTHS)
        timer_rng.shuffle(depths)
        for depth in depths:
            run_gnn_file(record["input_path"], model, depth, thresholds[depth])
        for rep in range(5):
            depths = list(DEPTHS)
            timer_rng.shuffle(depths)
            for depth in depths:
                _, timer = run_gnn_file(record["input_path"], model, depth, thresholds[depth])
                timing_rows[depth].append({"seed": record["seed"], "cell": record["cell"],
                                           "rep": rep, "full_ns": timer["full_ns"]})
    return {
        "mode": mode, "model_seed": seed, "best_epoch": best_epoch,
        "best_dev_checkpoint_score": best_score,
        "training_seconds": time.perf_counter() - started,
        "budget_hit": budget_hit,
        "checkpoint": checkpoint.name, "checkpoint_sha256": sha(checkpoint),
        "thresholds": {str(k): v for k, v in thresholds.items()},
        "dev_metrics": {str(k): {f"{n}_{d}": v for (n, d), v in cells.items()}
                        for k, cells in metrics.items()},
        "dev_timing_rows": {str(k): v for k, v in timing_rows.items()},
        "selection": {str(k): v for k, v in selection_metrics(metrics).items()},
        "history": history,
        "train_elapsed_total_seconds": time.monotonic() - start_wall,
    }


@torch.inference_mode()
def evaluate_early_stopping(model, records):
    model.eval()
    by_depth = {depth: {cell: {"tp": np.zeros(len(PROPERTIES), dtype=np.int64),
                               "fp": np.zeros(len(PROPERTIES), dtype=np.int64),
                               "fn": np.zeros(len(PROPERTIES), dtype=np.int64),
                               "exact_correct": 0, "exact_total": 0}
                       for cell in FIT_DEV_CELLS} for depth in DEPTHS}
    for record in records:
        n_nodes = record["validated"][0]
        for depth in DEPTHS:
            logits = model(n_nodes, record["origins"], record["edges"], depth)
            pred = logits.sigmoid().cpu().numpy() >= 0.5
            c = confusion(pred, record["gold"])
            acc = by_depth[depth][record["cell"]]
            for key in ("tp", "fp", "fn"):
                acc[key] += c[key]
            acc["exact_correct"] += c["exact_correct"]
            acc["exact_total"] += c["exact_total"]
    per_depth = {depth: statistics.mean(
        metrics_from_counts(by_depth[depth][cell])["micro_f1"] for cell in FIT_DEV_CELLS)
        for depth in DEPTHS}
    return statistics.mean(per_depth.values())


def summarize_mode(results, mode):
    rows = [row for row in results if row["mode"] == mode]
    if len(rows) != len(MODEL_SEEDS):
        raise ValueError(f"incomplete mode {mode} results")
    summary = {}
    for depth in DEPTHS:
        metrics = [row["selection"][str(depth)] for row in rows]
        timing = [sample["full_ns"] for row in rows
                  for sample in row["dev_timing_rows"][str(depth)]]
        summary[depth] = {
            "micro_f1_macro_cells_seed_mean": statistics.mean(x["micro_f1_macro_cells"] for x in metrics),
            "exact_accuracy_macro_cells_seed_mean": statistics.mean(x["exact_accuracy_macro_cells"] for x in metrics),
            "dev_full_route_p50_ns": float(np.median(timing)),
            "dev_full_route_p95_ns": float(np.quantile(timing, 0.95)),
            "qualifies": (
                statistics.mean(x["micro_f1_macro_cells"] for x in metrics) >= 0.99
                and statistics.mean(x["exact_accuracy_macro_cells"] for x in metrics) >= 0.99
            ),
        }
    return summary


def run(data_dir: str, out_dir: str, freeze_path: str):
    from experiments.faustus_r102.generate import verify_freeze

    install_confirmation_file_guard()
    configure_cpu()
    data = Path(data_dir)
    freeze = verify_freeze(freeze_path)
    if json.loads((data / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("attempt-002 dataset code freeze mismatch")
    for report_name in ("input_verification.json", "prefix_verification.json",
                        "data_verification.json"):
        report_path = data / report_name
        if not report_path.is_file() or json.loads(report_path.read_text()).get("status") != "PASS":
            raise RuntimeError(f"required independent audit did not PASS: {report_name}")
    if (data / "prefix_verification.json").stat().st_size > 2_000_000:
        raise RuntimeError("unexpectedly large prefix verification report")
    data_audit = json.loads((data / "data_verification.json").read_text())["data"]
    for manifest_name, key in (("inputs_manifest.json", "inputs_manifest_sha256"),
                               ("targets_manifest.json", "targets_manifest_sha256"),
                               ("prefix_targets_manifest.json", "prefix_targets_manifest_sha256")):
        if data_audit.get(key) != sha(data / manifest_name):
            raise RuntimeError(f"verified manifest changed before training: {manifest_name}")
    training_manifest = json.loads((data / "training_manifest.json").read_text())
    if set(training_manifest) != {"protocol", "fit_inputs_manifest", "development_inputs_manifest",
                                  "fit_targets_manifest", "development_targets_manifest",
                                  "fit_prefix_targets_manifest", "sha256"}:
        raise RuntimeError("training manifest contains unexpected split references")
    if training_manifest.get("protocol") != "R102_PREREGISTRATION_002":
        raise RuntimeError("training manifest protocol mismatch")
    if "confirmation" in json.dumps(training_manifest).lower():
        raise RuntimeError("training manifest unexpectedly mentions confirmation")
    for manifest_name, digest in training_manifest["sha256"].items():
        if sha(data / manifest_name) != digest:
            raise RuntimeError(f"split manifest changed after label verification: {manifest_name}")

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=False)
    endpoint_dir = out / "endpoint"
    prefix_dir = out / "prefix"
    endpoint_dir.mkdir()
    prefix_dir.mkdir()
    started = time.monotonic()
    wall_started = time.perf_counter()
    fit_records = load_records(data, "fit", include_prefix=True)
    dev_records = load_records(data, "development", include_prefix=False)
    positives = np.zeros(len(PROPERTIES), dtype=np.int64)
    total = 0
    for record in fit_records:
        positives += record["gold"].sum(axis=(0, 1))
        total += record["gold"].shape[0] * record["gold"].shape[1]
    if np.any(positives <= 0):
        raise RuntimeError("fit data lack a registered positive property")
    pos_weight = ((total - positives) / positives).astype(np.float32)
    results = []
    progress_path = out / "model_results.jsonl"
    budget_exhausted = False
    atomic_json(out / "progress.json", {"status": "RUNNING", "models_completed": 0,
                                         "expected_models": 2 * len(MODEL_SEEDS),
                                         "confirmation_files_read": False,
                                         "training_wall_seconds": 0.0})
    for seed in MODEL_SEEDS:
        for mode, destination in (("E", endpoint_dir), ("P", prefix_dir)):
            if time.monotonic() - started >= MAX_TRAIN_WALL_SECONDS:
                budget_exhausted = True
                break
            row = fit_one(mode, seed, fit_records, dev_records, pos_weight,
                          destination, started)
            results.append(row)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            atomic_json(out / "progress.json", {
                "status": "BUDGET_EXHAUSTED" if row["budget_hit"] else "RUNNING",
                "models_completed": len(results), "expected_models": 2 * len(MODEL_SEEDS),
                "last_completed_mode": mode, "last_completed_model_seed": seed,
                "confirmation_files_read": False,
                "training_wall_seconds": time.monotonic() - started,
            })
            if row["budget_hit"]:
                budget_exhausted = True
                break
        if budget_exhausted:
            break

    screen = {
        "protocol": "R102_PREREGISTRATION_002",
        "status": "BUDGET_EXHAUSTED" if budget_exhausted else "SCREEN_COMPLETE",
        "primary_candidate": "P",
        "control": "E",
        "models_completed": len(results),
        "expected_models": 2 * len(MODEL_SEEDS),
        "model_seeds": list(MODEL_SEEDS), "depths": list(DEPTHS),
        "max_training_wall_seconds": MAX_TRAIN_WALL_SECONDS,
        "training_wall_seconds": time.monotonic() - started,
        "pos_weight_from_fit_final_targets": pos_weight.tolist(),
        "input_verification_sha256": sha(data / "input_verification.json"),
        "prefix_verification_sha256": sha(data / "prefix_verification.json"),
        "data_verification_sha256": sha(data / "data_verification.json"),
        "model_results": results,
        "environment": {
            "python": sys.version, "torch": torch.__version__, "numpy": np.__version__,
            "platform": platform.platform(), "machine": platform.machine(),
            "visible_cpu_count": os.cpu_count(), "device": "cpu",
            "threads_intra": torch.get_num_threads(), "threads_inter": torch.get_num_interop_threads(),
            "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
            "cgroup_cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                              if Path("/sys/fs/cgroup/cpu.max").exists() else None,
        },
        "scoring_inputs_read": ["inputs_manifest_fit", "inputs_manifest_development",
                                "targets_manifest_fit", "targets_manifest_development",
                                "prefix_targets_manifest_fit", "fit/development data only"],
        "confirmation_files_read": False,
        "confirmation_paths_read": False,
        "confirmation_file_open_guard": "installed via sys.addaudithook",
        "wall_seconds_including_load_and_dev_timing": time.perf_counter() - wall_started,
    }

    if not budget_exhausted and len(results) == 2 * len(MODEL_SEEDS):
        summary = {mode: summarize_mode(results, mode) for mode in ("E", "P")}
        screen["summary"] = {mode: {str(depth): value for depth, value in mode_rows.items()}
                              for mode, mode_rows in summary.items()}
        qualifying = [depth for depth in DEPTHS if summary["P"][depth]["qualifies"]]
        if qualifying:
            chosen = min(qualifying, key=lambda depth: summary["P"][depth]["dev_full_route_p50_ns"])
            screen["status"] = "DEV_QUALIFIED"
            screen["chosen_depth"] = chosen
            checkpoints = []
            for row in results:
                if row["mode"] != "P":
                    continue
                checkpoints.append({"model_seed": row["model_seed"],
                                    "filename": f"prefix/{row['checkpoint']}",
                                    "sha256": row["checkpoint_sha256"],
                                    "thresholds": row["thresholds"][str(chosen)]})
            config = {"protocol": "R102_PREREGISTRATION_002", "mode": "P",
                      "selected_depth": chosen, "model_seeds": list(MODEL_SEEDS),
                      "checkpoints": checkpoints}
            (out / "selected_config.json").write_text(json.dumps(config, indent=2, sort_keys=True) + "\n")
        else:
            screen["status"] = "DEV_SCREEN_FAIL"
    (out / "development_screen.json").write_text(json.dumps(screen, indent=2, sort_keys=True) + "\n")
    atomic_json(out / "progress.json", {
        "status": screen["status"], "models_completed": len(results),
        "expected_models": 2 * len(MODEL_SEEDS),
        "confirmation_files_read": False,
        "training_wall_seconds": screen["training_wall_seconds"],
        "chosen_depth": screen.get("chosen_depth"),
    })
    print(json.dumps({"status": screen["status"], "models_completed": len(results),
                      "training_wall_seconds": screen["training_wall_seconds"],
                      "chosen_depth": screen.get("chosen_depth")}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--freeze", required=True)
    args = ap.parse_args()
    run(args.data, args.out, args.freeze)


if __name__ == "__main__":
    main()

