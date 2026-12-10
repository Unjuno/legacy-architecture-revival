"""Resume an interrupted R102 attempt-002 dev screen without retraining saved seeds."""
from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from experiments.faustus_r102 import train_attempt002 as frozen
from experiments.faustus_r102.generate import verify_freeze
from experiments.faustus_r102.model import RecurrentRelationalGNN
from experiments.faustus_r102.model_prefix import PrefixSupervisionView
from experiments.faustus_r102.route import run_gnn_file

RUN_START_UTC = "2026-12-08T00:11:53+00:00"
EXPECTED_KEYS = {(mode, seed) for seed in frozen.MODEL_SEEDS for mode in ("E", "P")}


def jsonl_rows(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def append_jsonl(path: Path, row):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def elapsed_from_original_start():
    start = datetime.fromisoformat(RUN_START_UTC).timestamp()
    return max(0.0, time.time() - start)


def restore_e_104007_postfit(data: Path, models: Path, fit_records, dev_records,
                             deadline_epoch: float):
    """Recompute only the missing dev postfit from the existing endpoint checkpoint."""
    checkpoint_path = models / "endpoint/e_seed_104007.pt"
    history_path = models / "endpoint/e_seed_104007_epochs.jsonl"
    if not checkpoint_path.is_file() or not history_path.is_file():
        raise RuntimeError("E seed 104007 training artifacts are incomplete")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    if checkpoint.get("model_seed") != 104007 or checkpoint.get("mode") != "E":
        raise RuntimeError("E seed 104007 checkpoint metadata mismatch")
    model = RecurrentRelationalGNN(hidden_dim=16)
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    histories = jsonl_rows(history_path)
    if len(histories) != 30:
        raise RuntimeError("E seed 104007 epoch log/checkpoint epoch mismatch")
    best_history = next((row for row in histories if row["epoch"] == checkpoint.get("epochs")), None)
    if best_history is None or best_history["dev_mean_micro_f1_at_0_5"] != max(
            row["dev_mean_micro_f1_at_0_5"] for row in histories):
        raise RuntimeError("E seed 104007 checkpoint epoch is not the logged best epoch")
    postfit_started = time.perf_counter()
    prob_rows = frozen.dev_probabilities(model, dev_records)
    # Keep the argument order identical to fit_one's frozen implementation.
    thresholds = frozen.choose_property_thresholds({
        depth: [(probs, record["gold"]) for record, probs in values]
        for depth, values in prob_rows.items()
    })
    metrics = frozen.score_dev(prob_rows, thresholds)
    timing_rows = {depth: [] for depth in frozen.DEPTHS}
    timer_rng = random.Random(104007 + 100003)
    for record in dev_records:
        if time.time() >= deadline_epoch:
            raise TimeoutError("original attempt-002 cap reached during E104007 postfit recovery")
        depths = list(frozen.DEPTHS)
        timer_rng.shuffle(depths)
        for depth in depths:
            run_gnn_file(record["input_path"], model, depth, thresholds[depth])
        for rep in range(5):
            depths = list(frozen.DEPTHS)
            timer_rng.shuffle(depths)
            for depth in depths:
                _, timer = run_gnn_file(record["input_path"], model, depth, thresholds[depth])
                timing_rows[depth].append({"seed": record["seed"], "cell": record["cell"],
                                           "rep": rep, "full_ns": timer["full_ns"]})
    row = {
        "mode": "E", "model_seed": 104007, "best_epoch": checkpoint["epochs"],
        "best_dev_checkpoint_score": best_history["dev_mean_micro_f1_at_0_5"],
        "training_seconds": None,
        "training_seconds_status": "UNKNOWN_PROCESS_EXIT_PREVENTED_DURABLE_ROW",
        "postfit_recovery_seconds": time.perf_counter() - postfit_started,
        "budget_hit": False, "checkpoint": checkpoint_path.name,
        "checkpoint_sha256": frozen.sha(checkpoint_path),
        "thresholds": {str(k): v for k, v in thresholds.items()},
        "dev_metrics": {str(k): {f"{n}_{d}": v for (n, d), v in cells.items()}
                        for k, cells in metrics.items()},
        "dev_timing_rows": {str(k): v for k, v in timing_rows.items()},
        "selection": {str(k): v for k, v in frozen.selection_metrics(metrics).items()},
        "history": histories,
        "train_elapsed_total_seconds": None,
        "postfit_recovered_from_saved_checkpoint": True,
    }
    return row


def fit_without_overwriting_partial(mode, seed, fit_records, dev_records, pos_weight,
                                    canonical_dir, models_root, start_monotonic):
    """Keep any interrupted attempt immutable; replay it in a fresh subdirectory."""
    stem = f"{mode.lower()}_seed_{seed}"
    old_epoch_log = canonical_dir / f"{stem}_epochs.jsonl"
    old_partial = canonical_dir / f"{stem}.partial.pt"
    old_final = canonical_dir / f"{stem}.pt"
    has_prior_artifacts = old_epoch_log.exists() or old_partial.exists() or old_final.exists()
    destination = canonical_dir
    replay_dir = None
    replay_index = None
    if has_prior_artifacts:
        replay_parent = models_root / "continuation_replays"
        replay_parent.mkdir(exist_ok=True)
        replay_index = 1
        while (replay_parent / f"{mode.lower()}_seed_{seed}_replay_{replay_index:03d}").exists():
            replay_index += 1
        replay_root = replay_parent / f"{mode.lower()}_seed_{seed}_replay_{replay_index:03d}"
        replay_dir = replay_root / mode.lower()
        replay_dir.mkdir(parents=True)
        destination = replay_dir
    row = frozen.fit_one(mode, seed, fit_records, dev_records, pos_weight,
                         destination, start_monotonic)
    new_epoch_log = destination / f"{stem}_epochs.jsonl"
    new_checkpoint = destination / row["checkpoint"]

    if old_epoch_log.exists():
        old_rows = jsonl_rows(old_epoch_log)
        new_rows = row["history"]
        if len(old_rows) > len(new_rows):
            raise RuntimeError(f"replay for {mode}/{seed} is shorter than its preserved partial history")
        keys = ("epoch", "fit_loss_mean", "dev_mean_micro_f1_at_0_5")
        for old, new in zip(old_rows, new_rows):
            if old.get("mode") != mode or old.get("model_seed") != seed or any(old.get(k) != new.get(k) for k in keys):
                raise RuntimeError(f"deterministic replay diverged from preserved history for {mode}/{seed}")
    if old_partial.exists():
        prior = torch.load(old_partial, map_location="cpu", weights_only=False)
        if prior.get("model_seed") != seed or prior.get("mode") != mode:
            raise RuntimeError(f"preserved partial checkpoint metadata mismatch for {mode}/{seed}")
        prior_best = max(jsonl_rows(old_epoch_log),
                         key=lambda item: item["dev_mean_micro_f1_at_0_5"])
        if prior.get("epochs") != prior_best["epoch"]:
            raise RuntimeError(f"preserved partial checkpoint does not match the best epoch in its history for {mode}/{seed}")

    if replay_dir is not None:
        if old_final.exists():
            if frozen.sha(old_final) != frozen.sha(new_checkpoint):
                raise RuntimeError(f"canonical checkpoint already exists with different digest for {mode}/{seed}")
        else:
            shutil.copy2(new_checkpoint, old_final)
            if frozen.sha(old_final) != frozen.sha(new_checkpoint):
                raise RuntimeError(f"copied replay checkpoint digest mismatch for {mode}/{seed}")
        row["checkpoint_sha256"] = frozen.sha(old_final)
        row["checkpoint_replayed_from"] = new_checkpoint.relative_to(models_root).as_posix()
        row["replay_index"] = replay_index
        row["prior_partial_artifacts_preserved"] = True
    return row


def recover_saved_postfit(mode, seed, checkpoint_path, epoch_log_path, dev_records,
                          deadline_epoch):
    """Recover dev scoring/timing from a finished checkpoint whose row was not flushed."""
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    if checkpoint.get("model_seed") != seed or checkpoint.get("mode") != mode:
        raise RuntimeError(f"completed checkpoint metadata mismatch for {mode}/{seed}")
    histories = jsonl_rows(epoch_log_path)
    if not histories:
        raise RuntimeError(f"completed checkpoint has no epoch history for {mode}/{seed}")
    best = max(histories, key=lambda item: item["dev_mean_micro_f1_at_0_5"])
    if checkpoint.get("epochs") != best["epoch"]:
        raise RuntimeError(f"checkpoint best epoch differs from its history for {mode}/{seed}")
    model = PrefixSupervisionView(hidden_dim=16) if mode == "P" else RecurrentRelationalGNN(hidden_dim=16)
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    started = time.perf_counter()
    prob_rows = frozen.dev_probabilities(model, dev_records)
    thresholds = frozen.choose_property_thresholds({
        depth: [(probs, record["gold"]) for record, probs in rows]
        for depth, rows in prob_rows.items()
    })
    metrics = frozen.score_dev(prob_rows, thresholds)
    timing_rows = {depth: [] for depth in frozen.DEPTHS}
    timer_rng = random.Random(seed + (200003 if mode == "P" else 100003))
    for record in dev_records:
        if time.time() >= deadline_epoch:
            raise TimeoutError(f"original cap reached during saved-checkpoint postfit recovery for {mode}/{seed}")
        depths = list(frozen.DEPTHS)
        timer_rng.shuffle(depths)
        for depth in depths:
            run_gnn_file(record["input_path"], model, depth, thresholds[depth])
        for rep in range(5):
            depths = list(frozen.DEPTHS)
            timer_rng.shuffle(depths)
            for depth in depths:
                _, timer = run_gnn_file(record["input_path"], model, depth, thresholds[depth])
                timing_rows[depth].append({"seed": record["seed"], "cell": record["cell"],
                                           "rep": rep, "full_ns": timer["full_ns"]})
    row = {
        "mode": mode, "model_seed": seed, "best_epoch": checkpoint["epochs"],
        "best_dev_checkpoint_score": best["dev_mean_micro_f1_at_0_5"],
        "training_seconds": None,
        "training_seconds_status": "UNKNOWN_PROCESS_EXIT_PREVENTED_DURABLE_ROW",
        "postfit_recovery_seconds": time.perf_counter() - started,
        "budget_hit": False, "checkpoint": checkpoint_path.name,
        "checkpoint_sha256": frozen.sha(checkpoint_path),
        "thresholds": {str(k): v for k, v in thresholds.items()},
        "dev_metrics": {str(k): {f"{n}_{d}": v for (n, d), v in cells.items()}
                        for k, cells in metrics.items()},
        "dev_timing_rows": {str(k): v for k, v in timing_rows.items()},
        "selection": {str(k): v for k, v in frozen.selection_metrics(metrics).items()},
        "history": [{k: item[k] for k in ("epoch", "fit_loss_mean", "dev_mean_micro_f1_at_0_5")}
                    for item in histories],
        "train_elapsed_total_seconds": None,
        "postfit_recovered_from_saved_checkpoint": True,
    }
    return row


def completed_unrecorded_checkpoint(models, mode, seed):
    stem = f"{mode.lower()}_seed_{seed}.pt"
    canonical = models / ("endpoint" if mode == "E" else "prefix") / stem
    candidates = []
    if canonical.is_file():
        candidates.append((canonical, canonical.with_name(f"{mode.lower()}_seed_{seed}_epochs.jsonl")))
    replay_root = models / "continuation_replays"
    if replay_root.exists():
        for checkpoint in sorted(replay_root.glob(f"{mode.lower()}_seed_{seed}_replay_*/{mode.lower()}/{stem}")):
            candidates.append((checkpoint, checkpoint.with_name(f"{mode.lower()}_seed_{seed}_epochs.jsonl")))
    return next(((ckpt, history) for ckpt, history in candidates if ckpt.is_file() and history.is_file()), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--freeze", required=True)
    args = ap.parse_args()
    data, models, freeze_path = Path(args.data), Path(args.models), Path(args.freeze)

    frozen.install_confirmation_file_guard()
    frozen.configure_cpu()
    freeze = verify_freeze(str(freeze_path))
    if json.loads((data / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("attempt-002 data/source freeze mismatch")
    for name in ("input_verification.json", "prefix_verification.json", "data_verification.json"):
        if json.loads((data / name).read_text()).get("status") != "PASS":
            raise RuntimeError(f"required independent audit is not PASS: {name}")
    pid_rows = os.popen("ps -eo args").read()
    if "python -m experiments.faustus_r102.train_attempt002 " in pid_rows:
        raise RuntimeError("original trainer is still active; refusing concurrent continuation")

    start_epoch = datetime.fromisoformat(RUN_START_UTC).timestamp()
    elapsed = elapsed_from_original_start()
    if elapsed >= frozen.MAX_TRAIN_WALL_SECONDS:
        raise RuntimeError("original attempt-002 22,000 s wall cap has already elapsed")
    deadline_epoch = start_epoch + frozen.MAX_TRAIN_WALL_SECONDS
    start_monotonic = time.monotonic() - elapsed
    result_path = models / "model_results.jsonl"
    results = jsonl_rows(result_path)
    keys = [(row["mode"], row["model_seed"]) for row in results]
    if len(keys) != len(set(keys)) or not set(keys) <= EXPECTED_KEYS:
        raise RuntimeError("existing result rows contain duplicates or unregistered keys")
    if {row["model_seed"] for row in results if row["mode"] == "E"} < {104001, 104003}:
        raise RuntimeError("expected durable E seed rows are absent")

    continuation_log = models / "continuation_progress.jsonl"
    append_jsonl(continuation_log, {
        "event": "CONTINUATION_START", "utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_from_original_start_seconds": elapsed,
        "original_wall_cap_seconds": frozen.MAX_TRAIN_WALL_SECONDS,
        "existing_result_keys": [list(key) for key in keys],
        "confirmation_files_read": False,
    })
    fit_records = frozen.load_records(data, "fit", include_prefix=True)
    dev_records = frozen.load_records(data, "development", include_prefix=False)
    positives = np.zeros(len(frozen.PROPERTIES), dtype=np.int64)
    total = 0
    for record in fit_records:
        positives += record["gold"].sum(axis=(0, 1))
        total += record["gold"].shape[0] * record["gold"].shape[1]
    if np.any(positives <= 0):
        raise RuntimeError("fit data lack a registered positive property")
    pos_weight = ((total - positives) / positives).astype(np.float32)

    if ("E", 104007) not in {(r["mode"], r["model_seed"]) for r in results}:
        row = restore_e_104007_postfit(data, models, fit_records, dev_records, deadline_epoch)
        append_jsonl(result_path, row)
        results.append(row)
        append_jsonl(continuation_log, {
            "event": "POSTFIT_RECOVERED", "utc": datetime.now(timezone.utc).isoformat(),
            "mode": "E", "model_seed": 104007,
            "training_seconds": None,
            "selection": row["selection"],
            "checkpoint_sha256": row["checkpoint_sha256"],
            "confirmation_files_read": False,
        })

    dirs = {"E": models / "endpoint", "P": models / "prefix"}
    for seed in frozen.MODEL_SEEDS:
        for mode in ("E", "P"):
            if (mode, seed) in {(r["mode"], r["model_seed"]) for r in results}:
                continue
            if elapsed_from_original_start() >= frozen.MAX_TRAIN_WALL_SECONDS:
                append_jsonl(continuation_log, {
                    "event": "ORIGINAL_WALL_CAP_REACHED", "utc": datetime.now(timezone.utc).isoformat(),
                    "mode_not_started": mode, "seed_not_started": seed,
                    "confirmation_files_read": False,
                })
                break
            recovered = completed_unrecorded_checkpoint(models, mode, seed)
            if recovered is not None:
                checkpoint_path, history_path = recovered
                row = recover_saved_postfit(mode, seed, checkpoint_path, history_path,
                                            dev_records, deadline_epoch)
                canonical_checkpoint = dirs[mode] / checkpoint_path.name
                if checkpoint_path.resolve() != canonical_checkpoint.resolve():
                    if canonical_checkpoint.exists():
                        if frozen.sha(canonical_checkpoint) != frozen.sha(checkpoint_path):
                            raise RuntimeError(f"canonical checkpoint conflicts with recovered {mode}/{seed}")
                    else:
                        shutil.copy2(checkpoint_path, canonical_checkpoint)
                    row["checkpoint_replayed_from"] = checkpoint_path.relative_to(models).as_posix()
                    row["checkpoint_sha256"] = frozen.sha(canonical_checkpoint)
                append_jsonl(result_path, row)
                results.append(row)
                append_jsonl(continuation_log, {
                    "event": "POSTFIT_RECOVERED_FROM_COMPLETED_CHECKPOINT",
                    "utc": datetime.now(timezone.utc).isoformat(),
                    "mode": mode, "model_seed": seed, "training_seconds": None,
                    "best_epoch": row["best_epoch"],
                    "checkpoint_sha256": row["checkpoint_sha256"],
                    "result_keys_completed": len(results),
                    "confirmation_files_read": False,
                })
                continue
            row = fit_without_overwriting_partial(mode, seed, fit_records, dev_records,
                                                 pos_weight, dirs[mode], models,
                                                 start_monotonic)
            append_jsonl(result_path, row)
            results.append(row)
            append_jsonl(continuation_log, {
                "event": "MODEL_RESULT_DURABLE", "utc": datetime.now(timezone.utc).isoformat(),
                "mode": mode, "model_seed": seed,
                "training_seconds": row["training_seconds"], "budget_hit": row["budget_hit"],
                "checkpoint_sha256": row["checkpoint_sha256"],
                "result_keys_completed": len(results), "expected_result_keys": len(EXPECTED_KEYS),
                "confirmation_files_read": False,
            })
            if row["budget_hit"]:
                break
        if elapsed_from_original_start() >= frozen.MAX_TRAIN_WALL_SECONDS or (results and results[-1].get("budget_hit")):
            break

    if len(results) != len(EXPECTED_KEYS) or elapsed_from_original_start() >= frozen.MAX_TRAIN_WALL_SECONDS:
        frozen.atomic_json(models / "continuation_status.json", {
            "status": "INTERRUPTED_INCOMPLETE" if elapsed_from_original_start() < frozen.MAX_TRAIN_WALL_SECONDS else "BUDGET_EXHAUSTED",
            "result_rows": len(results), "expected_result_rows": len(EXPECTED_KEYS),
            "elapsed_from_original_start_seconds": elapsed_from_original_start(),
            "max_wall_seconds": frozen.MAX_TRAIN_WALL_SECONDS,
            "confirmation_files_read": False,
        })
        return

    summary = {mode: frozen.summarize_mode(results, mode) for mode in ("E", "P")}
    screen = {
        "protocol": "R102_PREREGISTRATION_002", "status": "SCREEN_COMPLETE",
        "primary_candidate": "P", "control": "E", "models_completed": len(results),
        "expected_models": len(EXPECTED_KEYS), "model_seeds": list(frozen.MODEL_SEEDS),
        "depths": list(frozen.DEPTHS), "max_training_wall_seconds": frozen.MAX_TRAIN_WALL_SECONDS,
        "elapsed_from_original_start_seconds": elapsed_from_original_start(),
        "summary": {mode: {str(depth): value for depth, value in rows.items()}
                    for mode, rows in summary.items()},
        "model_results": results,
        "confirmation_files_read": False, "confirmation_paths_read": False,
        "postfit_time_missing_for": [
            [row["mode"], row["model_seed"]] for row in results
            if row.get("training_seconds_status") == "UNKNOWN_PROCESS_EXIT_PREVENTED_DURABLE_ROW"],
        "scoring_inputs_read": ["fit and development inputs and targets only"],
    }
    qualifying = [depth for depth in frozen.DEPTHS if summary["P"][depth]["qualifies"]]
    if qualifying:
        chosen = min(qualifying, key=lambda depth: summary["P"][depth]["dev_full_route_p50_ns"])
        screen["status"] = "DEV_QUALIFIED"
        screen["chosen_depth"] = chosen
        config = {"protocol": "R102_PREREGISTRATION_002", "mode": "P",
                  "selected_depth": chosen, "model_seeds": list(frozen.MODEL_SEEDS),
                  "checkpoints": [{"model_seed": row["model_seed"],
                                   "filename": f"prefix/{row['checkpoint']}",
                                   "sha256": row["checkpoint_sha256"],
                                   "thresholds": row["thresholds"][str(chosen)]}
                                  for row in results if row["mode"] == "P"]}
        frozen.atomic_json(models / "selected_config.json", config)
    else:
        screen["status"] = "DEV_SCREEN_FAIL"
    target = models / "development_screen.json"
    if target.exists():
        raise FileExistsError("development_screen.json already exists; preserve it and inspect first")
    frozen.atomic_json(target, screen)
    frozen.atomic_json(models / "continuation_status.json", {
        "status": screen["status"], "result_rows": len(results),
        "elapsed_from_original_start_seconds": elapsed_from_original_start(),
        "confirmation_files_read": False,
    })
    append_jsonl(continuation_log, {
        "event": "DEVELOPMENT_SCREEN_FINAL", "utc": datetime.now(timezone.utc).isoformat(),
        "status": screen["status"], "summary": screen["summary"],
        "confirmation_files_read": False,
    })
    print(json.dumps({"status": screen["status"], "results": len(results),
                      "elapsed_from_original_start_seconds": elapsed_from_original_start(),
                      "confirmation_files_read": False}, indent=2))


if __name__ == "__main__":
    main()
