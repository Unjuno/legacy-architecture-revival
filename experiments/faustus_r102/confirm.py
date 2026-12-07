"""One-time R102 confirmation prediction/timing pass; never reads gold targets."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
import numpy as np

from experiments.faustus_r102.generate import verify_freeze
from experiments.faustus_r102.route import load_model, run_gnn_file, run_m0_file

ROOT = Path(__file__).resolve().parents[2]

MODEL_SEEDS = (94001, 94003, 94007, 94009, 94011)


def canonical_bytes(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def run(data_dir: str, model_dir: str, freeze_path: str, out_dir: str):
    root = Path(data_dir)
    models = Path(model_dir)
    out = Path(out_dir)
    freeze = verify_freeze(freeze_path)
    archived_freeze = json.loads((root / "code_freeze.json").read_text())
    if archived_freeze != freeze:
        raise RuntimeError("dataset freeze manifest does not match confirmation freeze")
    verification = json.loads((root / "data_verification.json").read_text())
    if verification.get("status") != "PASS":
        raise RuntimeError("independent data verification must PASS before confirmation")
    screen = json.loads((models / "development_screen.json").read_text())
    if screen.get("status") != "DEV_QUALIFIED":
        raise RuntimeError("confirmation requires a qualifying development screen")
    config = json.loads((models / "selected_config.json").read_text())
    screen_hash = hashlib.sha256((models / "development_screen.json").read_bytes()).hexdigest()
    config_hash = hashlib.sha256((models / "selected_config.json").read_bytes()).hexdigest()
    screen_payload = json.loads((models / "development_screen.json").read_text())
    if config.get("selected_depth") != screen_payload.get("chosen_depth"):
        raise RuntimeError("selected configuration does not match the development screen")
    if tuple(config["model_seeds"]) != MODEL_SEEDS:
        raise RuntimeError("selected model seed set differs from registration")
    if len(config["checkpoints"]) != len(MODEL_SEEDS):
        raise RuntimeError("incomplete selected checkpoint set")

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    out.mkdir(parents=True, exist_ok=False)
    (out / "predictions").mkdir()
    (out / "predictions" / "m0").mkdir()
    for seed in MODEL_SEEDS:
        (out / "predictions" / f"gnn_seed_{seed}").mkdir()
    (out / "code_freeze.json").write_bytes(Path(freeze_path).read_bytes())
    manifest = [row for row in json.loads((root / "inputs_manifest.json").read_text())
                if row["split"] == "confirmation"]
    timing_rows = []
    prediction_rows = []
    checkpoint_lookup = {row["model_seed"]: row for row in config["checkpoints"]}
    start_utc = datetime.now(timezone.utc).isoformat()
    cold_start = {}
    cold_t0 = time.perf_counter_ns()
    cold_probe = subprocess.run([sys.executable, str(ROOT / "scripts/r102_cold_start_probe.py"),
                                 "--checkpoint", str(models / config["checkpoints"][0]["filename"])],
                                capture_output=True, text=True, check=True)
    cold_start = json.loads(cold_probe.stdout)
    cold_start["fresh_process_wall_ns"] = time.perf_counter_ns() - cold_t0

    for model_seed in MODEL_SEEDS:
        checkpoint_info = checkpoint_lookup[model_seed]
        checkpoint_path = models / checkpoint_info["filename"]
        checkpoint_sha = hashlib.sha256(checkpoint_path.read_bytes()).hexdigest()
        if checkpoint_sha != checkpoint_info["sha256"]:
            raise RuntimeError(f"checkpoint hash mismatch: {checkpoint_path}")
        model = load_model(checkpoint_path)
        depth = int(config["selected_depth"])
        thresholds = checkpoint_info["thresholds"]
        for item in manifest:
            input_path = root / item["path"]
            if hashlib.sha256(input_path.read_bytes()).hexdigest() != item["sha256"]:
                raise RuntimeError(f"confirmation input hash mismatch: {input_path}")
            stem = input_path.name

            # One fixed untimed warm-up for each route/input/model pair.
            m0_warm, _ = run_m0_file(input_path)
            gnn_warm, _ = run_gnn_file(input_path, model, depth, thresholds)
            if model_seed == MODEL_SEEDS[0]:
                m0_blob = canonical_bytes(m0_warm)
                m0_path = Path("predictions") / "m0" / stem
                (out / m0_path).write_bytes(m0_blob)
                prediction_rows.append({"method": "M0", "seed": item["seed"], "nodes": item["nodes"],
                                        "degree": item["degree"], "path": m0_path.as_posix(),
                                        "sha256": sha(m0_blob), "bytes": len(m0_blob)})

            gnn_blob = canonical_bytes(gnn_warm)
            gnn_path = Path("predictions") / f"gnn_seed_{model_seed}" / stem
            (out / gnn_path).write_bytes(gnn_blob)
            prediction_rows.append({"method": "GNN", "model_seed": model_seed,
                                    "seed": item["seed"], "nodes": item["nodes"],
                                    "degree": item["degree"], "path": gnn_path.as_posix(),
                                    "sha256": sha(gnn_blob), "bytes": len(gnn_blob)})
            order_m0_first = (model_seed + item["seed"]) % 2 == 0
            for rep in range(10):
                order = ["M0", "GNN"] if (rep % 2 == 0) == order_m0_first else ["GNN", "M0"]
                for method in order:
                    if method == "M0":
                        _, timer = run_m0_file(input_path)
                    else:
                        _, timer = run_gnn_file(input_path, model, depth, thresholds)
                    timing_rows.append({"method": method, "model_seed": model_seed,
                                        "seed": item["seed"], "nodes": item["nodes"],
                                        "degree": item["degree"], "rep": rep,
                                        "paired_order": order, **timer})
            (out / "timings.json").write_text(json.dumps(timing_rows, indent=2) + "\n")
            (out / "predictions_manifest.json").write_text(json.dumps(prediction_rows, indent=2) + "\n")
        del model

    try:
        affinity = sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    cpu_model = None
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(errors="ignore").splitlines():
            if line.lower().startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    environment = {
        "started_utc": start_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "torch": torch.__version__,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_model": cpu_model,
        "cpu_affinity": affinity,
        "visible_cpu_count": os.cpu_count(),
        "cgroup_cpu_max": (Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                           if Path("/sys/fs/cgroup/cpu.max").exists() else None),
        "clock_governor": (Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
                           if Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").exists() else None),
        "device": "cpu",
        "threads_intra": torch.get_num_threads(),
        "threads_inter": torch.get_num_interop_threads(),
        "targets_read": False,
        "numpy": np.__version__,
        "dtype": "float32",
        "torch_backend_flags": {"deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
                                "mkldnn_enabled": torch.backends.mkldnn.enabled},
        "cold_start_ns": cold_start,
        "selected_depth": config["selected_depth"],
        "development_screen_sha256": screen_hash,
        "selected_config_sha256": config_hash,
        "checkpoint_hashes": {str(s): checkpoint_lookup[s]["sha256"] for s in MODEL_SEEDS},
        "code_commit": freeze["git_commit"],
    }
    m0_rss = subprocess.run([sys.executable, str(ROOT / "scripts/r102_m0_memory_worker.py"),
                             "--data", str(root)], capture_output=True, text=True, check=True)
    gnn_rss = subprocess.run([sys.executable, str(ROOT / "scripts/r102_gnn_memory_worker.py"),
                              "--data", str(root), "--models", str(models)],
                             capture_output=True, text=True, check=True)
    rss = {"M0": json.loads(m0_rss.stdout), "GNN": json.loads(gnn_rss.stdout),
           "scope": "process-isolated complete confirmation suite; not route-isolated per query"}
    sensitivity = subprocess.run([sys.executable, str(ROOT / "scripts/r102_thread_sensitivity.py"),
                                   "--data", str(root), "--models", str(models)],
                                  capture_output=True, text=True, check=True)
    sensitivity = json.loads(sensitivity.stdout)
    (out / "rss.json").write_text(json.dumps(rss, indent=2) + "\n")
    (out / "sensitivity_5_threads.json").write_text(json.dumps(sensitivity, indent=2) + "\n")
    (out / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    sums = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            sums.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(json.dumps({"status": "PREDICTIONS_FROZEN", "confirmation_graphs": len(manifest),
                      "model_seeds": len(MODEL_SEEDS), "prediction_files": len(prediction_rows),
                      "timing_rows": len(timing_rows), "targets_read": False}, indent=2))




def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--freeze", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run(args.data, args.models, args.freeze, args.out)


if __name__ == "__main__":
    main()
