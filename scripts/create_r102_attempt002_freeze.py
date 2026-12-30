#!/usr/bin/env python3
"""Create the commit-bound source manifest before R102 attempt-002 data."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "research/R102_ATTEMPT002_CODE_FREEZE_002.json"
FROZEN_PATHS = (
    "research/R102_PREREGISTRATION_002.md",
    "research/R102_PREREGISTRATION_002_AMENDMENT_001.md",
    "research/R102_PREREGISTRATION_002_AMENDMENT_002.md",
    "research/R102_PREREGISTRATION_002_AMENDMENT_003.md",
    "research/R102_ATTEMPT002_IMPLEMENTATION_AUDIT.md",
    "research/R102_ATTEMPT002_EXECUTION.md",
    "experiments/faustus_minimal/marker_states.py",
    "experiments/faustus_r102/common.py",
    "experiments/faustus_r102/generate.py",
    "experiments/faustus_r102/generate_attempt002.py",
    "experiments/faustus_r102/label_attempt002.py",
    "experiments/faustus_r102/metrics.py",
    "experiments/faustus_r102/model.py",
    "experiments/faustus_r102/model_prefix.py",
    "experiments/faustus_r102/prefix_targets.py",
    "experiments/faustus_r102/route.py",
    "experiments/faustus_r102/train_attempt002.py",
    "experiments/faustus_r102/confirm_attempt002.py",
    "experiments/faustus_r102/score_attempt002.py",
    "scripts/create_r102_attempt002_freeze.py",
    "scripts/profile_r102_attempt002_budget.py",
    "scripts/r102_attempt002_memory_worker.py",
    "scripts/r102_cold_start_probe.py",
    "scripts/verify_faustus_r102.py",
    "scripts/verify_r102_attempt002_generation_fixture.py",
    "scripts/verify_r102_attempt002_inputs.py",
    "scripts/verify_r102_prefix_targets.py",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"freeze already exists: {OUTPUT}")
    dirty = subprocess.check_output(["git", "status", "--porcelain"],
                                    cwd=ROOT, text=True).strip()
    if dirty:
        raise RuntimeError("create the freeze only from a clean committed source revision")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                     cwd=ROOT, text=True).strip()
    digests = {}
    for rel in FROZEN_PATHS:
        path = ROOT / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        digests[rel] = sha(path)
    manifest = {
        "protocol": "R102_PREREGISTRATION_002",
        "git_commit": commit,
        "code_sha256": digests,
        "source_file_count": len(digests),
        "freeze_method": "committed as a direct child of git_commit; source hashes are validated by experiments.faustus_r102.generate.verify_freeze",
        "benchmark_data_generated": False,
    }
    OUTPUT.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "FREEZE_MANIFEST_CREATED",
                      "source_commit": commit,
                      "source_file_count": len(digests),
                      "manifest": str(OUTPUT.relative_to(ROOT))}, indent=2))


if __name__ == "__main__":
    main()
