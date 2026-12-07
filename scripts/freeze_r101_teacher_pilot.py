#!/usr/bin/env python3
"""Create the immutable pre-data source manifest for R101 pilot 001."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from experiments.r101_teacher_pilot.common import sha256_file

FILES = (
    "research/R101_TEACHER_DEPTH_PILOT_PREREG_001.md",
    "research/R101_TEACHER_DEPTH_PILOT_PREREG_001_AMENDMENT_001.md",
    "research/R101_TEACHER_DEPTH_PILOT_PREREG_001_AMENDMENT_002.md",
    "experiments/r101_teacher_pilot/__init__.py",
    "experiments/r101_teacher_pilot/common.py",
    "experiments/r101_teacher_pilot/generate_inputs.py",
    "experiments/r101_teacher_pilot/label_inputs.py",
    "experiments/r101_teacher_pilot/model.py",
    "experiments/r101_teacher_pilot/train.py",
    "experiments/r101_teacher_pilot/score.py",
    "scripts/smoke_r101_teacher_pilot.py",
    "scripts/verify_r101_teacher_pilot_results.py",
    "scripts/audit_r101_teacher_pilot_inputs.py",
    "scripts/audit_r101_teacher_pilot_labels.py",
    "scripts/freeze_r101_teacher_pilot.py",
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    status = subprocess.check_output(["git", "status", "--porcelain"], text=True)
    if status.strip():
        raise RuntimeError("commit all pilot source/protocol files before creating freeze")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    rows = [{"path": path, "sha256": sha256_file(path)} for path in FILES]
    manifest = {"study_id": "R101_TEACHER_DEPTH_PILOT_001", "git_commit": commit,
                "files": rows, "stage": "FROZEN_BEFORE_DATA"}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": manifest["stage"], "git_commit": commit,
                      "files": len(rows), "freeze_sha256": sha256_file(out)}, sort_keys=True))


if __name__ == "__main__":
    main()
