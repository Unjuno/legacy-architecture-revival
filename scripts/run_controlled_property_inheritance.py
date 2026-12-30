#!/usr/bin/env python3
"""Integrated registered runner for controlled property inheritance.

This orchestration layer never generates evaluation data. It validates source
and model provenance before opening world files, runs the frozen route slices,
preserves raw outputs, performs independent audit/replay/statistics, and emits a
schema-v2 manifest. It deliberately leaves confirmation authorization to the
development finalizer and requires that authorization before confirmation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.verify_controlled_property_run_manifest import (  # noqa: E402
    CODE_ROLE_PATHS, PREFLIGHT, SPEC_PATH, _canonical_sha256, _expected_world_inventory,
    verify_manifest,
)

CANONICAL_ROUTES = ("A", "B", "C", "D", "E", "G", "O")
LANE_ROUTES = {"H1": {"A", "B"}, "H2": {"C", "D"}, "H3": {"E", "G"}}
MODEL_ROUTE = {"minilm": ("sentence-transformers/all-MiniLM-L6-v2", {"B"}),
               "flan_t5_small": ("google/flan-t5-small", {"C", "D"})}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def artifact(path: Path) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(ROOT.resolve()) or not resolved.is_file():
        raise ValueError(f"artifact must be a repository file: {path}")
    return {"path": resolved.relative_to(ROOT.resolve()).as_posix(),
            "bytes": resolved.stat().st_size, "sha256": sha256(resolved)}


def create_owned_output_dir(path: Path) -> Path:
    """Create a new in-repository run directory; never reuse an old one."""
    resolved = path.resolve()
    if not resolved.is_relative_to(ROOT.resolve()):
        raise ValueError("registered output must be inside the repository")
    if resolved.exists():
        raise ValueError("registered output must be a new, nonexistent directory")
    resolved.mkdir(parents=True, exist_ok=False)
    return resolved


def persist_failure_if_owned(output: Path, owned: bool, result: dict) -> bool:
    """Preserve failure metadata only in a directory created by this run."""
    resolved = output.resolve()
    if not owned or not resolved.is_relative_to(ROOT.resolve()) or not resolved.is_dir():
        return False
    failure_path = resolved / "failure.json"
    if failure_path.exists():
        return False
    failure_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return True


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def run(command: list[str], log_path: Path) -> None:
    started = time.perf_counter_ns()
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    log_path.write_text(json.dumps({"command": command, "returncode": result.returncode,
                                    "elapsed_wall_ns": time.perf_counter_ns() - started,
                                    "stdout": result.stdout, "stderr": result.stderr},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"route or verifier subprocess failed ({result.returncode}); see {log_path}")


def append_jsonl_file(source: Path, target: Path) -> int:
    """Append one child's JSONL without materializing decoded rows in memory."""
    row_count = 0
    last_byte = b""
    with source.open("rb") as src, target.open("ab") as dst:
        while True:
            block = src.read(1 << 20)
            if not block:
                break
            dst.write(block)
            row_count += block.count(b"\n")
            last_byte = block[-1:]
    if source.stat().st_size and last_byte != b"\n":
        raise ValueError(f"child JSONL does not end on a complete line: {source}")
    return row_count


def git_head() -> str:
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def require_clean_tree() -> str:
    commit = git_head()
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
    if status.stdout.strip():
        raise ValueError("registered runner requires a clean committed source tree")
    return commit


def validate_route_set(routes: list[str]) -> None:
    if not routes or len(set(routes)) != len(routes) or any(route not in CANONICAL_ROUTES for route in routes):
        raise ValueError("routes must be a unique nonempty subset of A/B/C/D/E/G/O; F is not frozen")
    selected = set(routes)
    for lane, pair in LANE_ROUTES.items():
        present = selected & pair
        if present and present != pair:
            raise ValueError(f"{lane} must include its complete registered pair: {sorted(pair)}")


def validate_source_audit(path: Path, commit: str) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_file():
        raise ValueError("source audit report must resolve to a regular file")
    audit = read_json(resolved)
    if audit.get("status") != "PASS" or audit.get("commit") != commit:
        raise ValueError("independent source audit must PASS and bind the exact committed source HEAD")
    expected_paths = set(CODE_ROLE_PATHS.values())
    reviewed = audit.get("reviewed_paths")
    if not isinstance(reviewed, list) or set(reviewed) != expected_paths or len(reviewed) != len(expected_paths):
        raise ValueError("source audit must list every required code role exactly once")
    expected_hashes = {relative: sha256(ROOT / relative) for relative in expected_paths}
    if audit.get("code_sha256") != expected_hashes:
        raise ValueError("source audit code hash inventory differs from the committed code roles")
    if audit.get("data_generation_recommendation") != "ALLOW_DEVELOPMENT":
        raise ValueError("source audit did not explicitly allow the development generation gate")
    if audit.get("confirmation_gate_retained") is not True:
        raise ValueError("source audit must explicitly retain the confirmation gate")
    return audit


def validate_preflight_and_models(routes: list[str], model_dirs: dict[str, Path], preflight_path: Path) -> tuple[dict, dict]:
    preflight_path = preflight_path.resolve(strict=True)
    if preflight_path != (ROOT / PREFLIGHT).resolve(strict=True):
        raise ValueError("model preflight must use the frozen repository artifact")
    preflight = read_json(preflight_path)
    loaded = {}
    model_artifacts = {}
    preflight_hash = sha256(preflight_path)
    for key, (model_id, needed_routes) in MODEL_ROUTE.items():
        if not (set(routes) & needed_routes):
            continue
        if key not in model_dirs:
            raise ValueError(f"pinned local model directory required for {key}; no implicit downloads")
        entry = preflight.get("models", {}).get(model_id)
        if not isinstance(entry, dict):
            raise ValueError(f"model missing from pinned preflight: {model_id}")
        directory = model_dirs[key].resolve(strict=True)
        observed_files = []
        for name, metadata in sorted(entry.get("files", {}).items()):
            file_path = directory / name
            if not file_path.is_file() or file_path.is_symlink():
                raise ValueError(f"required pinned model file missing or symlinked: {key}/{name}")
            actual_sha = sha256(file_path)
            if file_path.stat().st_size != metadata.get("size_bytes"):
                raise ValueError(f"pinned model file size mismatch: {key}/{name}")
            if metadata.get("lfs_sha256") and actual_sha != metadata["lfs_sha256"]:
                raise ValueError(f"pinned model weight hash mismatch: {key}/{name}")
            blob_sha1 = None
            if metadata.get("git_blob"):
                blob = subprocess.run(["git", "hash-object", str(file_path)], cwd=ROOT,
                                      capture_output=True, text=True, check=True).stdout.strip()
                if blob != metadata["git_blob"]:
                    raise ValueError(f"pinned model tokenizer/config blob mismatch: {key}/{name}")
                blob_sha1 = blob
            observed_files.append({"filename": name, "bytes": file_path.stat().st_size,
                                   "sha256": actual_sha, **({"git_blob_sha1": blob_sha1} if blob_sha1 else {})})
        loaded[key] = {"model_id": model_id, "revision": entry.get("revision"), "files": observed_files}
        model_artifacts[key] = {"model_id": model_id, "revision": entry.get("revision"),
                                "preflight_sha256": preflight_hash}
    return {"models_loaded": loaded, "model_artifacts": model_artifacts}, preflight


def validate_confirmation(args: argparse.Namespace, routes: list[str], fit_worlds: Path,
                          development_worlds: Path | None) -> tuple[dict, dict] | tuple[None, None]:
    if args.partition != "confirmation":
        return None, None
    if not args.development_manifest or not args.authorization or not development_worlds:
        raise ValueError("confirmation requires verified development manifest, authorization and development worlds")
    dev_path = args.development_manifest.resolve(strict=True)
    auth_path = args.authorization.resolve(strict=True)
    dev = read_json(dev_path); auth = read_json(auth_path)
    verified = verify_manifest(dev_path, ROOT)
    if dev.get("partition") != "development" or verified.get("status") != "PASS":
        raise ValueError("confirmation development manifest failed independent verification")
    if (auth.get("status") != "PASS" or auth.get("confirmation_dataset_generation_allowed") is not True
            or auth.get("development_manifest_sha256") != sha256(dev_path)
            or auth.get("development_run_id") != dev.get("run_id")):
        raise ValueError("confirmation authorization missing or not bound to the development manifest")
    if dev.get("artifacts", {}).get("fit_worlds", {}).get("sha256") != sha256(fit_worlds):
        raise ValueError("confirmation training worlds differ from development")
    if dev.get("artifacts", {}).get("worlds", {}).get("sha256") != sha256(development_worlds):
        raise ValueError("confirmation development-world input differs from authorized development")
    selected_lanes = {lane for lane, pair in LANE_ROUTES.items() if set(routes) & pair}
    if "O" in routes:
        selected_lanes.add("H1")
    if any(auth.get("lanes", {}).get(lane, {}).get("status") != "ELIGIBLE" for lane in selected_lanes):
        raise ValueError("one or more selected confirmation lanes are not eligible")
    return dev, auth


def run_registered(args: argparse.Namespace) -> dict:
    run_wall_start = time.perf_counter_ns()
    run_cpu_start = time.process_time_ns()
    children_start = resource.getrusage(resource.RUSAGE_CHILDREN)
    routes = sorted(args.routes.split(","), key=CANONICAL_ROUTES.index)
    validate_route_set(routes)
    commit = require_clean_tree()
    output = args.output_dir.resolve()
    if not output.is_relative_to(ROOT.resolve()):
        raise ValueError("registered output must be inside the repository")

    # Check all non-task provenance and access controls before opening world files.
    validate_source_audit(args.source_audit, commit)
    model_binding, preflight = validate_preflight_and_models(
        routes, {"minilm": args.minilm_dir, "flan_t5_small": args.flan_dir}, args.model_preflight)
    fit_path = args.fit_worlds.resolve(strict=True); worlds_path = args.worlds.resolve(strict=True)
    development_worlds = args.development_worlds.resolve(strict=True) if args.development_worlds else None
    dev_manifest, authorization = validate_confirmation(args, routes, fit_path, development_worlds)

    output = create_owned_output_dir(output)
    args._output_owned = True
    (output / "routes").mkdir(); (output / "logs").mkdir()
    source_audit_path = output / "source_audit.json"
    source_audit_path.write_bytes(args.source_audit.resolve(strict=True).read_bytes())
    # Revalidate the preserved copy so the exact report in the run bundle is
    # the one whose commit and source hashes passed before world access.
    validate_source_audit(source_audit_path, commit)

    # Validate exact complete input inventory before any model fitting/scoring.
    spec = read_json(ROOT / SPEC_PATH)
    expected = _expected_world_inventory(ROOT, args.partition)
    input_roles = {"fit_worlds": fit_path, "worlds": worlds_path}
    if development_worlds:
        input_roles["development_worlds"] = development_worlds
    inventory_path = output / "expected_inventory.json"
    inventory_path.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    audit_path = output / "dataset_audit.json"
    audit_command = [sys.executable, "scripts/audit_controlled_property_inheritance.py",
                     "--input-role", *[f"{role}={path}" for role, path in input_roles.items()],
                     "--expected-inventory", str(inventory_path), "--report", str(audit_path)]
    run(audit_command, output / "logs" / "dataset_audit.json")
    dataset_audit = read_json(audit_path)
    if dataset_audit.get("status") != "PASS":
        raise ValueError("dataset audit did not pass; partial audit artifacts preserved")

    # Route execution follows the frozen A/B, C/D, E/G and optional oracle O slices.
    route_specs: list[tuple[str, list[str]]] = []
    common = ["--mode", "registered", "--partition", args.partition]
    auth_args = (["--development-manifest", str(args.development_manifest), "--authorization", str(args.authorization)]
                 if args.partition == "confirmation" else [])
    if set(routes) & {"A", "B"}:
        route_specs.append(("h1", [sys.executable, "scripts/run_controlled_property_h1.py", "--fit-worlds", str(fit_path),
            "--worlds", str(worlds_path), "--output-dir", str(output / "routes/h1"), *common,
            "--model-dir", str(args.minilm_dir.resolve(strict=True)), *auth_args]))
    if set(routes) & {"C", "D"}:
        route_specs.append(("h2", [sys.executable, "scripts/run_controlled_property_h2.py", "--worlds", str(worlds_path),
            "--output-dir", str(output / "routes/h2"), *common, "--model-dir", str(args.flan_dir.resolve(strict=True)), *auth_args]))
    if set(routes) & {"E", "G"}:
        route_specs.append(("h3", [sys.executable, "scripts/run_controlled_property_h3.py", "--fit-worlds", str(fit_path),
            "--worlds", str(worlds_path), "--output-dir", str(output / "routes/h3"), "--mode", "registered", *auth_args]))
    if "O" in routes:
        route_specs.append(("o", [sys.executable, "scripts/run_controlled_property_o.py", "--worlds", str(worlds_path),
            "--output-dir", str(output / "routes/o"), *common, *auth_args]))

    predictions_path = output / "predictions.jsonl"
    extractions_path = output / "extractions.jsonl"
    timing_path = output / "timing_records.jsonl"
    for path in (predictions_path, extractions_path, timing_path):
        path.touch(exist_ok=False)
    aggregate_counts = {"predictions": 0, "extractions": 0, "timing_records": 0}
    route_reports = {}
    for name, command in route_specs:
        run(command, output / "logs" / f"{name}.json")
        route_dir = output / "routes" / name
        report = read_json(route_dir / "runner_report.json")
        if report.get("status") not in {"RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY", "ROUTE_COMPLETE"}:
            route_reports[name] = report
            raise RuntimeError(f"route {name} incomplete; partial artifacts preserved")
        route_reports[name] = report
        for filename, role in (("predictions.jsonl", "predictions"),
                               ("extractions.jsonl", "extractions"),
                               ("timing_records.jsonl", "timing_records")):
            aggregate_counts[role] += append_jsonl_file(route_dir / filename, output / filename)

    for key, (model_id, required_routes) in MODEL_ROUTE.items():
        if key not in model_binding["models_loaded"]:
            continue
        expected = model_binding["models_loaded"][key]
        expected = {**expected, "files": sorted(expected["files"], key=lambda row: row["filename"])}
        observed = None
        for name, report in route_reports.items():
            if set(report.get("routes", [])) & required_routes:
                model = report.get("model")
                if isinstance(model, dict) and model.get("model_id") == model_id:
                    observed = {"model_id": model.get("model_id"), "revision": model.get("revision"),
                                "files": sorted(model.get("files", []), key=lambda row: row.get("filename", ""))}
                    break
        if observed != expected:
            raise ValueError(f"actual route-loaded model report differs from preflight: {key}")

    h2_groups = []
    if set(routes) & {"C", "D"}:
        h2_groups = [{"seed": seed, "partition": args.partition} for seed in spec["partition_seeds"]]
    h2_group_text = ",".join(f"{row['seed']}:{row['partition']}" for row in h2_groups)

    replay_specs = [
        ("prediction_replay", [sys.executable, "scripts/verify_controlled_property_predictions.py", "--worlds", str(worlds_path),
         "--predictions", str(predictions_path), "--report", str(output / "prediction_replay.json"),
         "--expected-routes", ",".join(routes), "--expected-h2-groups", h2_group_text]),
        ("extraction_replay", [sys.executable, "scripts/verify_controlled_property_extractions.py", "--worlds", str(worlds_path),
         "--extractions", str(extractions_path), "--report", str(output / "extraction_replay.json"),
         "--expected-routes", ",".join(routes), "--expected-h2-groups", h2_group_text]),
        ("timing_replay", [sys.executable, "scripts/verify_controlled_property_timings.py", "--worlds", str(worlds_path),
         "--predictions", str(predictions_path), "--timing-records", str(timing_path), "--report", str(output / "timing_replay.json")]),
    ]
    for name, command in replay_specs:
        run(command, output / "logs" / f"{name}.json")
        if read_json(output / f"{name}.json").get("status") != "PASS":
            raise ValueError(f"{name} failed; raw and partial artifacts are preserved")
    stats_path = output / "statistics_result.json"
    stats_command = [sys.executable, "scripts/derive_controlled_property_statistics.py", "--worlds", str(worlds_path),
        "--predictions", str(predictions_path), "--extractions", str(extractions_path), "--timing-records", str(timing_path),
        "--prediction-replay", str(output / "prediction_replay.json"), "--extraction-replay", str(output / "extraction_replay.json"),
        "--timing-replay", str(output / "timing_replay.json"), "--partition", args.partition, "--routes", ",".join(routes),
        "--report", str(stats_path)]
    run(stats_command, output / "logs" / "statistics.json")
    if read_json(stats_path).get("status") != "PASS":
        raise ValueError("statistics adjudicator failed; complete run artifacts are preserved")

    # Build the schema-v2 object from the files already saved. No payloads are embedded.
    run_id = output.name
    model_artifacts = model_binding["model_artifacts"]
    fit_configuration = {}
    learned_artifacts = []
    for report in route_reports.values():
        fit_configuration.update(report.get("fit_configuration", {}))
        learned_artifacts.extend(report.get("learned_artifacts", []))
    if args.partition == "confirmation":
        fit_configuration = dev_manifest.get("fit_configuration", {})
        learned_artifacts = dev_manifest.get("learned_artifacts", [])
    code_files = []
    for role, relative in sorted(CODE_ROLE_PATHS.items()):
        file_path = ROOT / relative
        code_files.append({"role": role, **artifact(file_path)})
    current_cpu = next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                        if line.startswith("model name")), platform.processor() or "unknown")
    env = {"python": platform.python_version(), "platform": platform.platform(), "cpu_model": current_cpu,
           "device": "cpu", "backend": "torch_cpu_and_python_sparse_marker", "precision": "float32/exact_symbolic",
           "threads": 1, "clock_policy": "perf_counter_ns; batch_size=1; frequency_unspecified"}
    runner_report = {"status": "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY", "partition": args.partition,
                     "routes": routes, **model_binding, "route_reports": {name: artifact(output / "routes" / name / "runner_report.json")
                     for name, _ in route_specs}, "input_hashes": {role: sha256(path) for role, path in input_roles.items()},
                     "output_hashes": {"predictions": sha256(predictions_path), "extractions": sha256(extractions_path),
                                       "timing_records": sha256(timing_path)}, "environment": env,
                     "process_accounting": _process_accounting(run_wall_start, run_cpu_start, children_start)}
    runner_report_path = output / "runner_report.json"
    runner_report_path.write_text(json.dumps(runner_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    artifacts = {
        "model_preflight": artifact(args.model_preflight.resolve(strict=True)),
        "fit_worlds": artifact(fit_path), "worlds": artifact(worlds_path),
        "dataset_audit": artifact(audit_path), "source_audit": artifact(source_audit_path),
        "runner_report": artifact(runner_report_path), "extractions": artifact(extractions_path),
        "extraction_replay": artifact(output / "extraction_replay.json"), "predictions": artifact(predictions_path),
        "prediction_replay": artifact(output / "prediction_replay.json"), "timing_records": artifact(timing_path),
        "timing_replay": artifact(output / "timing_replay.json"), "statistics_result": artifact(stats_path),
    }
    if args.partition == "confirmation":
        artifacts["development_worlds"] = artifact(development_worlds)
        artifacts["development_manifest"] = artifact(args.development_manifest.resolve(strict=True))
        artifacts["development_authorization_report"] = artifact(args.authorization.resolve(strict=True))
    learned = [dict(item) for item in learned_artifacts]
    manifest = {"schema_version": 2, "study_id": spec["study_id"], "run_id": run_id,
        "partition": args.partition, "routes": routes, "expected_h2_groups": h2_groups,
        "expected_world_inventory": expected, "fit_configuration": fit_configuration,
        "fit_configuration_sha256": _canonical_sha256(fit_configuration), "learned_artifacts": learned,
        "scored_lanes": sorted({lane for lane, pair in LANE_ROUTES.items() if set(routes) & pair}
                                | ({"H1"} if "O" in routes else set())),
        "artifacts": artifacts, "development_authorization": None,
        "code": {"commit": commit, "files": code_files}, "environment": env,
        "model_artifacts": model_artifacts}
    if args.partition == "confirmation":
        manifest["development_authorization"] = artifacts["development_authorization_report"]
    manifest_path = output / "run_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    verification = verify_manifest(manifest_path, ROOT)
    (output / "manifest_verification.json").write_text(json.dumps(verification, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if verification.get("status") != "PASS":
        raise ValueError(f"schema-v2 manifest failed verification: {verification.get('errors')}")
    return {"status": "PASS", "run_id": run_id, "manifest": str(manifest_path.relative_to(ROOT)),
            "manifest_sha256": sha256(manifest_path), "routes": routes,
            "prediction_count": aggregate_counts["predictions"],
            "extraction_count": aggregate_counts["extractions"],
            "timing_record_count": aggregate_counts["timing_records"],
            "dataset_audit_status": dataset_audit["status"], "replay_status": "PASS", "statistics_status": "PASS"}


def _process_accounting(wall_start: int, cpu_start: int, children_start) -> dict:
    children_end = resource.getrusage(resource.RUSAGE_CHILDREN)
    parent_end = resource.getrusage(resource.RUSAGE_SELF)
    child_user_ns = max(0, int((children_end.ru_utime - children_start.ru_utime) * 1e9))
    child_system_ns = max(0, int((children_end.ru_stime - children_start.ru_stime) * 1e9))
    parent_peak_rss_kib = int(parent_end.ru_maxrss)
    child_peak_rss_kib = int(children_end.ru_maxrss)
    return {"end_to_end_wall_ns": max(0, time.perf_counter_ns() - wall_start),
            "parent_process_cpu_ns": max(0, time.process_time_ns() - cpu_start),
            "child_user_cpu_ns": child_user_ns, "child_system_cpu_ns": child_system_ns,
            "estimated_total_cpu_ns": max(0, time.process_time_ns() - cpu_start) + child_user_ns + child_system_ns,
            "parent_peak_rss_kib": parent_peak_rss_kib,
            "child_peak_rss_kib": child_peak_rss_kib,
            "conservative_parent_plus_child_peak_rss_kib": parent_peak_rss_kib + child_peak_rss_kib}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partition", choices=("development", "confirmation"), required=True)
    parser.add_argument("--routes", required=True, help="comma-separated registered route IDs; no F")
    parser.add_argument("--fit-worlds", required=True, type=Path)
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--source-audit", required=True, type=Path)
    parser.add_argument("--model-preflight", type=Path, default=ROOT / PREFLIGHT)
    parser.add_argument("--minilm-dir", type=Path)
    parser.add_argument("--flan-dir", type=Path)
    parser.add_argument("--development-worlds", type=Path)
    parser.add_argument("--development-manifest", type=Path)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    args._output_owned = False
    try:
        result = run_registered(args)
    except Exception as exc:
        result = {"status": "RUN_FAILED_PRESERVED_PARTIAL", "error": f"{type(exc).__name__}:{exc}"}
        output = args.output_dir.resolve()
        try:
            persist_failure_if_owned(output, getattr(args, "_output_owned", False), result)
        except OSError as failure_error:
            result["failure_record_error"] = f"{type(failure_error).__name__}:{failure_error}"
        print(json.dumps(result, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
