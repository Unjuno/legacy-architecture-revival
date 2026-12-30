#!/usr/bin/env python3
"""Record clean-commit code/environment hashes before R102 data generation."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "experiments/faustus_r102/__init__.py",
    "experiments/faustus_r102/common.py",
    "experiments/faustus_r102/generate.py",
    "experiments/faustus_r102/metrics.py",
    "experiments/faustus_r102/model.py",
    "experiments/faustus_r102/route.py",
    "experiments/faustus_r102/train.py",
    "experiments/faustus_r102/confirm.py",
    "experiments/faustus_r102/score.py",
    "experiments/faustus_minimal/marker_states.py",
    "experiments/faustus_r21b/factored.py",
    "experiments/faustus_r21c/run.py",
    "research/R102_PREREGISTRATION_001.md",
    "research/R102_FAUSTUS_PATH_GNN_H3_DESIGN_DRAFT.md",
    "requirements.txt",
    "scripts/freeze_faustus_r102_code.py",
    "scripts/verify_faustus_r102.py",
    "scripts/label_faustus_r102.py",
    "scripts/smoke_faustus_r102_mechanics.py",
    "scripts/r102_m0_memory_worker.py",
    "scripts/r102_gnn_memory_worker.py",
    "scripts/r102_cold_start_probe.py",
    "scripts/r102_thread_sensitivity.py",
)


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(output: Path):
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
    if status.strip():
        raise RuntimeError("code freeze requires a clean worktree")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    manifest = {
        "protocol": "research/R102_PREREGISTRATION_001.md",
        "git_commit": commit,
        "code_sha256": {name: sha(ROOT / name) for name in FILES},
        "python": sys.version,
        "numpy": np.__version__,
        "torch": torch.__version__,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cuda_available": torch.cuda.is_available(),
        "visible_cpu_count": __import__("os").cpu_count(),
        "measurement_device": "cpu",
        "registered_primary_threads": {"intra_op": 1, "inter_op": 1},
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"status": "FROZEN", "commit": commit,
                      "files": len(FILES), "output": str(output)}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    freeze(Path(args.out))


if __name__ == "__main__":
    main()
