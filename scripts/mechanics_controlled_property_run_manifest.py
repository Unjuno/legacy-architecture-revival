#!/usr/bin/env python3
"""Temporary bundle tests for the run-manifest provenance verifier."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts/verify_controlled_property_run_manifest.py"
SPEC = importlib.util.spec_from_file_location("run_manifest_verifier", MODULE)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load manifest verifier")
verifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


def write_bytes(root: Path, rel: str, data: bytes) -> dict:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def write_json(root: Path, rel: str, value: dict) -> dict:
    return write_bytes(root, rel, (json.dumps(value, sort_keys=True) + "\n").encode())


def build_bundle(
    root: Path,
    partition: str = "development",
    auth_status: str = "PASS",
    development_manifest_bytes: bytes | None = None,
) -> tuple[Path, dict]:
    worlds = write_bytes(root, f"data/{partition}/worlds.jsonl", b"synthetic world bundle\n")
    predictions = write_bytes(root, f"data/{partition}/predictions.jsonl", b"synthetic predictions\n")
    timings = write_bytes(root, f"data/{partition}/timings.jsonl", b"synthetic timings\n")
    audit = write_json(root, f"reports/{partition}/dataset_audit.json", {"status": "PASS", "input_file_hashes": {"worlds": worlds["sha256"]}})
    source_audit = write_json(root, f"reports/{partition}/source_audit.json", {"status": "PASS", "commit": "a" * 40})
    prediction_replay = write_json(root, f"reports/{partition}/prediction_replay.json", {
        "status": "PASS", "worlds_path_sha256": worlds["sha256"], "predictions_path_sha256": predictions["sha256"],
        "expected_routes": ["E", "G"], "expected_h2_groups": [],
    })
    timing_replay = write_json(root, f"reports/{partition}/timing_replay.json", {
        "status": "PASS", "worlds_path_sha256": worlds["sha256"], "timing_records_sha256": timings["sha256"],
        "expected_routes": ["E", "G"],
    })
    stats = write_json(root, f"reports/{partition}/statistics.json", {
        "status": "PASS", "prediction_replay_sha256": prediction_replay["sha256"], "timing_replay_sha256": timing_replay["sha256"],
    })
    preflight_rel = verifier.PREFLIGHT
    preflight_bytes = (ROOT / preflight_rel).read_bytes()
    preflight = write_bytes(root, preflight_rel, preflight_bytes)

    code_files = []
    for role, relpath in sorted(verifier.CODE_ROLE_PATHS.items()):
        code_files.append(write_bytes(root, relpath, f"# fixture stub for {role}\n".encode()) | {"role": role})

    artifacts = {
        "model_preflight": preflight,
        "worlds": worlds,
        "dataset_audit": audit,
        "source_audit": source_audit,
        "predictions": predictions,
        "prediction_replay": prediction_replay,
        "timing_records": timings,
        "timing_replay": timing_replay,
        "statistics_result": stats,
    }
    development_manifest = None
    if partition == "confirmation":
        if development_manifest_bytes is None:
            raise ValueError("confirmation fixture requires a development manifest")
        development_manifest = write_bytes(root, "results/development/run_manifest.json", development_manifest_bytes)
        artifacts["development_manifest"] = development_manifest
    authorization = write_json(root, "reports/development_authorization.json", {
        "status": auth_status,
        "confirmation_dataset_generation_allowed": auth_status == "PASS",
        "development_manifest_sha256": development_manifest["sha256"] if development_manifest else None,
        "development_run_id": "fixture-development",
        "lanes": {"H3": {"status": "ELIGIBLE"}},
    })
    if partition == "confirmation":
        artifacts["development_authorization_report"] = authorization
    manifest = {
        "schema_version": 1,
        "study_id": "controlled_property_inheritance_001",
        "run_id": f"fixture-{partition}",
        "partition": partition,
        "routes": ["E", "G"],
        "expected_h2_groups": [],
        "scored_lanes": ["H3"] if partition == "confirmation" else [],
        "artifacts": artifacts,
        "development_authorization": authorization if partition == "confirmation" else None,
        "code": {"commit": "a" * 40, "files": code_files},
        "environment": {
            "python": "3.fixture", "platform": "fixture-os", "cpu_model": "fixture-cpu", "device": "cpu",
            "backend": "fixture-backend", "precision": "float32", "threads": 1, "clock_policy": "fixture-only",
        },
        "model_artifacts": {},
    }
    manifest_path = f"results/{partition}/run_manifest.json"
    write_json(root, manifest_path, manifest)
    return root / manifest_path, manifest


def run() -> dict:
    cases = {}
    with tempfile.TemporaryDirectory(prefix="controlled_property_manifest_") as tmp:
        base = Path(tmp)
        valid_root = base / "valid"
        valid_root.mkdir()
        manifest_path, _ = build_bundle(valid_root)
        valid = verifier.verify_manifest(manifest_path, valid_root, verify_git_tree=False)
        cases["valid_development_bundle"] = {"pass": valid["status"] == "PASS", "errors": valid["errors"]}

        mutation_root = base / "artifact_mutation"
        mutation_root.mkdir()
        mutation_path, manifest = build_bundle(mutation_root)
        predictions_path = mutation_root / manifest["artifacts"]["predictions"]["path"]
        original_predictions = predictions_path.read_bytes()
        predictions_path.write_bytes(b"X" + original_predictions[1:])
        mutated = verifier.verify_manifest(mutation_path, mutation_root, verify_git_tree=False)
        cases["artifact_byte_change_rejected"] = {"pass": any(error.startswith("artifact_predictions_hash_mismatch:") for error in mutated["errors"]), "errors": mutated["errors"]}

        replay_root = base / "replay_mismatch"
        replay_root.mkdir()
        replay_path, replay_manifest = build_bundle(replay_root)
        replay_report_path = replay_root / replay_manifest["artifacts"]["prediction_replay"]["path"]
        bad = json.loads(replay_report_path.read_text())
        bad["predictions_path_sha256"] = "0" * 64
        replay_manifest["artifacts"]["prediction_replay"] = write_json(replay_root, replay_manifest["artifacts"]["prediction_replay"]["path"], bad)
        replay_manifest["artifacts"]["statistics_result"] = write_json(replay_root, replay_manifest["artifacts"]["statistics_result"]["path"], {
            "status": "PASS",
            "prediction_replay_sha256": replay_manifest["artifacts"]["prediction_replay"]["sha256"],
            "timing_replay_sha256": replay_manifest["artifacts"]["timing_replay"]["sha256"],
        })
        write_json(replay_root, "results/run_manifest.json", replay_manifest)
        replay_bad = verifier.verify_manifest(replay_path, replay_root, verify_git_tree=False)
        cases["cross_report_hash_mismatch_rejected"] = {"pass": "prediction_replay_hash_mismatch" in replay_bad["errors"], "errors": replay_bad["errors"]}

        model_root = base / "missing_model"
        model_root.mkdir()
        model_path, model_manifest = build_bundle(model_root)
        model_manifest["routes"] = ["B", "E", "G"]
        model_manifest["model_artifacts"] = {"minilm": {"model_id": "sentence-transformers/all-MiniLM-L6-v2", "revision": "wrong-revision", "files": []}}
        model_manifest["expected_h2_groups"] = []
        model_manifest["artifacts"]["prediction_replay"] = write_json(model_root, model_manifest["artifacts"]["prediction_replay"]["path"], {
            "status": "PASS", "worlds_path_sha256": model_manifest["artifacts"]["worlds"]["sha256"],
            "predictions_path_sha256": model_manifest["artifacts"]["predictions"]["sha256"],
            "expected_routes": ["B", "E", "G"], "expected_h2_groups": [],
        })
        model_manifest["artifacts"]["timing_replay"] = write_json(model_root, model_manifest["artifacts"]["timing_replay"]["path"], {
            "status": "PASS", "worlds_path_sha256": model_manifest["artifacts"]["worlds"]["sha256"],
            "timing_records_sha256": model_manifest["artifacts"]["timing_records"]["sha256"], "expected_routes": ["B", "E", "G"],
        })
        model_manifest["artifacts"]["statistics_result"] = write_json(model_root, model_manifest["artifacts"]["statistics_result"]["path"], {
            "status": "PASS", "prediction_replay_sha256": model_manifest["artifacts"]["prediction_replay"]["sha256"],
            "timing_replay_sha256": model_manifest["artifacts"]["timing_replay"]["sha256"],
        })
        model_manifest["artifacts"]["model_preflight"] = write_bytes(model_root, model_manifest["artifacts"]["model_preflight"]["path"], (ROOT / verifier.PREFLIGHT).read_bytes())
        write_json(model_root, "results/development/run_manifest.json", model_manifest)
        model_bad = verifier.verify_manifest(model_path, model_root, verify_git_tree=False)
        cases["wrong_pinned_model_identity_rejected"] = {"pass": "pinned_model_identity_mismatch:minilm" in model_bad["errors"], "errors": model_bad["errors"]}

        source_dev_root = base / "source_dev"
        source_dev_root.mkdir()
        source_dev_path, _ = build_bundle(source_dev_root)

        confirmation_root = base / "confirmation_unauthorized"
        confirmation_root.mkdir()
        import shutil
        shutil.copytree(source_dev_root, confirmation_root, dirs_exist_ok=True)
        confirmation_path, _ = build_bundle(confirmation_root, "confirmation", "BLOCKED", source_dev_path.read_bytes())
        confirmation_bad = verifier.verify_manifest(confirmation_path, confirmation_root, verify_git_tree=False)
        cases["confirmation_without_authorization_rejected"] = {"pass": "development_authorization_not_pass" in confirmation_bad["errors"], "errors": confirmation_bad["errors"]}

        authorized_root = base / "confirmation_authorized"
        authorized_root.mkdir()
        shutil.copytree(source_dev_root, authorized_root, dirs_exist_ok=True)
        authorized_path, _ = build_bundle(authorized_root, "confirmation", "PASS", source_dev_path.read_bytes())
        authorized = verifier.verify_manifest(authorized_path, authorized_root, verify_git_tree=False)
        cases["hash_bound_eligible_confirmation_bundle"] = {"pass": authorized["status"] == "PASS", "errors": authorized["errors"]}

        auth_mutation_root = base / "confirmation_auth_hash_mismatch"
        auth_mutation_root.mkdir()
        shutil.copytree(source_dev_root, auth_mutation_root, dirs_exist_ok=True)
        auth_mutation_path, auth_manifest = build_bundle(auth_mutation_root, "confirmation", "PASS", source_dev_path.read_bytes())
        auth_path = auth_mutation_root / auth_manifest["development_authorization"]["path"]
        auth = json.loads(auth_path.read_text())
        auth["development_manifest_sha256"] = "0" * 64
        mutated_auth = write_json(auth_mutation_root, auth_manifest["development_authorization"]["path"], auth)
        auth_manifest["development_authorization"] = mutated_auth
        auth_manifest["artifacts"]["development_authorization_report"] = mutated_auth
        write_json(auth_mutation_root, "results/confirmation/run_manifest.json", auth_manifest)
        write_json(auth_mutation_root, "results/run_manifest.json", auth_manifest)
        auth_mismatch = verifier.verify_manifest(auth_mutation_path, auth_mutation_root, verify_git_tree=False)
        cases["confirmation_authorization_manifest_hash_mismatch_rejected"] = {
            "pass": "development_authorization_manifest_hash_mismatch" in auth_mismatch["errors"],
            "errors": auth_mismatch["errors"],
        }

    committed_blob = verifier._git_blob_sha256(ROOT, "HEAD", "scripts/generate_controlled_property_inheritance.py")
    cases["commit_tree_blob_resolves"] = {"pass": len(committed_blob) == 64, "sha256": committed_blob}

    return {"status": "PASS_MECHANICS_ONLY" if all(v["pass"] for v in cases.values()) else "FAIL_MECHANICS", "scope": "temporary synthetic bundle files only; no registered data or model outputs", "cases": cases}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
