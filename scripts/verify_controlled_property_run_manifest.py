#!/usr/bin/env python3
"""Fail-closed verifier for hash-bound controlled-property run bundles."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


PREFLIGHT = "results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json"
ROUTES = {"A", "B", "C", "D", "E", "F", "G", "O"}
ROUTE_LANE = {"A": "H1", "B": "H1", "F": "H1", "O": "H1", "C": "H2", "D": "H2", "E": "H3", "G": "H3"}
CODE_ROLE_PATHS = {
    "generator": "scripts/generate_controlled_property_inheritance.py",
    "dataset_auditor": "scripts/audit_controlled_property_inheritance.py",
    "runtime": "experiments/controlled_property_inheritance/runtime.py",
    "integrated_runner": "scripts/run_controlled_property_inheritance.py",
    "prediction_replay": "scripts/verify_controlled_property_predictions.py",
    "timing_replay": "scripts/verify_controlled_property_timings.py",
    "statistics_core": "experiments/controlled_property_inheritance/statistics.py",
    "gate_finalizer": "scripts/finalize_controlled_property_gates.py",
}
CODE_ROLES = set(CODE_ROLE_PATHS)
BASE_ARTIFACTS = {"model_preflight", "worlds", "dataset_audit", "source_audit", "predictions", "prediction_replay", "timing_records", "timing_replay", "statistics_result"}
ENVIRONMENT_FIELDS = {"python", "platform", "cpu_model", "device", "backend", "precision", "threads", "clock_policy"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _load_json(path: Path, label: str) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label}_unreadable:{exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label}_not_object")
    return value


def _resolve(root: Path, entry: dict, label: str) -> tuple[Path, str]:
    if not isinstance(entry, dict):
        raise ValueError(f"{label}_entry_invalid")
    rel = entry.get("path")
    expected_hash = entry.get("sha256")
    expected_bytes = entry.get("bytes")
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts:
        raise ValueError(f"{label}_path_invalid")
    if not isinstance(expected_hash, str) or re.fullmatch(r"[0-9a-f]{64}", expected_hash) is None:
        raise ValueError(f"{label}_sha256_invalid")
    if not isinstance(expected_bytes, int) or expected_bytes < 0:
        raise ValueError(f"{label}_bytes_invalid")
    path = root / rel
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise ValueError(f"{label}_missing:{rel}") from exc
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"{label}_path_escapes_root")
    current = path
    while current != root and current != current.parent:
        if current.is_symlink():
            raise ValueError(f"{label}_symlink_forbidden:{rel}")
        current = current.parent
    if not resolved.is_file():
        raise ValueError(f"{label}_not_file:{rel}")
    if resolved.stat().st_size != expected_bytes:
        raise ValueError(f"{label}_size_mismatch:{rel}")
    if sha256_file(resolved) != expected_hash:
        raise ValueError(f"{label}_hash_mismatch:{rel}")
    return resolved, expected_hash


def _git_blob_sha256(repo_root: Path, commit: str, relpath: str) -> str:
    result = subprocess.run(
        ["git", "show", f"{commit}:{relpath}"], cwd=repo_root, capture_output=True, check=False
    )
    if result.returncode != 0:
        raise ValueError(f"code_path_not_in_commit:{relpath}")
    return hashlib.sha256(result.stdout).hexdigest()


def verify_manifest(manifest_path: Path, repo_root: Path, *, verify_git_tree: bool = True) -> dict:
    errors: list[str] = []
    manifest = _load_json(manifest_path, "manifest")
    if manifest.get("schema_version") != 1:
        errors.append("unsupported_schema_version")
    if manifest.get("study_id") != "controlled_property_inheritance_001":
        errors.append("study_id_mismatch")
    if not isinstance(manifest.get("run_id"), str) or not manifest["run_id"].strip():
        errors.append("run_id_missing")
    partition = manifest.get("partition")
    if partition not in {"development", "confirmation"}:
        errors.append("partition_invalid")

    route_list = manifest.get("routes")
    if not isinstance(route_list, list) or not route_list or any(not isinstance(r, str) or r not in ROUTES for r in route_list) or len(set(route_list)) != len(route_list):
        errors.append("route_list_invalid")
        route_list = []
    h2_groups = manifest.get("expected_h2_groups", [])
    if not isinstance(h2_groups, list):
        errors.append("expected_h2_groups_invalid")
        h2_groups = []
    normalized_groups = []
    for group in h2_groups:
        if not isinstance(group, dict) or group.get("seed") not in {11, 22, 33, 44, 55} or group.get("partition") not in {"development", "confirmation"}:
            errors.append("expected_h2_group_invalid")
            continue
        normalized_groups.append(f"{group['seed']}:{group['partition']}")
    if len(normalized_groups) != len(set(normalized_groups)):
        errors.append("expected_h2_group_duplicate")
    if any(r in {"C", "D"} for r in route_list) and not normalized_groups:
        errors.append("expected_h2_groups_required")
    if not any(r in {"C", "D"} for r in route_list) and normalized_groups:
        errors.append("unexpected_h2_groups")

    env = manifest.get("environment")
    if not isinstance(env, dict):
        errors.append("environment_missing")
        env = {}
    for key in ENVIRONMENT_FIELDS:
        value = env.get(key)
        if key == "threads":
            if not isinstance(value, int) or value < 1:
                errors.append("environment_threads_invalid")
        elif not isinstance(value, str) or not value.strip():
            errors.append(f"environment_{key}_missing")

    code = manifest.get("code")
    if not isinstance(code, dict) or not isinstance(code.get("commit"), str) or re.fullmatch(r"[0-9a-f]{40}", code.get("commit", "")) is None:
        errors.append("code_commit_invalid")
        code_files = []
    else:
        code_files = code.get("files", [])
    if not isinstance(code_files, list):
        errors.append("code_files_invalid")
        code_files = []
    roles = set()
    for item in code_files:
        if not isinstance(item, dict) or not isinstance(item.get("role"), str):
            errors.append("code_file_role_invalid")
            continue
        role = item["role"]
        if role not in CODE_ROLES or role in roles:
            errors.append(f"code_file_role_invalid_or_duplicate:{role}")
        roles.add(role)
        if item.get("path") != CODE_ROLE_PATHS.get(role):
            errors.append(f"code_role_path_mismatch:{role}")
        try:
            code_path, code_hash = _resolve(repo_root, item, f"code_{role}")
            if verify_git_tree:
                relpath = code_path.relative_to(repo_root.resolve()).as_posix()
                try:
                    committed_hash = _git_blob_sha256(repo_root, code["commit"], relpath)
                except ValueError as exc:
                    errors.append(str(exc))
                else:
                    if committed_hash != code_hash:
                        errors.append(f"code_commit_blob_mismatch:{role}")
        except ValueError as exc:
            errors.append(str(exc))
    if roles != CODE_ROLES:
        errors.append("required_code_roles_incomplete")

    artifacts = manifest.get("artifacts")
    expected_artifacts = BASE_ARTIFACTS | ({"development_manifest", "development_authorization_report"} if partition == "confirmation" else set())
    if not isinstance(artifacts, dict) or set(artifacts) != expected_artifacts:
        errors.append("artifact_inventory_incomplete")
        artifacts = artifacts if isinstance(artifacts, dict) else {}
    artifact_paths: dict[str, Path] = {}
    artifact_hashes: dict[str, str] = {}
    for name in expected_artifacts:
        try:
            artifact_paths[name], artifact_hashes[name] = _resolve(repo_root, artifacts.get(name), f"artifact_{name}")
        except ValueError as exc:
            errors.append(str(exc))
    if isinstance(artifacts.get("model_preflight"), dict) and artifacts["model_preflight"].get("path") != PREFLIGHT:
        errors.append("model_preflight_path_mismatch")

    report_values: dict[str, dict] = {}
    report_keys = {"dataset_audit", "source_audit", "prediction_replay", "timing_replay", "statistics_result"}
    for key in report_keys:
        if key not in artifact_paths:
            continue
        try:
            report_values[key] = _load_json(artifact_paths[key], key)
        except ValueError as exc:
            errors.append(str(exc))
    audit = report_values.get("dataset_audit", {})
    if audit.get("status") != "PASS":
        errors.append("dataset_audit_not_pass")
    source_audit = report_values.get("source_audit", {})
    if source_audit.get("status") != "PASS" or source_audit.get("commit") != (code.get("commit") if isinstance(code, dict) else None):
        errors.append("source_audit_not_pass_or_commit_mismatch")
    audited_hashes = audit.get("input_file_hashes", {})
    if not isinstance(audited_hashes, dict) or artifact_hashes.get("worlds") not in audited_hashes.values():
        errors.append("dataset_audit_world_hash_mismatch")

    prediction = report_values.get("prediction_replay", {})
    if prediction.get("status") != "PASS":
        errors.append("prediction_replay_not_pass")
    if prediction.get("worlds_path_sha256") != artifact_hashes.get("worlds") or prediction.get("predictions_path_sha256") != artifact_hashes.get("predictions"):
        errors.append("prediction_replay_hash_mismatch")
    if prediction.get("expected_routes") != route_list:
        errors.append("prediction_replay_route_mismatch")
    replay_groups = prediction.get("expected_h2_groups", [])
    if any(r in {"C", "D"} for r in route_list) and sorted(replay_groups) != sorted(normalized_groups):
        errors.append("prediction_replay_h2_group_mismatch")

    timing = report_values.get("timing_replay", {})
    if timing.get("status") != "PASS":
        errors.append("timing_replay_not_pass")
    if timing.get("worlds_path_sha256") != artifact_hashes.get("worlds") or timing.get("timing_records_sha256") != artifact_hashes.get("timing_records"):
        errors.append("timing_replay_hash_mismatch")
    if timing.get("expected_routes") != route_list:
        errors.append("timing_replay_route_mismatch")

    stats = report_values.get("statistics_result", {})
    if stats.get("status") != "PASS":
        errors.append("statistics_result_not_pass")
    if stats.get("prediction_replay_sha256") != artifact_hashes.get("prediction_replay") or stats.get("timing_replay_sha256") != artifact_hashes.get("timing_replay"):
        errors.append("statistics_replay_hash_mismatch")

    if partition == "confirmation":
        authorization = manifest.get("development_authorization")
        try:
            auth_path, auth_hash = _resolve(repo_root, authorization, "development_authorization")
            if artifact_hashes.get("development_authorization_report") != auth_hash:
                errors.append("development_authorization_artifact_mismatch")
            if artifact_paths.get("development_authorization_report") != auth_path:
                errors.append("development_authorization_path_mismatch")
            auth = _load_json(auth_path, "development_authorization")
            development_manifest_path = artifact_paths.get("development_manifest")
            development_manifest = _load_json(development_manifest_path, "development_manifest") if development_manifest_path else {}
            development_manifest_hash = artifact_hashes.get("development_manifest")
            if development_manifest.get("partition") != "development":
                errors.append("development_manifest_partition_invalid")
            elif development_manifest_path is not None:
                development_result = verify_manifest(development_manifest_path, repo_root, verify_git_tree=verify_git_tree)
                if development_result.get("status") != "PASS":
                    errors.append("development_manifest_bundle_not_pass")
            if auth.get("development_manifest_sha256") != development_manifest_hash:
                errors.append("development_authorization_manifest_hash_mismatch")
            if auth.get("development_run_id") != development_manifest.get("run_id"):
                errors.append("development_authorization_run_id_mismatch")
            if auth.get("status") != "PASS" or auth.get("confirmation_dataset_generation_allowed") is not True:
                errors.append("development_authorization_not_pass")
            lanes = auth.get("lanes", {})
            scored_lanes = manifest.get("scored_lanes")
            if not isinstance(scored_lanes, list) or not scored_lanes or any(lane not in {"H1", "H2", "H3"} for lane in scored_lanes):
                errors.append("scored_lanes_invalid")
                scored_lanes = []
            elif any(not isinstance(lanes.get(lane), dict) or lanes[lane].get("status") != "ELIGIBLE" for lane in scored_lanes):
                errors.append("confirmation_lane_not_authorized")
            if any(ROUTE_LANE.get(route) not in scored_lanes for route in route_list):
                errors.append("confirmation_route_lane_mismatch")
        except ValueError as exc:
            errors.append(str(exc))

    model_inventory = manifest.get("model_artifacts")
    if "model_preflight" in artifact_paths:
        try:
            preflight = _load_json(artifact_paths["model_preflight"], "pinned_model_preflight")
        except ValueError as exc:
            errors.append(str(exc))
            preflight = {"models": {}}
    else:
        preflight = {"models": {}}
    if not isinstance(model_inventory, dict):
        errors.append("model_inventory_missing")
        model_inventory = {}
    expected_models = {}
    if "B" in route_list:
        expected_models["minilm"] = "sentence-transformers/all-MiniLM-L6-v2"
    if any(route in {"C", "D"} for route in route_list):
        expected_models["flan_t5_small"] = "google/flan-t5-small"
    if set(model_inventory) != set(expected_models):
        errors.append("model_inventory_scope_mismatch")
    for key, model_id in expected_models.items():
        item = model_inventory.get(key)
        expected = preflight.get("models", {}).get(model_id, {})
        if not isinstance(item, dict) or item.get("model_id") != model_id or item.get("revision") != expected.get("revision"):
            errors.append(f"pinned_model_identity_mismatch:{key}")
            continue
        files = item.get("files", [])
        if not isinstance(files, list):
            errors.append(f"model_files_invalid:{key}")
            continue
        weight = None
        for f in files:
            try:
                path, digest = _resolve(repo_root, f, f"model_{key}")
            except ValueError as exc:
                errors.append(str(exc))
                continue
            if Path(f["path"]).name == "model.safetensors":
                weight = (path.stat().st_size, digest)
        expected_weight = expected.get("files", {}).get("model.safetensors", {})
        if weight != (expected_weight.get("size_bytes"), expected_weight.get("lfs_sha256")):
            errors.append(f"pinned_model_weight_mismatch:{key}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "manifest_sha256": sha256_file(manifest_path),
        "partition": partition,
        "routes": route_list,
        "artifact_hashes": artifact_hashes,
        "git_tree_binding_checked": verify_git_tree,
        "errors": sorted(errors),
        "scope": "manifest provenance and cross-reference verification; does not establish scientific validity of upstream reports",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    report = verify_manifest(args.manifest, args.repo_root.resolve())
    if args.report.exists():
        parser.error(f"refusing to overwrite report: {args.report}")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "errors": report["errors"]}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
