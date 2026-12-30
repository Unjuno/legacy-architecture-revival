#!/usr/bin/env python3
"""Profile full-count synthetic generation/audit without retaining profile data."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import resource
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "experiments/controlled_property_inheritance/study_spec_001.json"
GENERATOR_PATH = ROOT / "scripts/generate_controlled_property_inheritance.py"
AUDITOR_PATH = ROOT / "scripts/audit_controlled_property_inheritance.py"
PROFILE_SEED = 909090
COUNTS = {"train": 2000, "development": 200, "confirmation": 500}


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_report(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report_path = args.report.resolve()
    if report_path.exists():
        parser.error(f"refusing to overwrite report: {report_path}")

    gen = load_module("profile_only_property_generator", GENERATOR_PATH)
    audit = load_module("profile_only_property_auditor", AUDITOR_PATH)
    registered_seeds = list(audit.SPEC["partition_seeds"])
    if PROFILE_SEED in registered_seeds:
        raise RuntimeError("profile-only seed collides with registered seed list")
    if gen.SPEC != audit.SPEC:
        raise RuntimeError("generator and auditor loaded different study specifications")
    audit.SPEC["partition_seeds"] = registered_seeds + [PROFILE_SEED]

    phase_rows = []
    outcome = "PASS_GENERATOR_AUDIT_PROFILE_ONLY"
    error = None
    temp_root = None
    audit_result = None
    total_wall_start = time.perf_counter()
    total_cpu_start = time.process_time()
    try:
        with tempfile.TemporaryDirectory(prefix="legacy-ar-profile-only-909090-") as temp_name:
            temp_root = Path(temp_name)
            paths = []
            for partition, count in COUNTS.items():
                output = temp_root / f"profile_only_seed_{PROFILE_SEED}_{partition}.jsonl"
                wall_start = time.perf_counter()
                cpu_start = time.process_time()
                generated = gen.build_dataset_partition(
                    partition, PROFILE_SEED, output, count_override=count
                )
                cpu = time.process_time() - cpu_start
                wall = time.perf_counter() - wall_start
                worlds_per_scale = count // len(gen.SCALE_ROWS)
                if generated["world_count"] != count:
                    raise RuntimeError(f"wrong generated world count for {partition}")
                phase_rows.append(
                    {
                        "phase": f"generate_{partition}",
                        "worlds": count,
                        "worlds_per_scale": worlds_per_scale,
                        "process_cpu_seconds": cpu,
                        "wall_seconds": wall,
                        "file_bytes": output.stat().st_size,
                        "file_sha256": generated["sha256"],
                    }
                )
                paths.append(output)

            wall_start = time.perf_counter()
            cpu_start = time.process_time()
            audit_result = audit.audit_files(paths)
            cpu = time.process_time() - cpu_start
            wall = time.perf_counter() - wall_start
            expected_worlds = sum(COUNTS.values())
            if audit_result["status"] != "PASS":
                raise RuntimeError(f"independent audit failed: {audit_result['error_counts']}")
            if audit_result["totals"]["worlds"] != expected_worlds:
                raise RuntimeError("independent audit reported wrong total world count")
            if audit_result["worlds_by_partition"] != COUNTS:
                raise RuntimeError("independent audit reported wrong partition counts")
            if audit_result["totals"]["errors"] != 0:
                raise RuntimeError("independent audit reported errors")
            phase_rows.append(
                {
                    "phase": "independent_audit_all_partitions",
                    "worlds": sum(COUNTS.values()),
                    "process_cpu_seconds": cpu,
                    "wall_seconds": wall,
                    "status": audit_result["status"],
                    "totals": audit_result["totals"],
                    "worlds_by_partition": audit_result["worlds_by_partition"],
                    "worlds_by_entity_scale": audit_result["worlds_by_entity_scale"],
                    "error_counts": audit_result["error_counts"],
                    "input_hashes": [
                        {"sha256": row["sha256"], "bytes": row["bytes"]}
                        for row in audit_result["input_file_hashes"]
                    ],
                }
            )
            for path in paths:
                path.unlink()
            temp_root.rmdir()
            temp_root = None
    except Exception as exc:  # Archive failures as well as successful profiles.
        outcome = "FAIL_PROFILE_MECHANICS"
        error = f"{type(exc).__name__}: {exc}"

    total_cpu = time.process_time() - total_cpu_start
    total_wall = time.perf_counter() - total_wall_start
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = {
        "status": outcome,
        "profile_only": True,
        "registered_task_data_generated": False,
        "registered_seed_used": False,
        "registered_seed_list": registered_seeds,
        "profile_seed": PROFILE_SEED,
        "model_weights_loaded_or_invoked": False,
        "predictions_or_task_accuracy_scored": False,
        "profile_data_retained": False,
        "partition_world_counts": COUNTS,
        "expected_total_worlds": sum(COUNTS.values()),
        "phases": phase_rows,
        "total_process_cpu_seconds": total_cpu,
        "total_wall_seconds": total_wall,
        "peak_process_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "child_user_cpu_seconds": child.ru_utime,
        "child_system_cpu_seconds": child.ru_stime,
        "temporary_directory_cleaned": temp_root is None or not temp_root.exists(),
        "error": error,
        "runtime": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "numpy": __import__("numpy").__version__,
        },
        "sha256": {
            "study_spec": sha256(SPEC_PATH),
            "generator": sha256(GENERATOR_PATH),
            "auditor": sha256(AUDITOR_PATH),
            "profile_script": sha256(Path(__file__).resolve()),
        },
        "command": f"python scripts/profile_controlled_property_generation_audit.py --report {args.report}",
        "audit_summary": None
        if audit_result is None
        else {
            "status": audit_result["status"],
            "totals": audit_result["totals"],
            "error_counts": audit_result["error_counts"],
        },
        "limitations": [
            "one nonregistered profile seed only",
            "resource profile only; no task-quality claims",
            "only generation and independent audit are measured",
            "H1/H2/H3 remain NOT_RUN",
        ],
    }
    write_report(report_path, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if outcome == "PASS_GENERATOR_AUDIT_PROFILE_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
