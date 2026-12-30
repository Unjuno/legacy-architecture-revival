"""Generate only fresh R102 attempt-002 serving inputs and audit sidecars."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from experiments.faustus_r102.generate import (
    FIT_DEV_CELLS, generate_graph, verify_freeze, write_blob,
)

FIT_SEEDS = tuple(range(101001, 101040, 2))
DEV_SEEDS = tuple(range(102001, 102020, 2))
CONFIRM_SEEDS = tuple(range(103001, 103040, 2))
CONFIRM_CELLS = FIT_DEV_CELLS + ((800, 32), (1600, 8))


def run(out_dir: str, freeze_path: str):
    freeze = verify_freeze(freeze_path)
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(freeze_path, root / "code_freeze.json")
    started = time.perf_counter()
    start_utc = datetime.now(timezone.utc).isoformat()
    manifests = {"inputs": [], "audit_metadata": []}
    splits = (("fit", FIT_SEEDS, FIT_DEV_CELLS),
              ("development", DEV_SEEDS, FIT_DEV_CELLS),
              ("confirmation", CONFIRM_SEEDS, CONFIRM_CELLS))
    for split, seeds, cells in splits:
        for seed in seeds:
            for n_nodes, degree in cells:
                request, audit = generate_graph(seed, n_nodes, degree)
                stem = f"s{seed}_n{n_nodes}_d{degree}.json"
                inp_rel = Path("inputs") / split / stem
                audit_rel = Path("audit_metadata") / split / stem
                inp_record = write_blob(root / inp_rel, request)
                audit_record = write_blob(root / audit_rel, audit)
                common = {"split": split, "seed": seed,
                          "nodes": n_nodes, "degree": degree}
                manifests["inputs"].append({**common, **inp_record,
                                            "path": inp_rel.as_posix()})
                manifests["audit_metadata"].append({**common, **audit_record,
                                                    "path": audit_rel.as_posix()})
    for name, rows in manifests.items():
        write_blob(root / f"{name}_manifest.json", rows)
        if name == "inputs":
            for split in ("fit", "development", "confirmation"):
                write_blob(root / f"inputs_manifest_{split}.json",
                           [row for row in rows if row["split"] == split])
    generation = {
        "started_utc": start_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "input_generation_wall_seconds": time.perf_counter() - started,
        "python": sys.version,
        "frozen_code_commit": freeze["git_commit"],
        "attempt": "R102_PREREGISTRATION_002",
        "target_generation": "separate label_attempt002.py; requires independent input audit PASS",
        "prefix_target_scope": "fit only; steps 1..15; no dev/confirmation prefix labels",
        "confirmation_model_access": "prohibited until development screen and hashes freeze",
    }
    write_blob(root / "generation_manifest.json", generation)
    print(json.dumps({"status": "INPUTS_GENERATED_AWAITING_AUDIT",
                      "inputs": len(manifests["inputs"]),
                      "audit_metadata": len(manifests["audit_metadata"]),
                      "generation_manifest": generation}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    run(args.out, args.freeze)


if __name__ == "__main__":
    main()
