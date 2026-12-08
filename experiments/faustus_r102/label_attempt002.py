"""Generate exact full targets and fit-only prefix labels after input audit."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from experiments.faustus_r102.common import load_request, m0_accepted, output_object
from experiments.faustus_r102.generate import write_blob
from experiments.faustus_r102.prefix_targets import cumulative_prefix_records
from experiments.faustus_r102.generate_attempt002 import (
    CONFIRM_CELLS, CONFIRM_SEEDS, DEV_SEEDS, FIT_DEV_CELLS, FIT_SEEDS,
)

MAX_PREFIX = 15


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(data_dir: str):
    root = Path(data_dir)
    started = time.perf_counter()
    started_utc = datetime.now(timezone.utc).isoformat()
    verification_path = root / "input_verification.json"
    if not verification_path.is_file():
        raise RuntimeError("pre-label input verification is missing")
    verification = json.loads(verification_path.read_text())
    if verification.get("status") != "PASS" or verification.get("input_labels_created") is not False:
        raise RuntimeError("pre-label input verification did not PASS")
    if verification.get("inputs_manifest_sha256") != sha(root / "inputs_manifest.json"):
        raise RuntimeError("input manifest changed after the pre-label audit")
    if ((root / "targets").exists() or (root / "prefix_targets").exists()
            or (root / "targets_manifest.json").exists()
            or (root / "prefix_targets_manifest.json").exists()
            or any((root / f"targets_manifest_{split}.json").exists()
                   for split in ("fit", "development", "confirmation"))):
        raise FileExistsError("attempt-002 targets already exist; refusing overwrite")

    expected = {}
    for split, seeds, cells in (("fit", FIT_SEEDS, FIT_DEV_CELLS),
                                ("development", DEV_SEEDS, FIT_DEV_CELLS),
                                ("confirmation", CONFIRM_SEEDS, CONFIRM_CELLS)):
        for seed in seeds:
            for n_nodes, degree in cells:
                stem = f"s{seed}_n{n_nodes}_d{degree}.json"
                expected[f"inputs/{split}/{stem}"] = (split, seed, n_nodes, degree)
    inputs = json.loads((root / "inputs_manifest.json").read_text())
    by_path = {row["path"]: row for row in inputs}
    if set(by_path) != set(expected) or len(inputs) != len(expected):
        raise RuntimeError("input manifest no longer matches the preregistered graph grid")

    target_rows = []
    prefix_rows = []
    progress_stream = (root / "label_generation_progress.jsonl").open("x", encoding="utf-8")
    for input_rel, (split, seed, n_nodes, degree) in sorted(expected.items()):
        input_path = root / input_rel
        item = by_path[input_rel]
        if sha(input_path) != item["sha256"]:
            raise RuntimeError(f"input digest mismatch after pre-label audit: {input_rel}")
        _, validated = load_request(input_path)
        if validated[0] != n_nodes or len(validated[2]) != 40:
            raise RuntimeError(f"input graph shape mismatch: {input_rel}")
        target = output_object(m0_accepted(validated))
        target_rel = Path("targets") / split / input_path.name
        target_rec = write_blob(root / target_rel, target)
        target_rows.append({"split": split, "seed": seed, "nodes": n_nodes,
                            "degree": degree, **target_rec,
                            "path": target_rel.as_posix()})
        progress = {"phase": "full_target_written", "input_path": input_rel,
                    "target_path": target_rel.as_posix(), "target_sha256": target_rec["sha256"]}

        if split == "fit":
            prefix = cumulative_prefix_records(validated, MAX_PREFIX)
            payload = {"input_path": input_rel, "max_steps": MAX_PREFIX,
                       "prefix": {str(step): [list(row) for row in records]
                                  for step, records in prefix.items()}}
            prefix_rel = Path("prefix_targets") / split / input_path.name
            prefix_rec = write_blob(root / prefix_rel, payload)
            prefix_rows.append({"split": split, "seed": seed, "nodes": n_nodes,
                                "degree": degree, "input_path": input_rel,
                                **prefix_rec, "path": prefix_rel.as_posix()})
            progress["prefix_path"] = prefix_rel.as_posix()
            progress["prefix_sha256"] = prefix_rec["sha256"]
        progress_stream.write(json.dumps(progress, sort_keys=True) + "\n")
        progress_stream.flush()
        os.fsync(progress_stream.fileno())
    progress_stream.close()

    write_blob(root / "targets_manifest.json", target_rows)
    write_blob(root / "prefix_targets_manifest.json", prefix_rows)
    for split in ("fit", "development", "confirmation"):
        write_blob(root / f"targets_manifest_{split}.json",
                   [row for row in target_rows if row["split"] == split])
    write_blob(root / "prefix_targets_manifest_fit.json", prefix_rows)
    training_manifest = {
        "protocol": "R102_PREREGISTRATION_002",
        "fit_inputs_manifest": "inputs_manifest_fit.json",
        "development_inputs_manifest": "inputs_manifest_development.json",
        "fit_targets_manifest": "targets_manifest_fit.json",
        "development_targets_manifest": "targets_manifest_development.json",
        "fit_prefix_targets_manifest": "prefix_targets_manifest_fit.json",
        "sha256": {
            name: sha(root / name) for name in (
                "inputs_manifest_fit.json", "inputs_manifest_development.json",
                "targets_manifest_fit.json", "targets_manifest_development.json",
                "prefix_targets_manifest_fit.json",
            )
        },
    }
    write_blob(root / "training_manifest.json", training_manifest)
    label_generation = {
        "protocol": "R102_PREREGISTRATION_002",
        "started_utc": started_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "label_generation_wall_seconds": time.perf_counter() - started,
        "python": sys.version,
        "platform": platform.platform(),
        "code_commit": json.loads((root / "code_freeze.json").read_text())["git_commit"],
        "input_verification_sha256": sha(verification_path),
        "input_manifest_sha256": sha(root / "inputs_manifest.json"),
        "targets_manifest_sha256": sha(root / "targets_manifest.json"),
        "prefix_targets_manifest_sha256": sha(root / "prefix_targets_manifest.json"),
        "split_manifest_sha256": {
            f"targets_manifest_{split}.json": sha(root / f"targets_manifest_{split}.json")
            for split in ("fit", "development", "confirmation")
        } | {"prefix_targets_manifest_fit.json": sha(root / "prefix_targets_manifest_fit.json")},
        "full_target_source": "common.m0_accepted, exact complete closure, all registered splits",
        "prefix_target_source": "prefix_targets.cumulative_prefix_records, fit only, steps 1..15",
        "prefix_targets_development": 0,
        "prefix_targets_confirmation": 0,
        "full_target_graphs": len(target_rows),
        "fit_prefix_graphs": len(prefix_rows),
        "independent_verifier_required": True,
    }
    write_blob(root / "label_generation_manifest.json", label_generation)
    print(json.dumps({"status": "LABELS_CREATED_AWAITING_INDEPENDENT_AUDIT",
                      "full_targets": len(target_rows),
                      "fit_prefix_targets": len(prefix_rows),
                      "development_prefix_targets": 0,
                      "confirmation_prefix_targets": 0,
                      "max_prefix_steps": MAX_PREFIX}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    run(args.data)


if __name__ == "__main__":
    main()
