#!/usr/bin/env python3
"""Run route O, the exact-annotation diagnostic upper bound.

This route is not deployable evidence: it receives oracle triples from each
world's annotations, builds the same two-edge graph used by marker passing,
and reports query-time cost separately from the rest of the text pipeline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.controlled_property_inheritance import runtime
from scripts.generate_controlled_property_inheritance import build_world


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(value)
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run(worlds: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    predictions: list[dict] = []
    extractions: list[dict] = []
    timings: list[dict] = []
    seen_worlds: set[str] = set()
    for world in worlds:
        world_id = world.get("world_id")
        if not isinstance(world_id, str) or world_id in seen_worlds:
            raise ValueError("world_id_missing_or_duplicate")
        seen_worlds.add(world_id)
        facts = world["annotations"]["facts"]
        triples = [(row["relation"], row["subject"], row["object"]) for row in facts]
        questions = world["inputs"]["questions"]
        start_wall = time.perf_counter_ns()
        start_cpu = time.process_time_ns()
        tick = time.perf_counter_ns()
        graph = runtime.build_graph(triples)
        oracle_graph_ns = time.perf_counter_ns() - tick
        for index, (fact, triple) in enumerate(zip(facts, triples, strict=True)):
            relation, subject, object_ = triple
            extractions.append({
                "world_id": world_id, "item_index": index, "route": "O",
                "mode": "factwise", "raw_output": f"{relation}|{subject}|{object_}",
            })
        tick = time.perf_counter_ns()
        answers = [runtime.marker_answer(graph, runtime.parse_query(question["text"], world["scale"]["entities"]))
                   for question in questions]
        query_ns = time.perf_counter_ns() - tick
        tick = time.perf_counter_ns()
        for question, answer in zip(questions, answers, strict=True):
            predictions.append({
                "world_id": world_id, "query_id": question["query_id"],
                "route": "O", "cell": "all", "answer": answer,
            })
        decode_ns = time.perf_counter_ns() - tick
        elapsed_wall = time.perf_counter_ns() - start_wall
        elapsed_cpu = max(1, time.process_time_ns() - start_cpu)
        components = {"oracle_graph_ns": oracle_graph_ns, "query_ns": query_ns, "answer_decode_ns": decode_ns}
        components["answer_decode_ns"] += max(0, elapsed_wall - sum(components.values()))
        timings.append({
            "world_id": world_id, "route": "O", "cell": "all",
            "answer_count": len(questions), "elapsed_wall_ns": sum(components.values()),
            "elapsed_cpu_ns": elapsed_cpu, "components_ns": components,
        })
    return predictions, extractions, timings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("mechanics-only", "registered"), required=True)
    parser.add_argument("--partition", choices=("development", "confirmation"))
    parser.add_argument("--development-manifest", type=Path)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        parser.error(f"refusing to overwrite nonempty output directory: {output_dir}")
    if args.mode == "registered" and args.partition is None:
        raise ValueError("registered mode requires an explicit partition before reading evaluation input")
    if args.mode == "registered" and not output_dir.is_relative_to(ROOT.resolve()):
        raise ValueError("registered output directory must be inside repository")
    if args.partition == "confirmation":
        if args.mode != "registered" or args.development_manifest is None or args.authorization is None:
            raise ValueError("confirmation requires registered mode, development manifest, and authorization")
        manifest_path = args.development_manifest.resolve(strict=True)
        authorization_path = args.authorization.resolve(strict=True)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        authorization = json.loads(authorization_path.read_text(encoding="utf-8"))
        from scripts.verify_controlled_property_run_manifest import verify_manifest
        if manifest.get("partition") != "development" or verify_manifest(manifest_path, ROOT).get("status") != "PASS":
            raise ValueError("development manifest is not independently verified")
        if authorization.get("status") != "PASS" or authorization.get("confirmation_dataset_generation_allowed") is not True:
            raise ValueError("confirmation authorization did not pass")
        if authorization.get("development_manifest_sha256") != sha256(manifest_path) or authorization.get("development_run_id") != manifest.get("run_id"):
            raise ValueError("authorization does not bind the supplied development manifest")
        if authorization.get("lanes", {}).get("H1", {}).get("status") != "ELIGIBLE":
            raise ValueError("development gate did not authorize H1")
        if "O" not in manifest.get("routes", []):
            raise ValueError("development manifest did not include route O")
    worlds = read_jsonl(args.worlds)
    if not worlds:
        raise ValueError("empty evaluation worlds")
    observed_partitions = {world.get("partition") for world in worlds}
    if len(observed_partitions) != 1:
        raise ValueError("evaluation input must contain one partition")
    observed_partition = next(iter(observed_partitions))
    if observed_partition not in {"development", "confirmation"}:
        if args.mode != "mechanics-only":
            raise ValueError("registered input must be development or confirmation")
    elif args.partition is not None and observed_partition != args.partition:
        raise ValueError("evaluation input partition differs from explicit partition")
    if args.mode == "registered" and observed_partition != args.partition:
        raise ValueError("registered evaluation input partition mismatch")
    profile_worlds = [build_world(909091, "train", entities, 0) for entities in (16, 64)]
    warm_wall_start, warm_cpu_start = time.perf_counter_ns(), time.process_time_ns()
    warm_predictions, warm_extractions, warm_timings = run(profile_worlds)
    warmup_report = {"profile_seed": 909091, "profile_partition": "train", "entities": [16, 64],
                     "routes": ["O"], "wall_ns": time.perf_counter_ns() - warm_wall_start,
                     "process_cpu_ns": time.process_time_ns() - warm_cpu_start,
                     "prediction_rows_discarded": len(warm_predictions),
                     "extraction_rows_discarded": len(warm_extractions),
                     "timing_rows_discarded": len(warm_timings),
                     "timing_group_count_discarded": len(warm_timings)}
    output_dir.mkdir(parents=True, exist_ok=True)
    predictions, extractions, timings = run(worlds)
    pred_path = output_dir / "predictions.jsonl"
    ext_path = output_dir / "extractions.jsonl"
    timing_path = output_dir / "timing_records.jsonl"
    write_jsonl(pred_path, predictions)
    write_jsonl(ext_path, extractions)
    write_jsonl(timing_path, timings)
    report = {
        "status": "PASS_MECHANICS_ONLY" if args.mode == "mechanics-only" else "ROUTE_COMPLETE",
        "mode": args.mode, "route": "O", "partition": observed_partition,
        "world_count": len(worlds), "warmup_profile": warmup_report,
        "prediction_count": len(predictions), "extraction_count": len(extractions),
        "timing_group_count": len(timings), "worlds_sha256": sha256(args.worlds),
        "predictions_sha256": sha256(pred_path), "extractions_sha256": sha256(ext_path),
        "timing_records_sha256": sha256(timing_path), "python": sys.version.split()[0],
        "platform": platform.platform(), "cpu_model": next(
            (line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
             if line.startswith("model name")), "unknown"),
        "device": "cpu", "backend": "python_sparse_dict_marker", "precision": "exact_symbolic",
        "threads": 1, "clock_policy": "wall_perf_counter_ns_and_process_time_ns; frequency_unspecified",
        "claim_boundary": "oracle-input diagnostic only; excludes text acquisition and cannot count as deployable performance",
    }
    (output_dir / "runner_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "route", "world_count", "prediction_count", "extraction_count", "timing_group_count")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
