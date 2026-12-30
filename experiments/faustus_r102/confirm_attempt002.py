"""Target-free one-time confirmation pass for R102 attempt 002."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from experiments.faustus_r102.generate import verify_freeze
from experiments.faustus_r102.route import load_model, run_gnn_file, run_m0_file

ROOT = Path(__file__).resolve().parents[2]
MODEL_SEEDS = (104001, 104003, 104007, 104009, 104011)
REPEATS = 10


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_bytes(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"),
                        ensure_ascii=False) + "\n").encode()


def atomic_json(path: Path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, path)


def install_target_file_guard():
    """Confirmation inference must not open gold targets or prefix labels."""
    def guard(event, args):
        if event != "open" or not args:
            return
        name = args[0]
        if not isinstance(name, (str, bytes, os.PathLike)):
            return
        parts = tuple(part.lower() for part in Path(os.fsdecode(name)).parts)
        if any(part in {"targets", "prefix_targets"}
               or part.startswith("targets_manifest")
               or part.startswith("prefix_targets_manifest") for part in parts):
            raise PermissionError("R102 attempt-002 confirmation is forbidden to open target files")
    sys.addaudithook(guard)


def run(data_dir: str, models_dir: str, freeze_path: str, out_dir: str):
    install_target_file_guard()
    data, models, out = Path(data_dir), Path(models_dir), Path(out_dir)
    freeze = verify_freeze(freeze_path)
    if json.loads((data / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("attempt-002 data and confirmation freeze differ")
    data_audit = json.loads((data / "data_verification.json").read_text())
    if data_audit.get("status") != "PASS":
        raise RuntimeError("independent data and target audit must PASS before confirmation")
    screen_path = models / "development_screen.json"
    config_path = models / "selected_config.json"
    screen = json.loads(screen_path.read_text())
    config = json.loads(config_path.read_text())
    if screen.get("status") != "DEV_QUALIFIED" or config.get("mode") != "P":
        raise RuntimeError("confirmation requires a qualified P development screen")
    if config.get("model_seeds") != list(MODEL_SEEDS) or len(config.get("checkpoints", [])) != len(MODEL_SEEDS):
        raise RuntimeError("P checkpoint set differs from registration")
    selected_depth = int(config["selected_depth"])
    if selected_depth != screen.get("chosen_depth"):
        raise RuntimeError("selected depth differs from the qualified development screen")
    result_rows = [json.loads(line) for line in (models / "model_results.jsonl").read_text().splitlines()]
    lookup = {(row["mode"], row["model_seed"]): row for row in result_rows}
    expected_keys = {(mode, seed) for mode in ("E", "P") for seed in MODEL_SEEDS}
    if set(lookup) != expected_keys:
        raise RuntimeError("paired endpoint/prefix checkpoint set incomplete")
    if out.exists():
        raise FileExistsError(out)

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    out.mkdir(parents=True)
    pred_root = out / "predictions"
    (pred_root / "m0").mkdir(parents=True)
    for mode in ("E", "P"):
        for seed in MODEL_SEEDS:
            (pred_root / f"{mode.lower()}_seed_{seed}").mkdir(parents=True)
    input_manifest = json.loads((data / "inputs_manifest_confirmation.json").read_text())
    timing_path = out / "timings.jsonl"
    prediction_manifest_path = out / "predictions_manifest.jsonl"
    start_utc = datetime.now(timezone.utc).isoformat()
    prediction_rows = []
    timing_rows_written = 0
    progress_path = out / "progress.json"
    completed_graphs = 0
    atomic_json(progress_path, {"status": "RUNNING", "completed_graphs": 0,
                               "expected_graphs": len(input_manifest), "targets_read": False})

    models_loaded = {}
    thresholds = {}
    checkpoint_meta = {}
    for mode in ("E", "P"):
        for seed in MODEL_SEEDS:
            row = lookup[(mode, seed)]
            filename = f"{mode.lower()}/{row['checkpoint']}"
            checkpoint = models / filename
            if sha(checkpoint) != row["checkpoint_sha256"]:
                raise RuntimeError(f"checkpoint digest mismatch: {filename}")
            models_loaded[(mode, seed)] = load_model(checkpoint)
            thresholds[(mode, seed)] = row["thresholds"][str(selected_depth)]
            checkpoint_meta[(mode, seed)] = {"filename": filename,
                                              "sha256": row["checkpoint_sha256"]}
    configured_p = {row["model_seed"]: row for row in config["checkpoints"]}
    for seed in MODEL_SEEDS:
        row = lookup[("P", seed)]
        selected = configured_p[seed]
        if (selected["sha256"] != row["checkpoint_sha256"]
                or selected["filename"] != f"prefix/{row['checkpoint']}"
                or selected["thresholds"] != row["thresholds"][str(selected_depth)]):
            raise RuntimeError(f"P selected config checkpoint mismatch for seed={seed}")

    timer_rng = random.Random(75002)
    with timing_path.open("x", encoding="utf-8") as timing_stream:
        with prediction_manifest_path.open("x", encoding="utf-8") as prediction_stream:
            for item in input_manifest:
                input_path = data / item["path"]
                if sha(input_path) != item["sha256"]:
                    raise RuntimeError(f"confirmation input hash mismatch: {item['path']}")
                stem = input_path.name

                m0_output, _ = run_m0_file(input_path)  # fixed untimed warm-up/output
                m0_blob = canonical_bytes(m0_output)
                m0_rel = Path("predictions") / "m0" / stem
                (out / m0_rel).write_bytes(m0_blob)
                prediction_rows.append({"method": "M0", "seed": item["seed"],
                                        "nodes": item["nodes"], "degree": item["degree"],
                                        "path": m0_rel.as_posix(),
                                        "sha256": hashlib.sha256(m0_blob).hexdigest(),
                                        "bytes": len(m0_blob)})

                for mode in ("E", "P"):
                    for seed in MODEL_SEEDS:
                        model = models_loaded[(mode, seed)]
                        output, _ = run_gnn_file(input_path, model, selected_depth,
                                                 thresholds[(mode, seed)])
                        blob = canonical_bytes(output)
                        rel = Path("predictions") / f"{mode.lower()}_seed_{seed}" / stem
                        (out / rel).write_bytes(blob)
                        prediction_rows.append({"method": mode, "model_seed": seed,
                                                "seed": item["seed"], "nodes": item["nodes"],
                                                "degree": item["degree"], "path": rel.as_posix(),
                                                "sha256": hashlib.sha256(blob).hexdigest(),
                                                "bytes": len(blob)})

                for seed in MODEL_SEEDS:
                    for rep in range(REPEATS):
                        order = ["M0", "E", "P"]
                        timer_rng.shuffle(order)
                        for method in order:
                            if method == "M0":
                                _, timer = run_m0_file(input_path)
                            else:
                                _, timer = run_gnn_file(input_path, models_loaded[(method, seed)],
                                                         selected_depth, thresholds[(method, seed)])
                            timing_stream.write(json.dumps({"method": method, "model_seed": seed,
                                                            "seed": item["seed"], "nodes": item["nodes"],
                                                            "degree": item["degree"], "rep": rep,
                                                            "paired_order": order, **timer},
                                                           sort_keys=True) + "\n")
                            timing_rows_written += 1
                current_predictions = prediction_rows[-(1 + 2 * len(MODEL_SEEDS)):]
                for row in current_predictions:
                    prediction_stream.write(json.dumps(row, sort_keys=True) + "\n")
                timing_stream.flush()
                os.fsync(timing_stream.fileno())
                prediction_stream.flush()
                os.fsync(prediction_stream.fileno())
                completed_graphs += 1
                atomic_json(progress_path, {
                    "status": "RUNNING", "completed_graphs": completed_graphs,
                    "expected_graphs": len(input_manifest),
                    "prediction_rows": len(prediction_rows),
                    "timing_rows": timing_rows_written, "targets_read": False,
                })

    expected_predictions = len(input_manifest) * (1 + 2 * len(MODEL_SEEDS))
    expected_timings = len(input_manifest) * len(MODEL_SEEDS) * REPEATS * 3
    if len(prediction_rows) != expected_predictions or timing_rows_written != expected_timings:
        raise RuntimeError("confirmation predictions or timing rows incomplete")

    for model in models_loaded.values():
        del model
    try:
        affinity = sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    cpu_model = None
    for line in Path("/proc/cpuinfo").read_text(errors="ignore").splitlines():
        if line.lower().startswith("model name"):
            cpu_model = line.split(":", 1)[1].strip()
            break
    memory = {}
    cold_start = {}
    for mode in ("E", "P"):
        row = lookup[(mode, MODEL_SEEDS[0])]
        checkpoint = models / mode.lower() / row["checkpoint"]
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts/r102_cold_start_probe.py"),
             "--checkpoint", str(checkpoint)],
            capture_output=True, text=True, check=True,
        )
        cold_start[mode] = json.loads(completed.stdout)
    for method in ("M0", "E", "P"):
        command = [sys.executable, str(ROOT / "scripts/r102_attempt002_memory_worker.py"),
                   "--data", str(data), "--method", method]
        if method != "M0":
            command.extend(["--models", str(models)])
        completed = subprocess.run(command, capture_output=True, text=True, check=True)
        memory[method] = json.loads(completed.stdout)
    environment = {
        "started_utc": start_utc, "completed_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version, "torch": torch.__version__, "numpy": np.__version__,
        "platform": platform.platform(), "machine": platform.machine(),
        "cpu_model": cpu_model, "cpu_affinity": affinity, "visible_cpu_count": os.cpu_count(),
        "cgroup_cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                          if Path("/sys/fs/cgroup/cpu.max").exists() else None,
        "clock_governor": (Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
                           if Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").exists() else None),
        "device": "cpu", "threads_intra": torch.get_num_threads(),
        "threads_inter": torch.get_num_interop_threads(),
        "dtype": "float32", "batch_size": 1,
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
        "mkldnn_enabled": torch.backends.mkldnn.enabled,
        "selected_depth": selected_depth,
        "development_screen_sha256": sha(screen_path),
        "selected_config_sha256": sha(config_path),
        "model_results_sha256": sha(models / "model_results.jsonl"),
        "checkpoint_hashes": {f"{mode}_{seed}": checkpoint_meta[(mode, seed)]["sha256"]
                              for mode in ("E", "P") for seed in MODEL_SEEDS},
        "input_manifest_sha256": sha(data / "inputs_manifest_confirmation.json"),
        "targets_read": False, "timing_repetitions": REPEATS,
        "target_file_open_guard": "installed via sys.addaudithook",
        "timing_rows": timing_rows_written,
        "prediction_rows": len(prediction_rows),
        "process_isolated_peak_rss": memory,
        "fresh_process_import_and_checkpoint_load": cold_start,
        "development_screen_status": screen["status"],
    }
    (out / "environment.json").write_text(json.dumps(environment, indent=2, sort_keys=True) + "\n")
    (out / "development_screen.json").write_bytes((models / "development_screen.json").read_bytes())
    (out / "selected_config.json").write_bytes((models / "selected_config.json").read_bytes())
    (out / "code_freeze.json").write_bytes(Path(freeze_path).read_bytes())
    atomic_json(progress_path, {"status": "CONFIRMATION_PREDICTIONS_COMPLETE",
                                "completed_graphs": completed_graphs,
                                "expected_graphs": len(input_manifest),
                                "prediction_rows": len(prediction_rows),
                                "timing_rows": timing_rows_written, "targets_read": False})
    digest_lines = []
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS"):
        digest_lines.append(f"{sha(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(digest_lines) + "\n")
    print(json.dumps({"status": "CONFIRMATION_PREDICTIONS_COMPLETE",
                      "graphs": len(input_manifest), "prediction_rows": len(prediction_rows),
                      "timing_rows": timing_rows_written, "targets_read": False,
                      "out": str(out)}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--freeze", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    run(args.data, args.models, args.freeze, args.out)


if __name__ == "__main__":
    main()
