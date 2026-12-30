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


def refresh_audit_hash(root: Path, manifest: dict, role: str) -> None:
    audit_entry = manifest["artifacts"]["dataset_audit"]
    report_path = root / audit_entry["path"]
    report = json.loads(report_path.read_text())
    by_role = {item["role"]: item for item in report["input_file_hashes"]}
    by_role[role]["sha256"] = manifest["artifacts"][role]["sha256"]
    report["input_file_hashes"] = [by_role[key] for key in sorted(by_role)]
    manifest["artifacts"]["dataset_audit"] = write_json(root, audit_entry["path"], report)


def build_bundle(
    root: Path,
    partition: str = "development",
    auth_status: str = "PASS",
    development_manifest_bytes: bytes | None = None,
    routes: list[str] | None = None,
) -> tuple[Path, dict]:
    routes = routes or ["E", "G"]
    spec = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())
    spec["world_counts_per_seed"] = {"train": 2, "development": 2, "confirmation": 2}
    write_json(root, verifier.SPEC_PATH, spec)
    expected_partitions = ["train", partition] if partition == "development" else ["train", "development", "confirmation"]
    expected_inventory = []
    world_files = {}
    for part in expected_partitions:
        rows = []
        for seed in spec["partition_seeds"]:
            for scale in spec["scales"]:
                for idx in range(1):
                    rows.append({"schema_version": 1, "world_id": f"fixture_{seed}_{part}_{scale['entities']}_{idx}",
                                 "seed": seed, "partition": part, "world_index": idx,
                                 "scale": {"entities": scale["entities"], "categories": scale["categories"], "values": scale["values"]}})
                expected_inventory.append({"seed": seed, "partition": part, "entities": scale["entities"], "count": 1})
        rel = "data/fit_worlds.jsonl" if part == "train" else ("data/development_worlds.jsonl" if part == "development" and partition == "confirmation" else f"data/{part}_worlds.jsonl")
        raw = b"".join((json.dumps(row, sort_keys=True) + "\n").encode() for row in rows)
        world_files[part] = write_bytes(root, rel, raw)
    expected_inventory = sorted(expected_inventory, key=lambda r: (r["seed"], r["partition"], r["entities"]))
    fit_worlds = world_files["train"]
    worlds = world_files[partition]
    development_worlds = world_files.get("development") if partition == "confirmation" else None
    input_items = [{"role": "fit_worlds", "path": fit_worlds["path"], "sha256": fit_worlds["sha256"]},
                   {"role": "worlds", "path": worlds["path"], "sha256": worlds["sha256"]}]
    if development_worlds:
        input_items.append({"role": "development_worlds", "path": development_worlds["path"], "sha256": development_worlds["sha256"]})
    audit = write_json(root, f"reports/{partition}/dataset_audit.json", {
        "status": "PASS", "input_file_hashes": input_items, "world_inventory": expected_inventory,
    })
    source_audit = write_json(root, f"reports/{partition}/source_audit.json", {"status": "PASS", "commit": "a" * 40})
    route_groups = {}
    if {"A", "B"} <= set(routes):
        route_groups["h1"] = ["A", "B"]
    if {"C", "D"} <= set(routes):
        route_groups["h2"] = ["C", "D"]
    if {"E", "G"} <= set(routes):
        route_groups["h3"] = ["E", "G"]
    if "O" in routes:
        route_groups["o"] = ["O"]
    route_payloads = {name: {} for name in route_groups}
    combined_payloads = {"predictions": b"", "extractions": b"", "timing_records": b""}
    route_report_refs = {}
    for name, child_routes in route_groups.items():
        child_dir = root / f"data/{partition}/routes/{name}"
        child_dir.mkdir(parents=True, exist_ok=True)
        for role, filename in (("predictions", "predictions.jsonl"), ("extractions", "extractions.jsonl"),
                               ("timing_records", "timing_records.jsonl")):
            payload = (json.dumps({"route_group": name, "role": role}, sort_keys=True) + "\n").encode()
            route_payloads[name][role] = write_bytes(root, f"data/{partition}/routes/{name}/{filename}", payload)
            combined_payloads[role] += payload
        child_payloads = route_payloads[name]
        child_report = {"status": "ROUTE_COMPLETE" if name == "o" else "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY",
                        "partition": partition,
                        "routes": child_routes if name != "o" else None,
                        "route": "O" if name == "o" else None,
                        "worlds_sha256": worlds["sha256"] if name == "o" else None,
                        "input_hashes": {"worlds": worlds["sha256"], **({"fit_worlds": fit_worlds["sha256"]} if name in {"h1", "h3"} else {})},
                        "output_hashes": {"predictions.jsonl": child_payloads["predictions"]["sha256"],
                                          "extractions.jsonl": child_payloads["extractions"]["sha256"],
                                          "timing_records.jsonl": child_payloads["timing_records"]["sha256"]},
                        "predictions_sha256": child_payloads["predictions"]["sha256"],
                        "extractions_sha256": child_payloads["extractions"]["sha256"],
                        "timing_records_sha256": child_payloads["timing_records"]["sha256"]}
        report_entry = write_json(root, f"data/{partition}/routes/{name}/runner_report.json", child_report)
        route_report_refs[name] = report_entry
    predictions = write_bytes(root, f"data/{partition}/predictions.jsonl", combined_payloads["predictions"])
    extractions = write_bytes(root, f"data/{partition}/extractions.jsonl", combined_payloads["extractions"])
    timings = write_bytes(root, f"data/{partition}/timings.jsonl", combined_payloads["timing_records"])
    extraction_routes = sorted(set(routes) & {"A", "B", "C", "F", "O"})
    extraction_replay = write_json(root, f"reports/{partition}/extraction_replay.json", {
        "status": "PASS", "worlds_sha256": worlds["sha256"], "extractions_sha256": extractions["sha256"],
        "expected_routes": routes, "expected_h2_groups": [],
        "routes": {route: {"mode": "fixture", "scoped_world_count": 1} for route in extraction_routes},
    })
    prediction_replay = write_json(root, f"reports/{partition}/prediction_replay.json", {
        "status": "PASS", "partition": partition, "worlds_path_sha256": worlds["sha256"], "predictions_path_sha256": predictions["sha256"],
        "expected_routes": routes, "expected_h2_groups": [],
    })
    timing_replay = write_json(root, f"reports/{partition}/timing_replay.json", {
        "status": "PASS", "partition": partition, "worlds_path_sha256": worlds["sha256"], "timing_records_sha256": timings["sha256"],
        "expected_routes": routes,
    })
    stats = write_json(root, f"reports/{partition}/statistics.json", {
        "status": "PASS", "extraction_replay_sha256": extraction_replay["sha256"],
        "prediction_replay_sha256": prediction_replay["sha256"], "timing_replay_sha256": timing_replay["sha256"],
    })
    preflight_rel = verifier.PREFLIGHT
    preflight = write_bytes(root, preflight_rel, (ROOT / preflight_rel).read_bytes())
    code_files = []
    for role, relpath in sorted(verifier.CODE_ROLE_PATHS.items()):
        payload = (root / relpath).read_bytes() if role == "study_spec" else f"# fixture stub for {role}\n".encode()
        code_files.append(write_bytes(root, relpath, payload) | {"role": role})

    fit_configuration = {}
    expected_learned = []
    if "B" in routes:
        fit_configuration["B"] = {
            "architecture": {"type": "affine_token_classifier", "in_features": 384, "out_features": 7},
            "encoder_frozen": True, "cache_dtype": "float16", "epochs": 3, "batch_size": 256,
            "optimizer": "AdamW", "learning_rate": 0.001, "weight_decay": 0.01, "threads": 1,
            "training_precision": "float32", "seed_policy": "registered_seed_per_head",
        }
        for seed in spec["partition_seeds"]:
            expected_learned.append(("B", seed, None))
    if "G" in routes:
        fit_configuration["G"] = {
            "architecture": {"type": "mlp", "hidden_features": 128, "activation": "ReLU", "dropout": 0.0,
                             "input": "flattened_entity_category_and_category_value_adjacency_plus_query_one_hot", "output": "value_class"},
            "epochs": 20, "batch_size": 512, "optimizer": "AdamW", "learning_rate": 0.001,
            "weight_decay": 0.01, "threads": 1, "training_precision": "float32", "seed_policy": "registered_seed_per_head_scale",
        }
        expected_learned.extend(("G", seed, scale) for seed in spec["partition_seeds"] for scale in (16, 64))
    learned_artifacts = []
    for route, seed, scale in expected_learned:
        scale_label = "shared" if scale is None else str(scale)
        rel = f"models/{route}/seed_{seed}/scale_{scale_label}/head.safetensors"
        entry = write_bytes(root, rel, f"synthetic state for {route}/{seed}/{scale_label}\n".encode())
        learned_artifacts.append({**entry, "route": route, "seed": seed, "scale_entities": scale, "format": "safetensors"})
    expected_models = {}
    if "B" in routes:
        expected_models["minilm"] = "sentence-transformers/all-MiniLM-L6-v2"
    if any(route in {"C", "D"} for route in routes):
        expected_models["flan_t5_small"] = "google/flan-t5-small"
    preflight_value = json.loads((ROOT / verifier.PREFLIGHT).read_text())
    model_artifacts = {
        key: {"model_id": model_id, "revision": preflight_value["models"][model_id]["revision"],
              "preflight_sha256": preflight["sha256"]}
        for key, model_id in expected_models.items()
    }
    models_loaded = {}
    for key, model_id in expected_models.items():
        files = []
        for filename, metadata in preflight_value["models"][model_id]["files"].items():
            files.append({"filename": filename, "bytes": metadata["size_bytes"],
                          "sha256": metadata.get("lfs_sha256") or hashlib.sha256(f"fixture:{key}:{filename}".encode()).hexdigest(),
                          "git_blob_sha1": metadata.get("git_blob")})
        models_loaded[key] = {"model_id": model_id, "revision": preflight_value["models"][model_id]["revision"], "files": files}
    for name in ("h1", "h2"):
        if name not in route_report_refs:
            continue
        child_path = root / route_report_refs[name]["path"]
        child = json.loads(child_path.read_text())
        model_key = "minilm" if name == "h1" else "flan_t5_small"
        child_model_id = expected_models[model_key]
        child["model"] = {"model_id": child_model_id,
                          "revision": preflight_value["models"][child_model_id]["revision"],
                          "files": models_loaded[model_key]["files"]}
        write_json(root, route_report_refs[name]["path"], child)
        route_report_refs[name] = {"path": route_report_refs[name]["path"],
                                   "bytes": (root / route_report_refs[name]["path"]).stat().st_size,
                                   "sha256": hashlib.sha256((root / route_report_refs[name]["path"]).read_bytes()).hexdigest()}
    runner_report = write_json(root, f"reports/{partition}/runner_report.json", {
        "status": "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY", "partition": partition,
        "routes": routes, "models_loaded": models_loaded, "model_artifacts": model_artifacts,
        "route_reports": route_report_refs,
    })
    artifacts = {
        "model_preflight": preflight, "fit_worlds": fit_worlds, "worlds": worlds,
        "dataset_audit": audit, "source_audit": source_audit, "runner_report": runner_report, "extractions": extractions,
        "extraction_replay": extraction_replay, "predictions": predictions,
        "prediction_replay": prediction_replay, "timing_records": timings,
        "timing_replay": timing_replay, "statistics_result": stats,
    }
    if development_worlds:
        artifacts["development_worlds"] = development_worlds
    development_manifest = None
    if partition == "confirmation":
        if development_manifest_bytes is None:
            raise ValueError("confirmation fixture requires a development manifest")
        development_manifest = write_bytes(root, "results/development/run_manifest.json", development_manifest_bytes)
        artifacts["development_manifest"] = development_manifest
    authorization = None
    if partition == "confirmation":
        authorization = write_json(root, "reports/development_authorization.json", {
            "status": auth_status, "confirmation_dataset_generation_allowed": auth_status == "PASS",
            "development_manifest_sha256": development_manifest["sha256"], "development_run_id": "fixture-development",
            "lanes": {"H3": {"status": "ELIGIBLE"}},
        })
        artifacts["development_authorization_report"] = authorization
    manifest = {
        "schema_version": 2, "study_id": "controlled_property_inheritance_001",
        "run_id": f"fixture-{partition}", "partition": partition, "routes": routes,
        "expected_h2_groups": [], "expected_world_inventory": expected_inventory,
        "fit_configuration": fit_configuration, "fit_configuration_sha256": verifier._canonical_sha256(fit_configuration),
        "learned_artifacts": learned_artifacts, "scored_lanes": ["H3"] if partition == "confirmation" else [],
        "artifacts": artifacts, "development_authorization": authorization,
        "code": {"commit": "a" * 40, "files": code_files},
        "environment": {"python": "3.fixture", "platform": "fixture-os", "cpu_model": "fixture-cpu", "device": "cpu",
                         "backend": "fixture-backend", "precision": "float32", "threads": 1, "clock_policy": "fixture-only"},
        "model_artifacts": model_artifacts,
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

        route_report_root = base / "route_report_mutation"
        route_report_root.mkdir()
        route_path, route_manifest = build_bundle(route_report_root)
        child_report_path = route_report_root / "data/development/routes/h3/runner_report.json"
        child_report = json.loads(child_report_path.read_text())
        child_report["routes"] = ["E"]
        child_report_bytes = (json.dumps(child_report, sort_keys=True) + "\n").encode()
        child_report_path.write_bytes(child_report_bytes)
        runner_entry = route_manifest["artifacts"]["runner_report"]
        runner_path = route_report_root / runner_entry["path"]
        runner_value = json.loads(runner_path.read_text())
        h3_ref = runner_value["route_reports"]["h3"]
        h3_ref["sha256"] = hashlib.sha256(child_report_bytes).hexdigest()
        h3_ref["bytes"] = len(child_report_bytes)
        runner_payload = (json.dumps(runner_value, sort_keys=True) + "\n").encode()
        runner_path.write_bytes(runner_payload)
        runner_entry["sha256"] = hashlib.sha256(runner_payload).hexdigest()
        runner_entry["bytes"] = len(runner_payload)
        write_json(route_report_root, route_path.relative_to(route_report_root).as_posix(), route_manifest)
        route_report_bad = verifier.verify_manifest(route_path, route_report_root, verify_git_tree=False)
        cases["detached_route_report_rejected"] = {
            "pass": any(error == "route_report_route_scope_mismatch:h3" for error in route_report_bad["errors"]),
            "errors": route_report_bad["errors"],
        }

        extraction_root = base / "extraction_mutation"
        extraction_root.mkdir()
        extraction_path, extraction_manifest = build_bundle(extraction_root)
        extraction_entry = extraction_manifest["artifacts"]["extractions"]
        extraction_file = extraction_root / extraction_entry["path"]
        extraction_file.write_bytes(b"mutated raw extraction records\n")
        extraction_manifest["artifacts"]["extractions"] = write_bytes(extraction_root, extraction_entry["path"], extraction_file.read_bytes())
        write_json(extraction_root, extraction_path.relative_to(extraction_root).as_posix(), extraction_manifest)
        extraction_bad = verifier.verify_manifest(extraction_path, extraction_root, verify_git_tree=False)
        cases["raw_extraction_change_rejected_by_independent_replay_hash"] = {
            "pass": "extraction_replay_hash_mismatch" in extraction_bad["errors"], "errors": extraction_bad["errors"],
        }

        inventory_root = base / "missing_world"
        inventory_root.mkdir()
        inventory_path, inventory_manifest = build_bundle(inventory_root)
        fit_entry = inventory_manifest["artifacts"]["fit_worlds"]
        fit_path = inventory_root / fit_entry["path"]
        fit_lines = fit_path.read_bytes().splitlines(keepends=True)
        fit_path.write_bytes(b"".join(fit_lines[1:]))
        inventory_manifest["artifacts"]["fit_worlds"] = write_bytes(inventory_root, fit_entry["path"], fit_path.read_bytes())
        refresh_audit_hash(inventory_root, inventory_manifest, "fit_worlds")
        write_json(inventory_root, inventory_path.relative_to(inventory_root).as_posix(), inventory_manifest)
        incomplete = verifier.verify_manifest(inventory_path, inventory_root, verify_git_tree=False)
        cases["missing_world_rejected_even_when_hashes_refresh"] = {"pass": "world_inventory_exact_count_mismatch" in incomplete["errors"], "errors": incomplete["errors"]}

        seed_root = base / "missing_seed"
        seed_root.mkdir()
        seed_path, seed_manifest = build_bundle(seed_root)
        seed_entry = seed_manifest["artifacts"]["fit_worlds"]
        seed_file = seed_root / seed_entry["path"]
        seed_rows = [json.loads(line) for line in seed_file.read_text().splitlines()]
        seed_file.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in seed_rows if row["seed"] != 11))
        seed_manifest["artifacts"]["fit_worlds"] = write_bytes(seed_root, seed_entry["path"], seed_file.read_bytes())
        refresh_audit_hash(seed_root, seed_manifest, "fit_worlds")
        write_json(seed_root, seed_path.relative_to(seed_root).as_posix(), seed_manifest)
        seed_bad = verifier.verify_manifest(seed_path, seed_root, verify_git_tree=False)
        cases["missing_registered_seed_rejected"] = {"pass": "world_inventory_exact_count_mismatch" in seed_bad["errors"], "errors": seed_bad["errors"]}

        leakage_root = base / "partition_leakage"
        leakage_root.mkdir()
        leakage_path, leakage_manifest = build_bundle(leakage_root)
        eval_entry = leakage_manifest["artifacts"]["worlds"]
        eval_file = leakage_root / eval_entry["path"]
        eval_rows = [json.loads(line) for line in eval_file.read_text().splitlines()]
        eval_rows[0]["partition"] = "train"
        eval_file.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in eval_rows))
        leakage_manifest["artifacts"]["worlds"] = write_bytes(leakage_root, eval_entry["path"], eval_file.read_bytes())
        refresh_audit_hash(leakage_root, leakage_manifest, "worlds")
        write_json(leakage_root, leakage_path.relative_to(leakage_root).as_posix(), leakage_manifest)
        leakage_bad = verifier.verify_manifest(leakage_path, leakage_root, verify_git_tree=False)
        cases["train_evaluation_partition_leak_rejected"] = {"pass": any(error.startswith("world_partition_leak:worlds:") for error in leakage_bad["errors"]), "errors": leakage_bad["errors"]}

        audit_scope_root = base / "audit_role_omission"
        audit_scope_root.mkdir()
        audit_scope_path, audit_scope_manifest = build_bundle(audit_scope_root)
        audit_entry = audit_scope_manifest["artifacts"]["dataset_audit"]
        audit_file = audit_scope_root / audit_entry["path"]
        audit_report = json.loads(audit_file.read_text())
        audit_report["input_file_hashes"] = [row for row in audit_report["input_file_hashes"] if row["role"] != "worlds"]
        audit_scope_manifest["artifacts"]["dataset_audit"] = write_json(audit_scope_root, audit_entry["path"], audit_report)
        write_json(audit_scope_root, audit_scope_path.relative_to(audit_scope_root).as_posix(), audit_scope_manifest)
        audit_scope_bad = verifier.verify_manifest(audit_scope_path, audit_scope_root, verify_git_tree=False)
        cases["dataset_audit_role_omission_rejected"] = {"pass": "dataset_audit_input_role_scope_mismatch" in audit_scope_bad["errors"], "errors": audit_scope_bad["errors"]}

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
        write_json(replay_root, replay_path.relative_to(replay_root).as_posix(), replay_manifest)
        replay_bad = verifier.verify_manifest(replay_path, replay_root, verify_git_tree=False)
        cases["cross_report_hash_mismatch_rejected"] = {"pass": "prediction_replay_hash_mismatch" in replay_bad["errors"], "errors": replay_bad["errors"]}

        model_root = base / "missing_model"
        model_root.mkdir()
        model_path, model_manifest = build_bundle(model_root, routes=["B", "E", "G"])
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
        write_json(model_root, model_path.relative_to(model_root).as_posix(), model_manifest)
        model_bad = verifier.verify_manifest(model_path, model_root, verify_git_tree=False)
        cases["wrong_pinned_model_identity_rejected"] = {"pass": "pinned_model_identity_mismatch:minilm" in model_bad["errors"], "errors": model_bad["errors"]}

        model_valid_root = base / "model_metadata_valid"
        model_valid_root.mkdir()
        model_valid_path, model_valid_manifest = build_bundle(model_valid_root, routes=["B", "E", "G"])
        model_valid = verifier.verify_manifest(model_valid_path, model_valid_root, verify_git_tree=False)
        cases["pinned_model_metadata_and_runner_hashes_pass_without_weight_copies"] = {
            "pass": model_valid["status"] == "PASS", "errors": model_valid["errors"],
        }

        weight_root = base / "model_weight_digest_mutation"
        weight_root.mkdir()
        weight_path, weight_manifest = build_bundle(weight_root, routes=["B", "E", "G"])
        runner_entry = weight_manifest["artifacts"]["runner_report"]
        runner_value = json.loads((weight_root / runner_entry["path"]).read_text())
        runner_value["models_loaded"]["minilm"]["files"][0]["sha256"] = "0" * 64
        weight_manifest["artifacts"]["runner_report"] = write_json(weight_root, runner_entry["path"], runner_value)
        write_json(weight_root, weight_path.relative_to(weight_root).as_posix(), weight_manifest)
        weight_bad = verifier.verify_manifest(weight_path, weight_root, verify_git_tree=False)
        cases["changed_loaded_weight_digest_rejected"] = {
            "pass": "runner_loaded_model_weight_mismatch:minilm:model.safetensors" in weight_bad["errors"],
            "errors": weight_bad["errors"],
        }

        tokenizer_root = base / "model_tokenizer_blob_mutation"
        tokenizer_root.mkdir()
        tokenizer_path, tokenizer_manifest = build_bundle(tokenizer_root, routes=["B", "E", "G"])
        runner_entry = tokenizer_manifest["artifacts"]["runner_report"]
        runner_value = json.loads((tokenizer_root / runner_entry["path"]).read_text())
        tokenizer = next(row for row in runner_value["models_loaded"]["minilm"]["files"] if row["filename"] == "tokenizer.json")
        tokenizer["git_blob_sha1"] = "0" * 40
        tokenizer_manifest["artifacts"]["runner_report"] = write_json(tokenizer_root, runner_entry["path"], runner_value)
        write_json(tokenizer_root, tokenizer_path.relative_to(tokenizer_root).as_posix(), tokenizer_manifest)
        tokenizer_bad = verifier.verify_manifest(tokenizer_path, tokenizer_root, verify_git_tree=False)
        cases["changed_tokenizer_blob_rejected"] = {
            "pass": "runner_loaded_model_git_blob_mismatch:minilm:tokenizer.json" in tokenizer_bad["errors"],
            "errors": tokenizer_bad["errors"],
        }

        missing_file_root = base / "model_missing_file"
        missing_file_root.mkdir()
        missing_file_path, missing_file_manifest = build_bundle(missing_file_root, routes=["B", "E", "G"])
        runner_entry = missing_file_manifest["artifacts"]["runner_report"]
        runner_value = json.loads((missing_file_root / runner_entry["path"]).read_text())
        runner_value["models_loaded"]["minilm"]["files"].pop()
        missing_file_manifest["artifacts"]["runner_report"] = write_json(missing_file_root, runner_entry["path"], runner_value)
        write_json(missing_file_root, missing_file_path.relative_to(missing_file_root).as_posix(), missing_file_manifest)
        missing_file_bad = verifier.verify_manifest(missing_file_path, missing_file_root, verify_git_tree=False)
        cases["missing_loaded_model_file_rejected"] = {
            "pass": "runner_loaded_model_file_scope_mismatch:minilm" in missing_file_bad["errors"],
            "errors": missing_file_bad["errors"],
        }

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

        fit_change_root = base / "confirmation_fit_change"
        fit_change_root.mkdir()
        shutil.copytree(source_dev_root, fit_change_root, dirs_exist_ok=True)
        fit_change_path, fit_change_manifest = build_bundle(fit_change_root, "confirmation", "PASS", source_dev_path.read_bytes())
        fit_entry = fit_change_manifest["artifacts"]["fit_worlds"]
        fit_path = fit_change_root / fit_entry["path"]
        fit_bytes = fit_path.read_bytes().replace(b"fixture_11_train", b"fixture_99_train", 1)
        fit_change_manifest["artifacts"]["fit_worlds"] = write_bytes(fit_change_root, fit_entry["path"], fit_bytes)
        refresh_audit_hash(fit_change_root, fit_change_manifest, "fit_worlds")
        write_json(fit_change_root, fit_change_path.relative_to(fit_change_root).as_posix(), fit_change_manifest)
        fit_change = verifier.verify_manifest(fit_change_path, fit_change_root, verify_git_tree=False)
        cases["confirmation_fit_input_change_rejected"] = {"pass": "confirmation_fit_worlds_differ_from_development" in fit_change["errors"], "errors": fit_change["errors"]}

        head_swap_root = base / "confirmation_head_swap"
        head_swap_root.mkdir()
        shutil.copytree(source_dev_root, head_swap_root, dirs_exist_ok=True)
        head_swap_path, head_swap_manifest = build_bundle(head_swap_root, "confirmation", "PASS", source_dev_path.read_bytes())
        g_entries = [i for i, item in enumerate(head_swap_manifest["learned_artifacts"]) if item["route"] == "G"]
        a, b = g_entries[:2]
        head_swap_manifest["learned_artifacts"][a], head_swap_manifest["learned_artifacts"][b] = head_swap_manifest["learned_artifacts"][b], head_swap_manifest["learned_artifacts"][a]
        write_json(head_swap_root, head_swap_path.relative_to(head_swap_root).as_posix(), head_swap_manifest)
        head_swap = verifier.verify_manifest(head_swap_path, head_swap_root, verify_git_tree=False)
        cases["confirmation_learned_head_swap_rejected"] = {"pass": "confirmation_learned_artifacts_mismatch" in head_swap["errors"], "errors": head_swap["errors"]}

        missing_head_root = base / "missing_learned_head"
        missing_head_root.mkdir()
        missing_head_path, missing_head_manifest = build_bundle(missing_head_root)
        missing_head_manifest["learned_artifacts"].pop()
        write_json(missing_head_root, missing_head_path.relative_to(missing_head_root).as_posix(), missing_head_manifest)
        missing_head = verifier.verify_manifest(missing_head_path, missing_head_root, verify_git_tree=False)
        cases["missing_learned_head_rejected"] = {"pass": "learned_artifact_scope_mismatch" in missing_head["errors"], "errors": missing_head["errors"]}

        config_change_root = base / "confirmation_fit_config_change"
        config_change_root.mkdir()
        shutil.copytree(source_dev_root, config_change_root, dirs_exist_ok=True)
        config_change_path, config_change_manifest = build_bundle(config_change_root, "confirmation", "PASS", source_dev_path.read_bytes())
        config_change_manifest["fit_configuration"]["G"]["learning_rate"] = 0.002
        config_change_manifest["fit_configuration_sha256"] = verifier._canonical_sha256(config_change_manifest["fit_configuration"])
        write_json(config_change_root, config_change_path.relative_to(config_change_root).as_posix(), config_change_manifest)
        config_change = verifier.verify_manifest(config_change_path, config_change_root, verify_git_tree=False)
        cases["confirmation_fit_config_change_rejected"] = {"pass": "confirmation_fit_configuration_mismatch" in config_change["errors"], "errors": config_change["errors"]}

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
        write_json(auth_mutation_root, auth_mutation_path.relative_to(auth_mutation_root).as_posix(), auth_manifest)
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
