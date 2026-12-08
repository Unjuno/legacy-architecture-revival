#!/usr/bin/env python3
"""Compute development-lane confirmation eligibility from replayed artifacts.

This finalizer verifies the manifest and consumes independently replayed
prediction/timing reports. The source audit is a separate signed-off artifact
whose commit must match the run. The output binds itself to the exact dev
manifest and is later hash-bound into a confirmation manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_MODULE = ROOT / "scripts/verify_controlled_property_run_manifest.py"
POLICY_MODULE = ROOT / "experiments/controlled_property_inheritance/confirmation_eligibility.py"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


manifest_verifier = load_module(MANIFEST_MODULE, "run_manifest_verifier")
policy = load_module(POLICY_MODULE, "confirmation_eligibility")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def lane_seed_accuracy(prediction_report: dict, route: str, partition: str = "development") -> list[float]:
    counts: dict[int, list[int]] = {}
    strata = prediction_report.get("strata")
    if not isinstance(strata, dict):
        raise ValueError("prediction replay strata missing")
    for key, row in strata.items():
        parts = key.split("|")
        if len(parts) != 5 or parts[0] != route or parts[3] != partition:
            continue
        seed = int(parts[2])
        counts.setdefault(seed, [0, 0])
        counts[seed][0] += row["correct"]
        counts[seed][1] += row["count"]
    if set(counts) != {11, 22, 33, 44, 55} or any(den == 0 for _, den in counts.values()):
        raise ValueError(f"{route} development prediction coverage is not exactly five seeds")
    return [counts[s][0] / counts[s][1] for s in (11, 22, 33, 44, 55)]


def finalize(manifest_path: Path, repo_root: Path) -> dict:
    verified = manifest_verifier.verify_manifest(manifest_path, repo_root)
    manifest = read_json(manifest_path)
    if manifest.get("partition") != "development":
        raise ValueError("gate finalizer accepts development manifests only")
    if verified["status"] != "PASS":
        raise ValueError(f"development manifest did not verify: {verified['errors']}")
    artifacts = manifest["artifacts"]
    prediction_path = repo_root / artifacts["prediction_replay"]["path"]
    timing_path = repo_root / artifacts["timing_replay"]["path"]
    audit_path = repo_root / artifacts["dataset_audit"]["path"]
    prediction = read_json(prediction_path)
    timing = read_json(timing_path)
    dataset = read_json(audit_path)
    source_audit_path = repo_root / artifacts["source_audit"]["path"]
    source = read_json(source_audit_path)
    source_pass = source.get("status") == "PASS" and source.get("commit") == manifest["code"]["commit"]
    routes = set(manifest["routes"])
    checks = {
        "dataset_audit_pass": dataset.get("status") == "PASS",
        "prediction_replay_pass": prediction.get("status") == "PASS",
        "timing_replay_pass": timing.get("status") == "PASS",
        "runner_source_audit_pass": source_pass,
    }
    evidence = dict(checks)
    for route, mean_key, seed_key in (("B", "H1_B_mean_accuracy", "H1_B_seed_accuracy"), ("D", "H2_D_mean_accuracy", "H2_D_seed_accuracy")):
        if route in routes:
            values = lane_seed_accuracy(prediction, route)
            evidence[seed_key] = values
            evidence[mean_key] = sum(values) / len(values)
    h3_cells = {"16|1", "16|4", "16|16", "64|1", "64|16", "64|64"}
    pred_cells = prediction.get("route_cells", {})
    time_cells = timing.get("route_cells", {})
    evidence["H3_pair_coverage_pass"] = {f"E|{cell}" in pred_cells and f"G|{cell}" in pred_cells for cell in h3_cells} == {True}
    evidence["H3_timing_coverage_pass"] = {f"E|{cell}" in time_cells and f"G|{cell}" in time_cells for cell in h3_cells} == {True}
    decision = policy.decide_confirmation_eligibility(evidence)
    authorized = decision["confirmation_dataset_generation_allowed"] is True and checks["dataset_audit_pass"] and checks["prediction_replay_pass"] and checks["timing_replay_pass"] and checks["runner_source_audit_pass"]
    return {
        "schema_version": 1,
        "status": "PASS" if authorized else "BLOCKED",
        "development_manifest_sha256": sha256(manifest_path),
        "development_run_id": manifest["run_id"],
        "confirmation_dataset_generation_allowed": authorized,
        "global_checks": checks,
        "lane_evidence": {key: value for key, value in evidence.items() if key.startswith("H1_") or key.startswith("H2_") or key.startswith("H3_")},
        "lanes": decision["lanes"],
        "prediction_replay_sha256": artifacts["prediction_replay"]["sha256"],
        "timing_replay_sha256": artifacts["timing_replay"]["sha256"],
        "dataset_audit_sha256": artifacts["dataset_audit"]["sha256"],
        "source_audit_sha256": sha256(source_audit_path),
        "scope": "development gate decision only; does not claim any confirmation hypothesis pass",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    report = finalize(args.manifest, args.repo_root.resolve())
    if args.report.exists():
        parser.error(f"refusing to overwrite report: {args.report}")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "allowed": report["confirmation_dataset_generation_allowed"], "lanes": report["lanes"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
