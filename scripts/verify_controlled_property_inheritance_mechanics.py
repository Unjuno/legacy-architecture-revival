#!/usr/bin/env python3
"""Run data-free generator/oracle mechanics fixtures in temporary storage."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import platform
import re
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts/generate_controlled_property_inheritance.py"
AUDITOR = ROOT / "scripts/audit_controlled_property_inheritance.py"
SPEC = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())


def run(command: list[str], expect: int) -> subprocess.CompletedProcess:
    result = subprocess.run(command, capture_output=True, text=True, check=False, cwd=ROOT)
    if result.returncode != expect:
        raise RuntimeError(
            f"command exit {result.returncode} != {expect}; stderr={result.stderr[-1500:]} stdout={result.stdout[-1500:]}"
        )
    return result


def write_world(path: Path, world: dict) -> None:
    path.write_text(json.dumps(world, sort_keys=True, separators=(",", ":")) + "\n")


def expected_audit_failure(tmp: Path, name: str, world: dict, expected_error: str) -> dict:
    input_path = tmp / f"negative_{name}.jsonl"
    report_path = tmp / f"negative_{name}_report.json"
    write_world(input_path, world)
    result = run([sys.executable, str(AUDITOR), "--input", str(input_path), "--report", str(report_path)], expect=2)
    report = json.loads(report_path.read_text())
    if report["status"] != "FAIL" or expected_error not in report["error_counts"]:
        raise RuntimeError(f"negative fixture {name} was not rejected for {expected_error}: {result.stdout}")
    return {"mutation": name, "expected_error": expected_error, "rejected": True}


def _symbol_inverse(seed: int, entity_count: int, kind: str, count: int) -> dict[int, int]:
    key = f"legacy-ar:controlled-property-inheritance:v1:symbols:{seed}:{entity_count}:{kind}"
    seed_value = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:16], "little")
    permutation = np.random.Generator(np.random.PCG64(seed_value)).permutation(count).tolist()
    return {surface_index: canonical_index for canonical_index, surface_index in enumerate(permutation)}


def main() -> int:
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    with tempfile.TemporaryDirectory(prefix="controlled-property-mechanics-") as name:
        tmp = Path(name)
        positive_files: list[Path] = []
        for seed in (11, 22):
            for partition in ("train", "development"):
                out = tmp / f"{seed}_{partition}.jsonl"
                run(
                    [
                        sys.executable,
                        str(GENERATOR),
                        "--partition",
                        partition,
                        "--seed",
                        str(seed),
                        "--count-override",
                        "2",
                        "--output",
                        str(out),
                    ],
                    expect=0,
                )
                positive_files.append(out)

        repeat_path = tmp / "11_train_repeat.jsonl"
        run(
            [
                sys.executable,
                str(GENERATOR),
                "--partition",
                "train",
                "--seed",
                "11",
                "--count-override",
                "2",
                "--output",
                str(repeat_path),
            ],
            expect=0,
        )
        deterministic = (positive_files[0].read_bytes() == repeat_path.read_bytes())
        if not deterministic:
            raise RuntimeError("same generator key did not reproduce byte-identical fixture")

        positive_report_path = tmp / "positive_report.json"
        run(
            [sys.executable, str(AUDITOR), "--input", *map(str, positive_files), "--report", str(positive_report_path)],
            expect=0,
        )
        positive = json.loads(positive_report_path.read_text())
        if positive["status"] != "PASS" or positive["totals"]["worlds"] != 8:
            raise RuntimeError("positive generator/oracle mechanics fixtures failed")

        sample = json.loads(positive_files[1].read_text().splitlines()[0])
        negatives = []

        mutation = copy.deepcopy(sample)
        mutation["annotations"]["facts"][0]["relation"] = "unknown_relation"
        negatives.append(expected_audit_failure(tmp, "relation", mutation, "surface_annotation_mismatch"))

        mutation = copy.deepcopy(sample)
        mutation["annotations"]["answers"][0]["answer"] = "value_99"
        negatives.append(expected_audit_failure(tmp, "answer", mutation, "unknown_answer_symbol"))

        mutation = copy.deepcopy(sample)
        mutation["annotations"]["answers"][0]["proof_fact_ids"] = ["f999", "f998"]
        negatives.append(expected_audit_failure(tmp, "support_id", mutation, "proof_not_exact_ordered_path"))

        mutation = copy.deepcopy(sample)
        mutation["partition"] = "train"
        negatives.append(expected_audit_failure(tmp, "partition", mutation, "wrong_partition_template"))

        mutation = copy.deepcopy(sample)
        property_fact = next(f for f in mutation["annotations"]["facts"] if f["relation"] == "has_property")
        property_fact["template_id"] = "has_property:development:3"
        negatives.append(expected_audit_failure(tmp, "template_family", mutation, "wrong_development_template"))

        mutation = copy.deepcopy(sample)
        mutation["world_id"] = "not-the-registered-world-id"
        negatives.append(expected_audit_failure(tmp, "world_id", mutation, "world_id_mismatch"))

        mutation = copy.deepcopy(sample)
        fact = next(f for f in mutation["annotations"]["facts"] if f["relation"] == "instance_of")
        entity_index = int(fact["subject"].split("_")[1])
        entity_inverse = _symbol_inverse(mutation["seed"], mutation["scale"]["entities"], "entity", mutation["scale"]["entities"])
        category_count = mutation["scale"]["categories"]
        category_inverse = _symbol_inverse(mutation["seed"], mutation["scale"]["entities"], "category", category_count)
        canonical_entity = entity_inverse[entity_index]
        old_category = fact["object"]
        replacement = None
        for surface_i in range(category_count):
            candidate = f"category_{surface_i:02d}"
            canonical_category = category_inverse[surface_i]
            if (canonical_entity + canonical_category) % 4 != 2 and candidate != old_category:
                replacement = candidate
                break
        if replacement is None:
            raise RuntimeError("could not construct a composition-cell negative fixture")
        fact["object"] = replacement
        fact_index = fact["input_index"]
        mutation["inputs"]["story"][fact_index] = mutation["inputs"]["story"][fact_index].replace(old_category, replacement)
        negatives.append(expected_audit_failure(tmp, "composition_cell", mutation, "entity_category_cell_leak"))

    child_usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    report = {
        "status": "PASS_MECHANICS_ONLY",
        "study_id": SPEC["study_id"],
        "scope": "tiny temporary train/development mechanics fixtures only; no registered train/dev/confirmation dataset generated",
        "positive": {
            "worlds": positive["totals"]["worlds"],
            "facts": positive["totals"]["facts"],
            "queries": positive["totals"]["queries"],
            "cross_seed_partition_scale_cells": "audit passed",
            "same_key_byte_reproducibility": deterministic,
        },
        "negative_fixture_count": len(negatives),
        "negative_fixtures": negatives,
        "resources": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "numpy": np.__version__,
            "torch_used": False,
            "model_weights_downloaded_or_loaded": False,
            "parent_wall_seconds": round(time.perf_counter() - started_wall, 6),
            "parent_cpu_seconds": round(time.process_time() - started_cpu, 6),
            "child_user_cpu_seconds": round(child_usage.ru_utime, 6),
            "child_system_cpu_seconds": round(child_usage.ru_stime, 6),
            "child_peak_rss_kib": int(child_usage.ru_maxrss),
        },
        "data_boundary": {
            "confirmation_dataset_generated": False,
            "registered_train_or_development_dataset_generated": False,
            "babi_archive_read": False,
            "H1": "NOT_RUN",
            "H2": "NOT_RUN",
            "H3": "NOT_RUN",
        },
        "next_gates": [
            "freeze and commit generator/auditor/mechanics runner",
            "download and verify pinned model files; data-free load and inference profile",
            "re-estimate dataset counts and full-cycle CPU/disk budget before registered train/dev generation",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
