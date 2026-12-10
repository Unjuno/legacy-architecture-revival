#!/usr/bin/env python3
"""Run frozen H2 FLAN-T5 extraction C and direct-answer D routes."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.controlled_property_inheritance import runtime
from scripts.generate_controlled_property_inheritance import build_world
from scripts.verify_controlled_property_extractions import h2_sample

MODEL_ID = "google/flan-t5-small"
REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
PREFLIGHT = ROOT / "results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json"
DIRECT_PROMPT = (
    "Facts:\n{facts}\nQuestions:\n{questions}\n"
    "Return exactly {q} exact value tokens, one per line, in question order. Return no other text."
)
EXTRACT_PROMPT = (
    "Extract every fact as exactly one line: relation|subject|object. Allowed relations are instance_of and has_property. "
    "Preserve every entity/category/value token exactly and output no other text.\nFacts:\n{facts}\nTriples:\n"
)
SEEDS = (11, 22, 33, 44, 55)
Q_CELLS = (1, 4, 16)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def h2_groups(worlds: list[dict]) -> list[str]:
    return sorted({f"{row['seed']}:{row['partition']}" for row in worlds})


def load_model(model_dir: Path):
    meta = json.loads(PREFLIGHT.read_text())["models"][MODEL_ID]
    expected = meta["files"]
    weight = model_dir / "model.safetensors"
    tokenizer_json, config_json = model_dir / "tokenizer.json", model_dir / "config.json"
    if not weight.is_file() or sha256(weight) != expected["model.safetensors"]["lfs_sha256"]:
        raise ValueError("pinned FLAN model.safetensors hash mismatch")
    if not tokenizer_json.is_file() or git_blob_sha1(tokenizer_json) != expected["tokenizer.json"]["git_blob"]:
        raise ValueError("pinned FLAN tokenizer.json hash mismatch")
    if not config_json.is_file() or git_blob_sha1(config_json) != expected["config.json"]["git_blob"]:
        raise ValueError("pinned FLAN config.json hash mismatch")
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_dir, local_files_only=True, use_safetensors=True,
                                                   trust_remote_code=False).to("cpu").eval()
    return tokenizer, model, sha256(weight)


def model_dir_from_args(path: Path | None) -> Path:
    if path is not None:
        return path.resolve(strict=True)
    from huggingface_hub import snapshot_download
    return Path(snapshot_download(repo_id=MODEL_ID, revision=REVISION,
                                  allow_patterns=["model.safetensors", "config.json", "generation_config.json",
                                                  "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json",
                                                  "spiece.model"], max_workers=4))


def generate(model, tokenizer, prompt: str, max_new_tokens: int) -> tuple[str, int, int, int, int, int]:
    token_start = time.perf_counter_ns()
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
    token_ns = time.perf_counter_ns() - token_start
    if int(inputs["input_ids"].shape[-1]) > 2048:
        raise AssertionError("tokenizer exceeded the frozen input limit")
    inference_start = time.perf_counter_ns()
    with torch.inference_mode():
        generated = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False, num_beams=1, use_cache=True)
    inference_ns = time.perf_counter_ns() - inference_start
    decode_start = time.perf_counter_ns()
    text = tokenizer.decode(generated[0], skip_special_tokens=True, clean_up_tokenization_spaces=False)
    decode_ns = time.perf_counter_ns() - decode_start
    output_tokens = max(0, int(generated.shape[-1]) - 1)
    return text, token_ns, inference_ns, decode_ns, int(inputs["input_ids"].shape[-1]), output_tokens


def process_world(world: dict, tokenizer, model) -> tuple[list[dict], list[dict], list[dict]]:
    wid, seed = world["world_id"], world["seed"]
    entities, categories, values = (world["scale"][key] for key in ("entities", "categories", "values"))
    questions = world["inputs"]["questions"]
    q_by_id = {row["query_id"]: row for row in questions}
    ordered = [q_by_id[qid] for qid in world["inputs"]["query_order"]]
    predictions, extractions, timings = [], [], []

    # C consumes one full story and reuses the resulting graph for the fixed Q cells.
    c_wall0, c_cpu0 = time.perf_counter_ns(), time.process_time_ns()
    facts_text = "\n".join(world["inputs"]["story"])
    c_prompt = EXTRACT_PROMPT.format(facts=facts_text)
    try:
        raw_graph, c_token, c_infer, c_decode, c_input_count, c_output_count = generate(model, tokenizer, c_prompt, 1024)
    except Exception as exc:
        raw_graph = ""
        c_token = c_infer = c_decode = c_input_count = c_output_count = 1
        c_generation_error = f"{type(exc).__name__}:{exc}"
    else:
        c_generation_error = None
    c_ingestion_wall = time.perf_counter_ns() - c_wall0
    c_ingestion_cpu = time.process_time_ns() - c_cpu0
    ext = {"world_id": wid, "item_index": 0, "route": "C", "mode": "graph", "raw_output": raw_graph}
    if c_generation_error is not None:
        ext["generation_error"] = c_generation_error
    extractions.append(ext)
    compile_wall0, compile_cpu0 = time.perf_counter_ns(), time.process_time_ns()
    try:
        triples = runtime.parse_triples(raw_graph, entities, categories, values)
        graph = runtime.build_graph(triples)
    except (TypeError, ValueError):
        graph = None
    c_compile_wall = time.perf_counter_ns() - compile_wall0
    c_compile_cpu = time.process_time_ns() - compile_cpu0
    for q_count in Q_CELLS:
        start_wall, start_cpu = time.perf_counter_ns(), time.process_time_ns()
        selected = ordered[:q_count]
        answers = []
        query_wall0, query_cpu0 = time.perf_counter_ns(), time.process_time_ns()
        for question in selected:
            if graph is None:
                answers.append("")
            else:
                try:
                    entity = runtime.parse_query(question["text"], entities)
                    answers.append(runtime.marker_answer(graph, entity))
                except (KeyError, ValueError):
                    answers.append("")
        query_wall = time.perf_counter_ns() - query_wall0
        query_cpu = time.process_time_ns() - query_cpu0
        decode_wall0, decode_cpu0 = time.perf_counter_ns(), time.process_time_ns()
        for question, answer in zip(selected, answers, strict=True):
            predictions.append({"world_id": wid, "query_id": question["query_id"], "route": "C",
                                "cell": str(q_count), "answer": answer})
        decode_wall = time.perf_counter_ns() - decode_wall0
        measured = time.perf_counter_ns() - start_wall
        c_components = {"ingestion_ns": max(1, c_ingestion_wall), "validation_compile_ns": max(1, c_compile_wall),
                        "query_serving_ns": max(1, query_wall), "answer_decode_ns": max(1, decode_wall)}
        c_components["answer_decode_ns"] += max(0, measured - sum(c_components.values()))
        c_elapsed_cpu = max(1, c_ingestion_cpu + c_compile_cpu + query_cpu + (time.process_time_ns() - decode_cpu0))
        timings.append({"world_id": wid, "route": "C", "cell": str(q_count), "answer_count": q_count,
                        "elapsed_wall_ns": sum(c_components.values()), "elapsed_cpu_ns": c_elapsed_cpu,
                        "components_ns": c_components, "input_tokens": c_input_count,
                        "generated_tokens": c_output_count, "generation_calls": 1,
                        "extraction_reused_across_q_cells": True})

    for q_count in Q_CELLS:
        selected = ordered[:q_count]
        question_block = "\n".join(f"{i + 1}. {question['text']}" for i, question in enumerate(selected))
        prompt = DIRECT_PROMPT.format(facts=facts_text, questions=question_block, q=q_count)
        wall0, cpu0 = time.perf_counter_ns(), time.process_time_ns()
        raw_answer, token_ns, infer_ns, decode_ns, input_count, output_count = generate(model, tokenizer, prompt, 8 * q_count)
        try:
            answers = runtime.parse_direct_answers(raw_answer, q_count, values)
        except ValueError:
            answers = [""] * q_count
        answer_decode_ns = max(1, decode_ns)
        for question, answer in zip(selected, answers, strict=True):
            predictions.append({"world_id": wid, "query_id": question["query_id"], "route": "D",
                                "cell": str(q_count), "answer": answer, "raw_teacher_output": raw_answer})
        components = {"tokenization_ns": max(1, token_ns), "teacher_inference_ns": max(1, infer_ns),
                      "answer_decode_ns": answer_decode_ns}
        measured = time.perf_counter_ns() - wall0
        components["answer_decode_ns"] += max(0, measured - sum(components.values()))
        timings.append({"world_id": wid, "route": "D", "cell": str(q_count), "answer_count": q_count,
                        "elapsed_wall_ns": sum(components.values()), "elapsed_cpu_ns": max(1, time.process_time_ns() - cpu0),
                        "components_ns": components, "input_tokens": input_count, "generated_tokens": output_count,
                        "generation_calls": 1, "extraction_reused_across_q_cells": False})
    return predictions, extractions, timings


def authorize_confirmation(args: argparse.Namespace) -> tuple[dict | None, dict | None]:
    if args.partition != "confirmation":
        return None, None
    if args.mode != "registered" or args.development_manifest is None or args.authorization is None:
        raise ValueError("confirmation requires registered mode, development manifest, and authorization")
    from scripts.verify_controlled_property_run_manifest import sha256_file, verify_manifest
    dev_path = args.development_manifest.resolve(strict=True)
    auth_path = args.authorization.resolve(strict=True)
    manifest = json.loads(dev_path.read_text())
    auth = json.loads(auth_path.read_text())
    if manifest.get("partition") != "development" or verify_manifest(dev_path, ROOT).get("status") != "PASS":
        raise ValueError("development manifest failed independent verification")
    if auth.get("status") != "PASS" or auth.get("confirmation_dataset_generation_allowed") is not True or auth.get("development_manifest_sha256") != sha256_file(dev_path) or auth.get("development_run_id") != manifest.get("run_id"):
        raise ValueError("development authorization failed")
    if auth.get("lanes", {}).get("H2", {}).get("status") != "ELIGIBLE":
        raise ValueError("H2 is not eligible for confirmation")
    if not {"C", "D"} <= set(manifest.get("routes", [])):
        raise ValueError("development manifest did not run both H2 routes")
    return manifest, auth


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("mechanics-only", "registered"), required=True)
    parser.add_argument("--partition", choices=("development", "confirmation"))
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--development-manifest", type=Path)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        parser.error(f"refusing to overwrite nonempty output directory: {output_dir}")
    if args.mode == "registered" and (args.partition is None or not output_dir.is_relative_to(ROOT.resolve())):
        raise ValueError("registered mode requires explicit partition and repository output path")
    if args.mode == "mechanics-only" and args.partition == "confirmation":
        raise ValueError("mechanics-only mode cannot execute confirmation")

    dev_manifest, authorization = authorize_confirmation(args)
    worlds = read_jsonl(args.worlds)
    partitions = {row.get("partition") for row in worlds}
    if not worlds or len(partitions) != 1:
        raise ValueError("world input must contain one nonempty partition")
    partition = next(iter(partitions))
    if partition not in {"development", "confirmation"} or (args.partition and args.partition != partition):
        raise ValueError("evaluation worlds do not match the requested partition")
    groups = h2_groups(worlds)
    if not groups or any(group.split(":")[1] != partition for group in groups):
        raise ValueError("H2 world input mixes partitions or has no seed groups")
    for group in groups:
        seed_s, part = group.split(":")
        seed = int(seed_s)
        rows = [row for row in worlds if row.get("seed") == seed and row.get("partition") == part and row.get("scale", {}).get("entities") == 16]
        expected_count = 100 if part == "development" else 250
        if len(rows) != expected_count or sorted(row.get("world_index") for row in rows) != list(range(expected_count)):
            raise ValueError(f"H2 full small-world inventory invalid for {group}")
    if args.mode == "registered":
        if tuple(sorted(int(group.split(":")[0]) for group in groups)) != SEEDS or len(groups) != len(SEEDS):
            raise ValueError("registered H2 requires all five seeds")
        expected_per_scale = 100 if partition == "development" else 250
        actual = {(seed, scale): sum(row.get("seed") == seed and row.get("scale", {}).get("entities") == scale for row in worlds)
                  for seed in SEEDS for scale in (16, 64)}
        if any(count != expected_per_scale for count in actual.values()):
            raise ValueError("registered H2 full evaluation inventory mismatch")
        if partition == "confirmation":
            dev_groups = set((dev_manifest or {}).get("expected_h2_groups", []))
            if not set(f"{seed}:development" for seed in SEEDS) <= {f"{g['seed']}:{g['partition']}" for g in dev_groups if isinstance(g, dict)}:
                raise ValueError("development bundle did not include all H2 groups")

    from huggingface_hub import snapshot_download
    if args.model_dir is None:
        model_dir = Path(snapshot_download(repo_id=MODEL_ID, revision=REVISION,
                                           allow_patterns=["model.safetensors", "config.json", "generation_config.json",
                                                           "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "spiece.model"],
                                           max_workers=4))
    else:
        model_dir = args.model_dir.resolve(strict=True)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True, warn_only=True)
    tokenizer, model, model_hash = load_model(model_dir)
    profile_world = build_world(909091, "train", 16, 0)
    warm_wall_start, warm_cpu_start = time.perf_counter_ns(), time.process_time_ns()
    warm_predictions, warm_extractions, warm_timings = process_world(profile_world, tokenizer, model)
    warmup_report = {"profile_seed": 909091, "profile_partition": "train", "entities": 16,
                     "routes": ["C", "D"], "wall_ns": time.perf_counter_ns() - warm_wall_start,
                     "process_cpu_ns": time.process_time_ns() - warm_cpu_start,
                     "prediction_rows_discarded": len(warm_predictions),
                     "extraction_rows_discarded": len(warm_extractions),
                     "timing_rows_discarded": len(warm_timings),
                     "timing_group_count_discarded": len(warm_timings)}
    output_dir.mkdir(parents=True, exist_ok=True)
    predictions, extractions, timings = [], [], []
    selected_worlds = []
    processing_errors = []
    for group in groups:
        seed_s, part = group.split(":")
        seed = int(seed_s)
        group_rows = [row for row in worlds if row.get("seed") == seed and row.get("partition") == part and row.get("scale", {}).get("entities") == 16]
        expected_count = 100 if part == "development" else 250
        selected_indices = h2_sample(seed, part, expected_count)
        for world in sorted(group_rows, key=lambda row: row["world_index"]):
            if world["world_index"] not in selected_indices:
                continue
            try:
                pred, ext, timing = process_world(world, tokenizer, model)
            except Exception as exc:
                processing_errors.append({"world_id": world["world_id"], "error": f"{type(exc).__name__}:{exc}"})
                continue
            predictions.extend(pred); extractions.extend(ext); timings.extend(timing)
            selected_worlds.append(world["world_id"])
    write_jsonl(output_dir / "predictions.jsonl", predictions)
    write_jsonl(output_dir / "extractions.jsonl", extractions)
    write_jsonl(output_dir / "timing_records.jsonl", timings)
    generation_error_count = sum("generation_error" in row for row in extractions)
    failed = bool(processing_errors) or generation_error_count > 0
    status = "RUN_FAILED_PRESERVED_PARTIAL" if failed else ("PASS_MECHANICS_ONLY" if args.mode == "mechanics-only" else "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY")
    model_files = []
    for filename in ("model.safetensors", "tokenizer.json", "config.json"):
        model_file = model_dir / filename
        item = {"filename": filename, "bytes": model_file.stat().st_size, "sha256": sha256(model_file)}
        if filename != "model.safetensors":
            item["git_blob_sha1"] = git_blob_sha1(model_file)
        model_files.append(item)
    report = {"status": status,
              "study_id": "controlled_property_inheritance_001", "partition": partition,
              "routes": ["C", "D"], "expected_h2_groups": groups, "selected_world_ids": selected_worlds,
              "processing_errors": processing_errors, "generation_error_count": generation_error_count,
              "warmup_profile": warmup_report,
              "selection_count_per_group": 5, "model": {"model_id": MODEL_ID, "revision": REVISION, "weight_sha256": model_hash,
                                                               "files": model_files},
              "prompt_sha256": {"C": hashlib.sha256(EXTRACT_PROMPT.encode()).hexdigest(), "D": hashlib.sha256(DIRECT_PROMPT.encode()).hexdigest()},
              "input_hashes": {"worlds": sha256(args.worlds)},
              "output_hashes": {name: sha256(output_dir / name) for name in ("predictions.jsonl", "extractions.jsonl", "timing_records.jsonl")},
              "environment": {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
                              "threads": torch.get_num_threads(), "device": "cpu", "precision": "float32",
                              "peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)},
              "scope": "H2 C/D only on the preregistered five-world 16-entity sample; no quality, speed, or H2 adjudication"}
    (output_dir / "runner_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "selected_worlds": len(selected_worlds), "prediction_rows": len(predictions),
                      "extraction_rows": len(extractions), "timing_rows": len(timings)}, sort_keys=True))
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
