#!/usr/bin/env python3
"""Pinned, data-free CPU load and inference resource profile."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META_PATH = ROOT / "results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json"
MODEL_TABLE = {
    "minilm": "sentence-transformers/all-MiniLM-L6-v2",
    "flan_t5_small": "google/flan-t5-small",
}
FILE_ALLOW_PATTERNS = {
    "minilm": [
        "model.safetensors", "config.json", "tokenizer.json", "tokenizer_config.json",
        "special_tokens_map.json", "vocab.txt", "modules.json", "1_Pooling/config.json",
        "sentence_bert_config.json", "config_sentence_transformers.json",
    ],
    "flan_t5_small": [
        "model.safetensors", "config.json", "generation_config.json", "tokenizer.json",
        "tokenizer_config.json", "special_tokens_map.json", "spiece.model",
    ],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_inventory(path: Path) -> list[dict]:
    rows = []
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        rows.append({"path": file.relative_to(path).as_posix(), "bytes": file.stat().st_size, "sha256": sha256_file(file)})
    return rows


def download_models(model_root: Path, manifest: dict) -> tuple[dict, list[str]]:
    from huggingface_hub import snapshot_download

    results = {}
    errors = []
    for key, model_id in MODEL_TABLE.items():
        metadata = manifest["models"][model_id]
        model_dir = model_root / key
        model_dir.mkdir(parents=True)
        started = time.perf_counter()
        try:
            snapshot_download(
                repo_id=model_id,
                revision=metadata["revision"],
                local_dir=str(model_dir),
                cache_dir=str(model_root / "hub-cache"),
                allow_patterns=FILE_ALLOW_PATTERNS[key],
                max_workers=4,
            )
            elapsed = time.perf_counter() - started
            weight_path = model_dir / "model.safetensors"
            if not weight_path.is_file():
                raise FileNotFoundError("model.safetensors was not downloaded")
            local_weight_hash = sha256_file(weight_path)
            expected_weight_hash = metadata["files"]["model.safetensors"]["lfs_sha256"]
            if local_weight_hash != expected_weight_hash:
                raise ValueError("model.safetensors local SHA-256 does not match pinned Hub LFS SHA-256")
            inventory = file_inventory(model_dir)
            results[key] = {
                "status": "PASS_HASH_VERIFIED",
                "model_id": model_id,
                "revision": metadata["revision"],
                "download_wall_seconds": round(elapsed, 6),
                "local_directory_bytes": sum(r["bytes"] for r in inventory),
                "model_safetensors_bytes": weight_path.stat().st_size,
                "model_safetensors_sha256": local_weight_hash,
                "expected_lfs_sha256": expected_weight_hash,
                "files": inventory,
            }
        except Exception as exc:
            msg = f"{type(exc).__name__}: {exc}"
            results[key] = {"status": "FAIL_DOWNLOAD_OR_HASH", "model_id": model_id, "revision": metadata["revision"], "error": msg}
            errors.append(f"{key}: {msg}")
    return results, errors


def run_worker(key: str, model_dir: Path, threads: int) -> dict:
    env = os.environ.copy()
    env["TOKENIZERS_PARALLELISM"] = "false"
    env["OMP_NUM_THREADS"] = str(threads)
    env["MKL_NUM_THREADS"] = str(threads)
    env["TRANSFORMERS_OFFLINE"] = "1"
    command = [sys.executable, str(Path(__file__).resolve()), "--worker", key, "--model-dir", str(model_dir), "--threads", str(threads)]
    started = time.perf_counter()
    child_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        result = subprocess.run(command, capture_output=True, text=True, env=env, timeout=1800, check=False)
    except Exception as exc:
        child_after = resource.getrusage(resource.RUSAGE_CHILDREN)
        return {
            "status": "FAIL_CPU_LOAD_OR_INFERENCE",
            "error": f"{type(exc).__name__}: {exc}",
            "child_user_cpu_seconds": round(child_after.ru_utime - child_before.ru_utime, 6),
            "child_system_cpu_seconds": round(child_after.ru_stime - child_before.ru_stime, 6),
        }
    wall = time.perf_counter() - started
    child_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    if result.returncode != 0:
        return {
            "status": "FAIL_CPU_LOAD_OR_INFERENCE",
            "returncode": result.returncode,
            "wall_seconds": round(wall, 6),
            "child_user_cpu_seconds": round(child_after.ru_utime - child_before.ru_utime, 6),
            "child_system_cpu_seconds": round(child_after.ru_stime - child_before.ru_stime, 6),
            "stderr_tail": result.stderr[-2000:],
        }
    try:
        worker = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return {
            "status": "FAIL_INVALID_WORKER_REPORT",
            "error": str(exc),
            "stdout_tail": result.stdout[-1000:],
            "wall_seconds": round(wall, 6),
            "child_user_cpu_seconds": round(child_after.ru_utime - child_before.ru_utime, 6),
            "child_system_cpu_seconds": round(child_after.ru_stime - child_before.ru_stime, 6),
        }
    worker["worker_wall_seconds"] = round(wall, 6)
    worker["child_user_cpu_seconds"] = round(child_after.ru_utime - child_before.ru_utime, 6)
    worker["child_system_cpu_seconds"] = round(child_after.ru_stime - child_before.ru_stime, 6)
    worker["status"] = "PASS_CPU_PROFILE"
    return worker


def worker_main(key: str, model_dir: Path, threads: int) -> int:
    import numpy as np
    import torch
    from transformers import AutoModel, AutoModelForSeq2SeqLM, AutoTokenizer
    from generate_controlled_property_inheritance import build_world

    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True, warn_only=True)
    model_id = MODEL_TABLE[key]
    metadata = json.loads(META_PATH.read_text())["models"][model_id]
    weight_hash = sha256_file(model_dir / "model.safetensors")
    if weight_hash != metadata["files"]["model.safetensors"]["lfs_sha256"]:
        raise RuntimeError("worker received a model file with the wrong SHA-256")

    load_start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    if key == "minilm":
        model = AutoModel.from_pretrained(model_dir, local_files_only=True, use_safetensors=True, trust_remote_code=False)
    else:
        model = AutoModelForSeq2SeqLM.from_pretrained(model_dir, local_files_only=True, use_safetensors=True, trust_remote_code=False)
    model.to("cpu")
    model.eval()
    load_seconds = time.perf_counter() - load_start

    if key == "minilm":
        scale_reports = {}
        for entity_count in (16, 64):
            world = build_world(seed=11, partition="train", entity_count=entity_count, world_index=0)
            story = world["inputs"]["story"]
            batch = tokenizer(story, padding=True, truncation=True, max_length=64, return_tensors="pt")

            def infer_batch() -> tuple[int, str]:
                with torch.inference_mode():
                    outputs = model(**batch)
                    mask = batch["attention_mask"].unsqueeze(-1).to(outputs.last_hidden_state.dtype)
                    pooled = (outputs.last_hidden_state * mask).sum(1) / mask.sum(1).clamp_min(1)
                return int(pooled.numel()), hashlib.sha256(pooled.contiguous().numpy().tobytes()).hexdigest()

            warmup_tokens, warmup_hash = infer_batch()
            timings, output_records = [], []
            for _ in range(5):
                start = time.perf_counter()
                output_tokens, output_hash = infer_batch()
                timings.append(time.perf_counter() - start)
                output_records.append({"pooled_value_count": output_tokens, "pooled_sha256": output_hash})
            scale_reports[str(entity_count)] = {
                "input": {"fact_sentences": len(story), "max_length": 64, "batch_size": len(story), "pooling": "attention-mask mean"},
                "input_token_count": int(batch["input_ids"].numel()),
                "input_token_ids_sha256": hashlib.sha256(batch["input_ids"].contiguous().numpy().tobytes()).hexdigest(),
                "warmup_pooled_value_count": warmup_tokens,
                "warmup_pooled_sha256": warmup_hash,
                "timed_repetitions": len(timings),
                "forward_seconds": [round(x, 6) for x in timings],
                "forward_median_seconds": round(statistics.median(timings), 6),
                "forward_p95_seconds_empirical": round(float(np.percentile(timings, 95)), 6),
                "outputs_token_counts_and_hashes_only": output_records,
            }
        input_description = "two temporary fact batches at 16 and 64 entities; labels not accessed"
    else:
        world = build_world(seed=11, partition="train", entity_count=16, world_index=0)
        story = world["inputs"]["story"]
        question = world["inputs"]["questions"][0]["text"]
        prompt = "Facts:\n" + "\n".join(story) + "\nQuestion: " + question + "\nAnswer with the exact value token only:"
        batch = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        input_tokens = int(batch["input_ids"].numel())
        tokenized = hashlib.sha256(batch["input_ids"].contiguous().numpy().tobytes()).hexdigest()

        def infer() -> tuple[int, str]:
            with torch.inference_mode():
                output_ids = model.generate(
                    **batch,
                    max_new_tokens=8,
                    do_sample=False,
                    num_beams=1,
                    use_cache=True,
                )
            return int(output_ids.shape[-1]), hashlib.sha256(output_ids.contiguous().numpy().tobytes()).hexdigest()

        input_description = {"fact_sentences": len(story), "question_count": 1, "max_input_tokens": 512, "max_new_tokens": 8, "decoding": "greedy deterministic"}
        repeats = 5
        warmup_tokens, warmup_hash = infer()
        timings = []
        output_records = []
        for _ in range(repeats):
            start = time.perf_counter()
            output_tokens, output_hash = infer()
            timings.append(time.perf_counter() - start)
            output_records.append({"token_count": output_tokens, "token_ids_sha256": output_hash})

    report = {
        "status": "PASS_CPU_PROFILE",
        "model_key": key,
        "model_id": model_id,
        "revision": metadata["revision"],
        "weight_file_bytes": (model_dir / "model.safetensors").stat().st_size,
        "weight_file_sha256": weight_hash,
        "model_class": type(model).__name__,
        "tokenizer_class": type(tokenizer).__name__,
        "torch_version": torch.__version__,
        "transformers_version": __import__("transformers").__version__,
        "numpy_version": np.__version__,
        "cuda_available": torch.cuda.is_available(),
        "torch_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
        "device": "cpu",
        "model_load_seconds": round(load_seconds, 6),
        "input": input_description,
        "scale_profiles": scale_reports if key == "minilm" else None,
        "input_token_count": input_tokens if key == "flan_t5_small" else None,
        "input_token_ids_sha256": tokenized if key == "flan_t5_small" else None,
        "warmup_output_token_count": warmup_tokens if key == "flan_t5_small" else None,
        "warmup_output_token_ids_sha256": warmup_hash if key == "flan_t5_small" else None,
        "timed_repetitions": repeats if key == "flan_t5_small" else None,
        "forward_seconds": [round(x, 6) for x in timings] if key == "flan_t5_small" else None,
        "forward_median_seconds": round(statistics.median(timings), 6) if key == "flan_t5_small" else None,
        "forward_p95_seconds_empirical": round(float(np.percentile(timings, 95)), 6) if key == "flan_t5_small" else None,
        "outputs_token_counts_and_hashes_only": output_records if key == "flan_t5_small" else None,
        "peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "fixture_scope": "one in-memory synthetic train-world input; annotations were not accessed; no correctness or answer metric",
    }
    print(json.dumps(report, sort_keys=True))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path)
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--worker", choices=list(MODEL_TABLE))
    parser.add_argument("--model-dir", type=Path)
    args = parser.parse_args()
    if args.worker:
        if args.model_dir is None:
            parser.error("--model-dir required with --worker")
        return worker_main(args.worker, args.model_dir, args.threads)
    if args.report is None:
        parser.error("--report is required")
    if args.report.exists():
        parser.error(f"refusing to overwrite {args.report}")

    manifest = json.loads(META_PATH.read_text())
    start_wall = time.perf_counter()
    start_cpu = time.process_time()
    report = {
        "study_id": "controlled_property_inheritance_001",
        "preflight_plan": "research/CONTROLLED_PROPERTY_INHERITANCE_MODEL_PREFLIGHT_PLAN_001.md",
        "scope": "data-free CPU model load and synthetic-input resource profile; no task accuracy",
        "host": {"python": platform.python_version(), "platform": platform.platform(), "cpu_threads": args.threads},
        "model_artifacts": {},
        "model_profiles": {},
        "data_boundary": {"registered_dataset_generated": False, "confirmation_generated": False, "babi_data_accessed": False, "training_run": False, "task_accuracy_scored": False, "H1": "NOT_RUN", "H2": "NOT_RUN", "H3": "NOT_RUN"},
    }
    errors = []
    with tempfile.TemporaryDirectory(prefix="legacy-ar-pinned-models-") as tmp:
        root = Path(tmp)
        artifact_start_cpu = time.process_time()
        artifacts, download_errors = download_models(root / "models", manifest)
        report["model_artifacts"] = artifacts
        errors.extend(download_errors)
        for key in MODEL_TABLE:
            artifact = artifacts.get(key, {})
            if artifact.get("status") != "PASS_HASH_VERIFIED":
                continue
            profile = run_worker(key, root / "models" / key, args.threads)
            report["model_profiles"][key] = profile
            if profile.get("status") != "PASS_CPU_PROFILE":
                errors.append(f"{key} CPU profile: {profile.get('error', profile.get('status'))}")
        report["download_and_hash_parent_cpu_seconds"] = round(time.process_time() - artifact_start_cpu, 6)

    child_cpu_seconds = sum(
        p.get("child_user_cpu_seconds", 0) + p.get("child_system_cpu_seconds", 0)
        for p in report["model_profiles"].values()
    )
    parent_process_cpu_seconds = time.process_time() - start_cpu
    total_process_cpu_seconds = parent_process_cpu_seconds + child_cpu_seconds
    max_worker_rss = max((p.get("peak_rss_kib", 0) for p in report["model_profiles"].values()), default=0)
    parent_peak_rss = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    report["resources"] = {
        "total_wall_seconds": round(time.perf_counter() - start_wall, 6),
        "parent_process_cpu_seconds": round(parent_process_cpu_seconds, 6),
        "child_process_cpu_seconds": round(child_cpu_seconds, 6),
        "total_process_cpu_seconds": round(total_process_cpu_seconds, 6),
        "parent_peak_rss_kib": parent_peak_rss,
        "max_isolated_worker_peak_rss_kib": max_worker_rss,
        "errors": errors,
    }
    both_pass = (
        len(report["model_artifacts"]) == 2
        and len(report["model_profiles"]) == 2
        and not errors
        and total_process_cpu_seconds < 21600
        and max_worker_rss < 12 * 1024 * 1024
        and parent_peak_rss < 12 * 1024 * 1024
    )
    report["status"] = "PASS_DATA_FREE_RESOURCE_PROFILE" if both_pass else "NOT_RUN_SOURCE_OR_RUNTIME_BLOCKED"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "report": str(args.report), "resources": report["resources"]}, sort_keys=True))
    return 0 if both_pass else 2


if __name__ == "__main__":
    raise SystemExit(main())
