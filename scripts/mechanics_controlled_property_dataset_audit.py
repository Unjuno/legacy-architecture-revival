#!/usr/bin/env python3
"""Synthetic mechanics checks for role-bound dataset inventory auditing."""
from __future__ import annotations

import importlib.util
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run() -> dict:
    generator = load("controlled_property_generator", ROOT / "scripts/generate_controlled_property_inheritance.py")
    auditor = load("controlled_property_auditor", ROOT / "scripts/audit_controlled_property_inheritance.py")
    cases = {}
    with tempfile.TemporaryDirectory(prefix="controlled_property_dataset_audit_") as tmp:
        root = Path(tmp)
        role_paths = {}
        expected = []
        for partition, role in (("train", "fit_worlds"), ("development", "worlds")):
            path = root / f"{role}.jsonl"
            with path.open("w", encoding="utf-8") as stream:
                for seed in generator.SPEC["partition_seeds"]:
                    for scale in generator.SPEC["scales"]:
                        world = generator.build_world(seed, partition, scale["entities"], 0)
                        stream.write(json.dumps(world, sort_keys=True) + "\n")
                        expected.append({"seed": seed, "partition": partition, "entities": scale["entities"], "count": 1})
            role_paths[role] = path
        expected.sort(key=lambda row: (row["seed"], row["partition"], row["entities"]))
        valid = auditor.audit_files(role_paths, expected)
        cases["valid_role_bound_inventory"] = {
            "pass": valid["status"] == "PASS"
            and [row["role"] for row in valid["input_file_hashes"]] == ["fit_worlds", "worlds"]
            and valid["world_inventory"] == expected,
            "errors": valid["error_counts"],
        }
        wrong_expected = [dict(row) for row in expected]
        wrong_expected[0]["count"] += 1
        mismatch = auditor.audit_files(role_paths, wrong_expected)
        cases["incorrect_expected_inventory_rejected"] = {
            "pass": mismatch["status"] == "FAIL" and "expected_world_inventory_mismatch" in mismatch["error_counts"],
            "errors": mismatch["error_counts"],
        }
    return {
        "status": "PASS_MECHANICS_ONLY" if all(case["pass"] for case in cases.values()) else "FAIL_MECHANICS",
        "scope": "temporary generated synthetic worlds only; no registered examples or model outputs",
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
