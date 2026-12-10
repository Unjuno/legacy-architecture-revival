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
SPEC_PATH = "experiments/controlled_property_inheritance/study_spec_001.json"
ROUTES = {"A", "B", "C", "D", "E", "F", "G", "O"}
ROUTE_LANE = {"A": "H1", "B": "H1", "F": "H1", "O": "H1", "C": "H2", "D": "H2", "E": "H3", "G": "H3"}
CODE_ROLE_PATHS = {
    "study_spec": SPEC_PATH,
    "generator": "scripts/generate_controlled_property_inheritance.py",
    "dataset_auditor": "scripts/audit_controlled_property_inheritance.py",
    "runtime": "experiments/controlled_property_inheritance/runtime.py",
    "confirmation_policy": "experiments/controlled_property_inheritance/confirmation_eligibility.py",
    "integrated_runner": "scripts/run_controlled_property_inheritance.py",
    "route_h1": "scripts/run_controlled_property_h1.py",
    "route_h2": "scripts/run_controlled_property_h2.py",
    "route_h3": "scripts/run_controlled_property_h3.py",
    "route_oracle": "scripts/run_controlled_property_o.py",
    "statistics_adjudicator": "scripts/derive_controlled_property_statistics.py",
    "prediction_replay": "scripts/verify_controlled_property_predictions.py",
    "extraction_replay": "scripts/verify_controlled_property_extractions.py",
    "timing_replay": "scripts/verify_controlled_property_timings.py",
    "statistics_core": "experiments/controlled_property_inheritance/statistics.py",
    "gate_finalizer": "scripts/finalize_controlled_property_gates.py",
}
CODE_ROLES = set(CODE_ROLE_PATHS)
BASE_ARTIFACTS = {"model_preflight", "fit_worlds", "worlds", "dataset_audit", "source_audit", "runner_report", "extractions", "extraction_replay", "predictions", "prediction_replay", "timing_records", "timing_replay", "statistics_result"}
ENVIRONMENT_FIELDS = {"python", "platform", "cpu_model", "device", "backend", "precision", "threads", "clock_policy"}
FIT_CONFIG_KEYS = {"B", "G"}


def _canonical_sha256(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_fit_configuration(routes: list[str], config: object) -> list[str]:
    errors = []
    expected_routes = set(routes) & FIT_CONFIG_KEYS
    if not isinstance(config, dict) or set(config) != expected_routes:
        return ["fit_configuration_route_scope_mismatch"]
    if "B" in expected_routes:
        b = config["B"]
        required = {
            "architecture": {"type": "affine_token_classifier", "in_features": 384, "out_features": 7},
            "encoder_frozen": True, "cache_dtype": "float16", "epochs": 3, "batch_size": 256,
            "optimizer": "AdamW", "learning_rate": 0.001, "weight_decay": 0.01, "threads": 1,
            "training_precision": "float32", "seed_policy": "registered_seed_per_head",
        }
        if b != required:
            errors.append("fit_configuration_B_mismatch")
    if "G" in expected_routes:
        g = config["G"]
        required = {
            "architecture": {"type": "mlp", "hidden_features": 128, "activation": "ReLU", "dropout": 0.0,
                             "input": "flattened_entity_category_and_category_value_adjacency_plus_query_one_hot",
                             "output": "value_class"},
            "epochs": 20, "batch_size": 512, "optimizer": "AdamW", "learning_rate": 0.001,
            "weight_decay": 0.01, "threads": 1, "training_precision": "float32",
            "seed_policy": "registered_seed_per_head_scale",
        }
        if g != required:
            errors.append("fit_configuration_G_mismatch")
    return errors


def _expected_learned_keys(routes: list[str]) -> set[tuple[str, int, int | None]]:
    rows = set()
    for route in routes:
        if route == "B":
            rows.update((route, seed, None) for seed in (11, 22, 33, 44, 55))
        elif route == "G":
            rows.update((route, seed, scale) for seed in (11, 22, 33, 44, 55) for scale in (16, 64))
    return rows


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


def _expected_world_inventory(repo_root: Path, partition: str) -> list[dict]:
    spec = _load_json(repo_root / SPEC_PATH, "study_spec")
    seeds = spec.get("partition_seeds")
    counts = spec.get("world_counts_per_seed")
    scales = spec.get("scales")
    partitions = ["train", partition] if partition == "development" else ["train", "development", "confirmation"]
    rows = []
    for part in partitions:
        total = counts.get(part) if isinstance(counts, dict) else None
        if not isinstance(total, int) or not isinstance(seeds, list) or not isinstance(scales, list) or total % len(scales):
            raise ValueError("study_spec_world_inventory_invalid")
        for seed in seeds:
            for scale in scales:
                rows.append({"seed": seed, "partition": part, "entities": scale["entities"], "count": total // len(scales)})
    return sorted(rows, key=lambda r: (r["seed"], r["partition"], r["entities"]))


def _actual_world_inventory(paths: dict[str, Path], partition: str, expected: list[dict]) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    counts: dict[tuple[int, str, int], int] = {}
    ids: set[str] = set()
    role_partitions = {"fit_worlds": "train", "worlds": partition, "development_worlds": "development"}
    for role, path in paths.items():
        required_partition = role_partitions[role]
        with path.open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    errors.append(f"world_json_invalid:{role}:{line_no}")
                    continue
                if not isinstance(row, dict):
                    errors.append(f"world_not_object:{role}:{line_no}")
                    continue
                seed, part = row.get("seed"), row.get("partition")
                entities = row.get("scale", {}).get("entities") if isinstance(row.get("scale"), dict) else None
                world_id = row.get("world_id")
                if part != required_partition:
                    errors.append(f"world_partition_leak:{role}:{line_no}")
                if type(seed) is not int or type(entities) is not int:
                    errors.append(f"world_inventory_identity_invalid:{role}:{line_no}")
                    continue
                key = (seed, str(part), entities)
                counts[key] = counts.get(key, 0) + 1
                if not isinstance(world_id, str) or world_id in ids:
                    errors.append(f"world_id_missing_or_duplicate:{role}:{line_no}")
                else:
                    ids.add(world_id)
    actual = sorted(({"seed": s, "partition": p, "entities": n, "count": c} for (s, p, n), c in counts.items()), key=lambda r: (r["seed"], r["partition"], r["entities"]))
    if actual != expected:
        errors.append("world_inventory_exact_count_mismatch")
    return actual, errors


def _verify_route_report_bridge(repo_root: Path, runner_report: dict,
                               routes: list[str], partition: str, artifact_hashes: dict[str, str]) -> list[str]:
    """Bind child route reports and raw route outputs to the combined artifacts."""
    errors: list[str] = []
    expected = {}
    if {"A", "B"} <= set(routes):
        expected["h1"] = ["A", "B"]
    if {"C", "D"} <= set(routes):
        expected["h2"] = ["C", "D"]
    if {"E", "G"} <= set(routes):
        expected["h3"] = ["E", "G"]
    if "O" in routes:
        expected["o"] = ["O"]
    reports = runner_report.get("route_reports")
    if not isinstance(reports, dict) or set(reports) != set(expected):
        return ["runner_route_report_inventory_mismatch"]
    combined = {"predictions": [], "extractions": [], "timing_records": []}
    file_names = {"predictions": "predictions.jsonl", "extractions": "extractions.jsonl",
                  "timing_records": "timing_records.jsonl"}
    for name, expected_routes in expected.items():
        try:
            report_path, _ = _resolve(repo_root, reports[name], f"route_report_{name}")
        except ValueError as exc:
            errors.append(str(exc)); continue
        if report_path.name != "runner_report.json" or report_path.parent.name != name or report_path.parent.parent.name != "routes":
            errors.append(f"route_report_location_invalid:{name}")
        try:
            child = _load_json(report_path, f"route_report_{name}")
        except ValueError as exc:
            errors.append(str(exc)); continue
        child_routes = [child.get("route")] if name == "o" else child.get("routes")
        allowed_status = {"ROUTE_COMPLETE"} if name == "o" else {"RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY"}
        if child_routes != expected_routes:
            errors.append(f"route_report_route_scope_mismatch:{name}")
        if child.get("partition") != partition or child.get("status") not in allowed_status:
            errors.append(f"route_report_status_or_partition_mismatch:{name}")
        model_key = {"h1": "minilm", "h2": "flan_t5_small"}.get(name)
        if model_key is not None:
            child_model = child.get("model", {})
            loaded_model = runner_report.get("models_loaded", {}).get(model_key, {})
            child_files = child_model.get("files", []) if isinstance(child_model, dict) else []
            loaded_files = loaded_model.get("files", []) if isinstance(loaded_model, dict) else []
            by_name = lambda rows: {row.get("filename"): row for row in rows if isinstance(row, dict)}
            if (not isinstance(child_model, dict) or child_model.get("model_id") != loaded_model.get("model_id")
                    or child_model.get("revision") != loaded_model.get("revision")
                    or by_name(child_files) != by_name(loaded_files)
                    or len(by_name(child_files)) != len(child_files)
                    or len(by_name(loaded_files)) != len(loaded_files)):
                errors.append(f"route_report_loaded_model_mismatch:{name}")
        input_hashes = child.get("input_hashes", {})
        child_world_hash = child.get("worlds_sha256") or input_hashes.get("worlds")
        if child_world_hash != artifact_hashes.get("worlds"):
            errors.append(f"route_report_world_hash_mismatch:{name}")
        if name in {"h1", "h3"} and input_hashes.get("fit_worlds") != artifact_hashes.get("fit_worlds"):
            errors.append(f"route_report_fit_hash_mismatch:{name}")
        child_hashes = child.get("output_hashes", {})
        if name == "o":
            child_hashes = {"predictions": child.get("predictions_sha256"),
                            "extractions": child.get("extractions_sha256"),
                            "timing_records": child.get("timing_records_sha256")}
        for role, filename in file_names.items():
            path = report_path.parent / filename
            if path.is_symlink() or not path.is_file():
                errors.append(f"route_output_missing_or_symlink:{name}:{role}")
                continue
            actual = sha256_file(path)
            if child_hashes.get(filename, child_hashes.get(role)) != actual:
                errors.append(f"route_output_report_hash_mismatch:{name}:{role}")
            combined[role].append(path)
    for role, paths in combined.items():
        digest = hashlib.sha256()
        for path in paths:
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(block)
        if paths and digest.hexdigest() != artifact_hashes.get(role):
            errors.append(f"combined_route_outputs_mismatch:{role}")
    return errors


def verify_manifest(manifest_path: Path, repo_root: Path, *, verify_git_tree: bool = True) -> dict:
    errors: list[str] = []
    manifest = _load_json(manifest_path, "manifest")
    if manifest.get("schema_version") != 2:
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
    if "F" in route_list:
        errors.append("route_F_not_frozen_for_confirmation_grade_runs")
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
    expected_artifacts = BASE_ARTIFACTS | ({"development_worlds", "development_manifest", "development_authorization_report"} if partition == "confirmation" else set())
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

    try:
        expected_inventory = _expected_world_inventory(repo_root, partition)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        expected_inventory = []
        errors.append(f"expected_world_inventory_unavailable:{exc}")
    if manifest.get("expected_world_inventory") != expected_inventory:
        errors.append("manifest_expected_world_inventory_mismatch")
    inventory_paths = {name: artifact_paths[name] for name in ("fit_worlds", "worlds", "development_worlds") if name in artifact_paths}
    actual_inventory, inventory_errors = _actual_world_inventory(inventory_paths, partition, expected_inventory)
    errors.extend(inventory_errors)

    report_values: dict[str, dict] = {}
    report_keys = {"dataset_audit", "source_audit", "runner_report", "extraction_replay", "prediction_replay", "timing_replay", "statistics_result"}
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
    runner_report = report_values.get("runner_report", {})
    if runner_report.get("status") not in {"RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY", "PASS_MECHANICS_ONLY"}:
        errors.append("runner_report_not_complete")
    if runner_report.get("partition") != partition or runner_report.get("routes") != route_list:
        errors.append("runner_report_partition_or_route_mismatch")
    if "runner_report" in artifact_paths and route_list:
        errors.extend(_verify_route_report_bridge(
            repo_root, runner_report, route_list, partition, artifact_hashes
        ))
    audited_hashes = audit.get("input_file_hashes", [])
    if not isinstance(audited_hashes, list):
        errors.append("dataset_audit_input_hash_inventory_invalid")
        audited_hashes = []
    audit_hash_map = {}
    for row in audited_hashes:
        if not isinstance(row, dict) or not isinstance(row.get("role"), str) or row["role"] in audit_hash_map:
            errors.append("dataset_audit_input_hash_inventory_invalid")
            continue
        audit_hash_map[row["role"]] = row.get("sha256")
    if set(audit_hash_map) != set(inventory_paths):
        errors.append("dataset_audit_input_role_scope_mismatch")
    for role in inventory_paths:
        if audit_hash_map.get(role) != artifact_hashes.get(role):
            errors.append(f"dataset_audit_{role}_hash_mismatch")
    if audit.get("world_inventory") != expected_inventory or actual_inventory != expected_inventory:
        errors.append("dataset_audit_world_inventory_mismatch")

    prediction = report_values.get("prediction_replay", {})
    if prediction.get("status") != "PASS":
        errors.append("prediction_replay_not_pass")
    if prediction.get("partition") != partition:
        errors.append("prediction_replay_partition_mismatch")
    if prediction.get("worlds_path_sha256") != artifact_hashes.get("worlds") or prediction.get("predictions_path_sha256") != artifact_hashes.get("predictions"):
        errors.append("prediction_replay_hash_mismatch")
    if prediction.get("expected_routes") != route_list:
        errors.append("prediction_replay_route_mismatch")
    replay_groups = prediction.get("expected_h2_groups", [])
    if any(r in {"C", "D"} for r in route_list) and sorted(replay_groups) != sorted(normalized_groups):
        errors.append("prediction_replay_h2_group_mismatch")

    extraction = report_values.get("extraction_replay", {})
    if extraction.get("status") != "PASS":
        errors.append("extraction_replay_not_pass")
    if extraction.get("worlds_sha256") != artifact_hashes.get("worlds") or extraction.get("extractions_sha256") != artifact_hashes.get("extractions"):
        errors.append("extraction_replay_hash_mismatch")
    expected_extraction_routes = sorted(set(route_list) & {"A", "B", "C", "F", "O"})
    if extraction.get("expected_routes") != route_list:
        errors.append("extraction_replay_route_mismatch")
    if extraction.get("expected_h2_groups", []) != sorted(normalized_groups):
        errors.append("extraction_replay_h2_group_mismatch")
    if sorted(extraction.get("routes", {}).keys()) != expected_extraction_routes:
        errors.append("extraction_replay_scoped_route_inventory_mismatch")

    timing = report_values.get("timing_replay", {})
    if timing.get("status") != "PASS":
        errors.append("timing_replay_not_pass")
    if timing.get("partition") != partition:
        errors.append("timing_replay_partition_mismatch")
    if timing.get("worlds_path_sha256") != artifact_hashes.get("worlds") or timing.get("timing_records_sha256") != artifact_hashes.get("timing_records"):
        errors.append("timing_replay_hash_mismatch")
    if timing.get("expected_routes") != route_list:
        errors.append("timing_replay_route_mismatch")

    stats = report_values.get("statistics_result", {})
    if stats.get("status") != "PASS":
        errors.append("statistics_result_not_pass")
    if stats.get("prediction_replay_sha256") != artifact_hashes.get("prediction_replay") or stats.get("timing_replay_sha256") != artifact_hashes.get("timing_replay"):
        errors.append("statistics_replay_hash_mismatch")
    if stats.get("extraction_replay_sha256") != artifact_hashes.get("extraction_replay"):
        errors.append("statistics_extraction_replay_hash_mismatch")

    development_manifest = None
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
            dev_artifacts = development_manifest.get("artifacts", {})
            if artifacts.get("fit_worlds", {}).get("sha256") != dev_artifacts.get("fit_worlds", {}).get("sha256"):
                errors.append("confirmation_fit_worlds_differ_from_development")
            if artifacts.get("development_worlds", {}).get("sha256") != dev_artifacts.get("worlds", {}).get("sha256"):
                errors.append("confirmation_development_worlds_differ_from_development")
            if manifest.get("fit_configuration") != development_manifest.get("fit_configuration"):
                errors.append("confirmation_fit_configuration_mismatch")
            if manifest.get("fit_configuration_sha256") != development_manifest.get("fit_configuration_sha256"):
                errors.append("confirmation_fit_configuration_hash_mismatch")
            if manifest.get("learned_artifacts") != development_manifest.get("learned_artifacts"):
                errors.append("confirmation_learned_artifacts_mismatch")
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

    fit_configuration = manifest.get("fit_configuration")
    errors.extend(_validate_fit_configuration(route_list if partition == "development" else list((development_manifest or {}).get("fit_configuration", {}).keys()), fit_configuration))
    expected_config_hash = _canonical_sha256(fit_configuration)
    if manifest.get("fit_configuration_sha256") != expected_config_hash:
        errors.append("fit_configuration_hash_mismatch")
    learned_artifacts = manifest.get("learned_artifacts")
    if not isinstance(learned_artifacts, list):
        errors.append("learned_artifact_inventory_invalid")
        learned_artifacts = []
    learned_keys = []
    for item in learned_artifacts:
        if not isinstance(item, dict) or item.get("route") not in {"B", "G"} or type(item.get("seed")) is not int:
            errors.append("learned_artifact_identity_invalid")
            continue
        scale = item.get("scale_entities")
        if scale is not None and type(scale) is not int:
            errors.append("learned_artifact_scale_invalid")
            continue
        key = (item["route"], item["seed"], scale)
        learned_keys.append(key)
        if item.get("format") != "safetensors" or not isinstance(item.get("path"), str) or not item["path"].endswith(".safetensors"):
            errors.append("learned_artifact_format_invalid")
        try:
            _resolve(repo_root, item, f"learned_{item['route']}_{item['seed']}_{scale}")
        except ValueError as exc:
            errors.append(str(exc))
    active_fit_routes = list(fit_configuration.keys()) if isinstance(fit_configuration, dict) else []
    if set(learned_keys) != _expected_learned_keys(active_fit_routes) or len(learned_keys) != len(set(learned_keys)):
        errors.append("learned_artifact_scope_mismatch")
    if any(route in {"B", "G"} for route in route_list) and any(route not in active_fit_routes for route in route_list if route in {"B", "G"}):
        errors.append("evaluated_learned_route_not_in_fit_configuration")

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
    loaded_models = runner_report.get("models_loaded", {})
    if not isinstance(loaded_models, dict) or set(loaded_models) != set(expected_models):
        errors.append("runner_loaded_model_scope_mismatch")
    for key, model_id in expected_models.items():
        item = model_inventory.get(key)
        expected = preflight.get("models", {}).get(model_id, {})
        if (not isinstance(item, dict) or item.get("model_id") != model_id
                or item.get("revision") != expected.get("revision")
                or item.get("preflight_sha256") != artifact_hashes.get("model_preflight")):
            errors.append(f"pinned_model_identity_mismatch:{key}")
            continue
        loaded = loaded_models.get(key)
        if not isinstance(loaded, dict) or loaded.get("model_id") != model_id or loaded.get("revision") != expected.get("revision"):
            errors.append(f"runner_loaded_model_identity_mismatch:{key}")
            continue
        expected_files = expected.get("files", {})
        loaded_files = loaded.get("files", [])
        if not isinstance(loaded_files, list):
            errors.append(f"runner_loaded_model_files_invalid:{key}")
            continue
        loaded_by_name = {row.get("filename"): row for row in loaded_files if isinstance(row, dict)}
        if len(loaded_by_name) != len(loaded_files) or set(loaded_by_name) != set(expected_files):
            errors.append(f"runner_loaded_model_file_scope_mismatch:{key}")
            continue
        for filename, expected_file in expected_files.items():
            actual = loaded_by_name[filename]
            if actual.get("bytes") != expected_file.get("size_bytes"):
                errors.append(f"runner_loaded_model_file_size_mismatch:{key}:{filename}")
            actual_sha = actual.get("sha256")
            if not isinstance(actual_sha, str) or re.fullmatch(r"[0-9a-f]{64}", actual_sha) is None:
                errors.append(f"runner_loaded_model_file_sha256_invalid:{key}:{filename}")
            elif expected_file.get("lfs_sha256") is not None and actual_sha != expected_file.get("lfs_sha256"):
                errors.append(f"runner_loaded_model_weight_mismatch:{key}:{filename}")
            if expected_file.get("lfs_sha256") is None and expected_file.get("git_blob") is not None and actual.get("git_blob_sha1") != expected_file.get("git_blob"):
                errors.append(f"runner_loaded_model_git_blob_mismatch:{key}:{filename}")
    if isinstance(model_inventory, dict) and model_inventory != {
        key: {"model_id": model_id, "revision": preflight.get("models", {}).get(model_id, {}).get("revision"),
              "preflight_sha256": artifact_hashes.get("model_preflight")}
        for key, model_id in expected_models.items()
    }:
        errors.append("model_inventory_preflight_binding_mismatch")
    if runner_report.get("model_artifacts") != model_inventory:
        errors.append("runner_report_model_inventory_mismatch")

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
