#!/usr/bin/env python3
"""Run the structured-input H3 marker-vs-MLP lane.

This runner is deliberately limited to E/G, so it cannot be mistaken for the
integrated H1/H2 study runner. It writes raw predictions, route-group timings,
and safetensors MLP heads. A mechanics-only mode accepts small temporary inputs;
registered mode enforces the preregistered train/development inventories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file, save_file
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.controlled_property_inheritance import runtime
from scripts.generate_controlled_property_inheritance import build_world


SCALES = (16, 64)
SEEDS = (11, 22, 33, 44, 55)
Q_BY_SCALE = {16: (1, 4, 16), 64: (1, 16, 64)}
FIT_CONFIGURATION = {
    "architecture": {
        "type": "mlp", "hidden_features": 128, "activation": "ReLU", "dropout": 0.0,
        "input": "flattened_entity_category_and_category_value_adjacency_plus_query_one_hot",
        "output": "value_class",
    },
    "epochs": 20, "batch_size": 512, "optimizer": "AdamW", "learning_rate": 0.001,
    "weight_decay": 0.01, "threads": 1, "training_precision": "float32",
    "seed_policy": "registered_seed_per_head_scale",
}


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            rows.append(row)
    return rows


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_manifest(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object in {path}")
    return value


def safe_repo_file(relative: str) -> Path:
    candidate = (ROOT / relative).resolve(strict=True)
    if not candidate.is_relative_to(ROOT.resolve()) or not candidate.is_file():
        raise ValueError("development artifact path is missing or escapes repository")
    return candidate


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def graph_from_world(world: dict) -> tuple[dict[str, str], dict[str, str]]:
    facts = world["annotations"]["facts"]
    triples = [(row["relation"], row["subject"], row["object"]) for row in facts]
    return runtime.build_graph(triples)


def make_training_arrays(worlds: list[dict], entities: int) -> tuple[np.ndarray, np.ndarray]:
    selected = [world for world in worlds if world["scale"]["entities"] == entities]
    if not selected:
        raise ValueError(f"no training worlds at scale {entities}")
    x_rows, y_rows = [], []
    category_count = selected[0]["scale"]["categories"]
    value_count = selected[0]["scale"]["values"]
    for world in selected:
        if world["partition"] != "train":
            raise ValueError("H3 fitting accepts train partition only")
        if world["scale"]["categories"] != category_count or world["scale"]["values"] != value_count:
            raise ValueError("scale dimensions changed within fit data")
        graph = graph_from_world(world)
        base = runtime.make_graph_feature_base(graph, entities, category_count, value_count)
        answer_by_query = {row["query_id"]: row["answer"] for row in world["annotations"]["answers"]}
        for question in world["inputs"]["questions"]:
            entity = runtime.parse_query(question["text"], entities)
            x_rows.append(runtime.make_mlp_feature(base, entity, entities))
            y_rows.append(int(answer_by_query[question["query_id"]][-2:]))
    return np.asarray(x_rows, dtype=np.float32), np.asarray(y_rows, dtype=np.int64)


def make_model(entities: int, categories: int, values: int) -> nn.Sequential:
    feature_count = entities * categories + categories * values + entities
    return nn.Sequential(nn.Linear(feature_count, 128), nn.ReLU(), nn.Linear(128, values))


def fit_head(worlds: list[dict], seed: int, entities: int) -> nn.Sequential:
    scale = next(w["scale"] for w in worlds if w["scale"]["entities"] == entities)
    x, y = make_training_arrays(worlds, entities)
    torch.manual_seed(seed * 100 + entities)
    model = make_model(entities, scale["categories"], scale["values"])
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
    features = torch.from_numpy(x)
    labels = torch.from_numpy(y)
    generator = torch.Generator().manual_seed(seed * 100 + entities + 17)
    model.train()
    for _epoch in range(20):
        order = torch.randperm(len(labels), generator=generator)
        for start in range(0, len(order), 512):
            indices = order[start : start + 512]
            optimizer.zero_grad(set_to_none=True)
            loss = nn.functional.cross_entropy(model(features[indices]), labels[indices])
            loss.backward()
            optimizer.step()
    model.eval()
    return model


def evaluate_world(world: dict, route_heads: dict[int, nn.Sequential]) -> tuple[list[dict], list[dict]]:
    entities = world["scale"]["entities"]
    categories = world["scale"]["categories"]
    values = world["scale"]["values"]
    questions = world["inputs"]["questions"]
    ordered_qids = world["inputs"]["query_order"]
    q_by_id = {row["query_id"]: row for row in questions}
    prediction_rows, timing_rows = [], []
    for route in ("E", "G"):
        for q_count in Q_BY_SCALE[entities]:
            selected = [q_by_id[qid] for qid in ordered_qids[:q_count]]
            wall_parts: dict[str, int] = {}
            cpu_start = time.process_time_ns()
            wall_start = time.perf_counter_ns()
            if route == "E":
                tick = time.perf_counter_ns()
                graph = graph_from_world(world)
                wall_parts["graph_index_ns"] = time.perf_counter_ns() - tick
                tick = time.perf_counter_ns()
                answers = [runtime.marker_answer(graph, runtime.parse_query(q["text"], entities)) for q in selected]
                wall_parts["query_serving_ns"] = time.perf_counter_ns() - tick
            else:
                tick = time.perf_counter_ns()
                graph = graph_from_world(world)
                base = runtime.make_graph_feature_base(graph, entities, categories, values)
                features = np.stack([runtime.make_mlp_feature(base, runtime.parse_query(q["text"], entities), entities) for q in selected])
                feature_tensor = torch.from_numpy(features)
                wall_parts["feature_build_ns"] = time.perf_counter_ns() - tick
                tick = time.perf_counter_ns()
                with torch.inference_mode():
                    logits = route_heads[entities](feature_tensor)
                    labels = logits.argmax(dim=1).tolist()
                wall_parts["mlp_inference_ns"] = time.perf_counter_ns() - tick
                answers = [f"value_{label:02d}" for label in labels]
            tick = time.perf_counter_ns()
            for question, answer in zip(selected, answers, strict=True):
                prediction_rows.append({
                    "world_id": world["world_id"], "query_id": question["query_id"],
                    "route": route, "cell": str(q_count), "answer": answer,
                })
            wall_parts["answer_decode_ns"] = time.perf_counter_ns() - tick
            measured_wall = time.perf_counter_ns() - wall_start
            # Include Python orchestration/record construction in the final named
            # component so component sums are an exact full-path wall measurement.
            component_sum = sum(wall_parts.values())
            wall_parts["answer_decode_ns"] += max(0, measured_wall - component_sum)
            elapsed_wall = sum(wall_parts.values())
            elapsed_cpu = time.process_time_ns() - cpu_start
            timing_rows.append({
                "world_id": world["world_id"], "route": route, "cell": str(q_count),
                "answer_count": q_count, "elapsed_wall_ns": elapsed_wall,
                "elapsed_cpu_ns": max(1, elapsed_cpu), "components_ns": wall_parts,
            })
    return prediction_rows, timing_rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit-worlds", required=True, type=Path)
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("mechanics-only", "registered"), required=True)
    parser.add_argument("--development-manifest", type=Path)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    if args.output_dir.exists() and any(args.output_dir.iterdir()):
        parser.error(f"refusing to overwrite nonempty output directory: {args.output_dir}")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    fit_worlds = read_jsonl(args.fit_worlds)
    eval_worlds = read_jsonl(args.worlds)
    fit_seeds = sorted({row.get("seed") for row in fit_worlds})
    eval_seeds = sorted({row.get("seed") for row in eval_worlds})
    partitions = {row.get("partition") for row in eval_worlds}
    if not fit_worlds or not eval_worlds or fit_seeds != eval_seeds:
        raise ValueError("fit/evaluation seed inventory mismatch")
    if any(row.get("partition") != "train" for row in fit_worlds):
        raise ValueError("fit input must be train partition only")
    if len(partitions) != 1 or next(iter(partitions)) not in {"development", "confirmation"}:
        raise ValueError("evaluation input must contain one registered evaluation partition")
    partition = next(iter(partitions))
    if args.mode == "registered":
        if tuple(fit_seeds) != SEEDS or tuple(eval_seeds) != SEEDS:
            raise ValueError("registered mode requires the five frozen seeds")
        expected_fit = {s: {16: 1000, 64: 1000} for s in SEEDS}
        eval_per_scale = 100 if partition == "development" else 250
        expected_eval = {s: {16: eval_per_scale, 64: eval_per_scale} for s in SEEDS}
        for rows, expected, label in ((fit_worlds, expected_fit, "fit"), (eval_worlds, expected_eval, "evaluation")):
            actual = {seed: {scale: sum(row.get("seed") == seed and row.get("scale", {}).get("entities") == scale for row in rows)
                             for scale in SCALES} for seed in SEEDS}
            if actual != expected:
                raise ValueError(f"registered {label} seed/scale counts mismatch: {actual}")
    else:
        for seed in fit_seeds:
            for rows, label in ((fit_worlds, "fit"), (eval_worlds, "evaluation")):
                if any(not any(row.get("seed") == seed and row.get("scale", {}).get("entities") == n for row in rows) for n in SCALES):
                    raise ValueError(f"{label} input lacks a required scale for seed {seed}")

    dev_manifest = auth = None
    if partition == "confirmation":
        if args.mode != "registered" or args.development_manifest is None or args.authorization is None:
            raise ValueError("confirmation requires registered mode, a development manifest, and authorization")
        dev_manifest_path = args.development_manifest.resolve(strict=True)
        auth_path = args.authorization.resolve(strict=True)
        dev_manifest = load_manifest(dev_manifest_path)
        auth = load_manifest(auth_path)
        if dev_manifest.get("partition") != "development":
            raise ValueError("confirmation parent manifest is not development")
        if auth.get("status") != "PASS" or auth.get("confirmation_dataset_generation_allowed") is not True:
            raise ValueError("confirmation is not authorized by the development gate")
        if auth.get("development_manifest_sha256") != sha256(dev_manifest_path) or auth.get("development_run_id") != dev_manifest.get("run_id"):
            raise ValueError("authorization does not bind the supplied development manifest")
        from scripts.verify_controlled_property_run_manifest import verify_manifest
        dev_verification = verify_manifest(dev_manifest_path, ROOT)
        if dev_verification.get("status") != "PASS":
            raise ValueError(f"development run bundle failed independent verification: {dev_verification.get('errors')}")
        if dev_manifest.get("artifacts", {}).get("fit_worlds", {}).get("sha256") != sha256(args.fit_worlds):
            raise ValueError("confirmation fit worlds differ from development")
        if dev_manifest.get("fit_configuration", {}).get("G") != FIT_CONFIGURATION:
            raise ValueError("development G fit configuration differs from frozen runner")
        if not isinstance(dev_manifest.get("learned_artifacts"), list):
            raise ValueError("development learned artifact inventory is missing")
        if dev_manifest.get("routes", []).count("G") != 1:
            raise ValueError("development run did not fit G")
        if auth.get("lanes", {}).get("H3", {}).get("status") != "ELIGIBLE":
            raise ValueError("development gate did not authorize H3")

    output_dir = args.output_dir.resolve()
    artifact_prefix = Path(output_dir.relative_to(ROOT).as_posix()) if output_dir.is_relative_to(ROOT.resolve()) else None
    if args.mode == "registered" and artifact_prefix is None:
        raise ValueError("registered output directory must be inside the repository")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    prediction_rows, timing_rows, learned = [], [], []
    training_reports = {}
    warmup_reports = {}
    if partition == "confirmation":
        learned = list(dev_manifest["learned_artifacts"])
    fit_configurations = {"G": FIT_CONFIGURATION}
    for seed in fit_seeds:
        seed_fit = [world for world in fit_worlds if world["seed"] == seed]
        heads = {}
        for entities in SCALES:
            scale_fit = next(w["scale"] for w in seed_fit if w["scale"]["entities"] == entities)
            if partition == "confirmation":
                matches = [item for item in dev_manifest["learned_artifacts"] if item.get("route") == "G" and item.get("seed") == seed and item.get("scale_entities") == entities]
                if len(matches) != 1:
                    raise ValueError(f"development G head inventory missing/duplicate for {seed}/{entities}")
                entry = matches[0]
                path = safe_repo_file(entry["path"])
                if path.stat().st_size != entry.get("bytes") or sha256(path) != entry.get("sha256"):
                    raise ValueError("development learned head hash/size mismatch")
                model = make_model(entities, scale_fit["categories"], scale_fit["values"])
                model.load_state_dict(load_file(str(path), device="cpu"), strict=True)
                model.eval()
            else:
                train_wall_start = time.perf_counter_ns()
                train_cpu_start = time.process_time_ns()
                model = fit_head(seed_fit, seed, entities)
                training_reports[f"{seed}:{entities}"] = {
                    "fit_world_count": sum(row.get("scale", {}).get("entities") == entities for row in seed_fit),
                    "wall_ns": time.perf_counter_ns() - train_wall_start,
                    "process_cpu_ns": time.process_time_ns() - train_cpu_start,
                    "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
                }
                rel = Path("models") / "G" / f"seed_{seed}" / f"scale_{entities}" / "head.safetensors"
                path = output_dir / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                save_file({name: tensor.detach().cpu().contiguous() for name, tensor in model.state_dict().items()}, str(path))
                entry = {"route": "G", "seed": seed, "scale_entities": entities,
                         "path": (artifact_prefix / rel).as_posix() if artifact_prefix is not None else rel.as_posix(),
                         "bytes": path.stat().st_size, "sha256": sha256(path), "format": "safetensors"}
                learned.append(entry)
            heads[entities] = model
            if entities not in warmup_reports:
                profile_world = build_world(909091, "train", entities, 0)
                warm_wall_start, warm_cpu_start = time.perf_counter_ns(), time.process_time_ns()
                warm_predictions, warm_timings = evaluate_world(profile_world, {entities: model})
                warmup_reports[entities] = {
                    "profile_seed": 909091, "profile_partition": "train", "routes": ["E", "G"],
                    "wall_ns": time.perf_counter_ns() - warm_wall_start,
                    "process_cpu_ns": time.process_time_ns() - warm_cpu_start,
                    "prediction_rows_discarded": len(warm_predictions),
                    "timing_rows_discarded": len(warm_timings),
                    "timing_groups_discarded": warm_timings,
                }
        seed_eval = [world for world in eval_worlds if world["seed"] == seed]
        for world in seed_eval:
            pred, timing = evaluate_world(world, heads)
            prediction_rows.extend(pred)
            timing_rows.extend(timing)

    write_jsonl(output_dir / "predictions.jsonl", prediction_rows)
    write_jsonl(output_dir / "timing_records.jsonl", timing_rows)
    write_jsonl(output_dir / "extractions.jsonl", [])
    fit_configurations = dev_manifest["fit_configuration"] if partition == "confirmation" else fit_configurations
    report = {
        "status": "PASS_MECHANICS_ONLY" if args.mode == "mechanics-only" else "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "study_id": "controlled_property_inheritance_001", "partition": partition,
        "routes": ["E", "G"], "fit_configuration": fit_configurations,
        "learned_artifacts": learned, "training_reports": training_reports,
        "warmup_profile": {str(key): value for key, value in warmup_reports.items()},
        "input_hashes": {"fit_worlds": sha256(args.fit_worlds), "worlds": sha256(args.worlds)},
        "output_hashes": {name: sha256(output_dir / name) for name in ("predictions.jsonl", "timing_records.jsonl", "extractions.jsonl")},
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
                        "numpy": np.__version__, "threads": torch.get_num_threads(), "device": "cpu"},
        "scope": "H3 structured graph/query lane only; no text extraction, H1, H2, or efficiency adjudication",
    }
    (output_dir / "runner_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "prediction_rows": len(prediction_rows), "timing_rows": len(timing_rows),
                      "learned_heads": len(learned), "partition": partition}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
