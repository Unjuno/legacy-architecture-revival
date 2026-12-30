#!/usr/bin/env python3
"""Data-free conservative resource projection for the registered R82 follow-up."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import resource
import subprocess
import time
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

WEIGHT_SHA256 = "495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749"
BATCH_SIZE = 4
METHOD_SEEDS = 6
DEV_QE = 1024
CPU_CAP_SECONDS = 32000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--epochs", type=int, choices=(2, 5), default=5)
    ap.add_argument("--fit-rows", type=int, choices=(1899, 2481), default=2481)
    args = ap.parse_args()
    weights = args.model_dir / "model.safetensors"
    if sha(weights) != WEIGHT_SHA256:
        raise SystemExit("PINNED_MODEL_WEIGHT_HASH_MISMATCH")
    torch.set_num_threads(2)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model_dir, local_files_only=True).cpu()
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True)

    source = ("A neutral synthetic network description contains a schema, a conditional probability statement, "
              "and a request for a posterior probability. " * 8)
    target = "type:cpt; child:goblet; parents:plover=true,ballast=false; p:true=0.70"
    encoded = tokenizer([source] * BATCH_SIZE, padding=True, truncation=True,
                        max_length=192, return_tensors="pt")
    labels = tokenizer(text_target=[target] * BATCH_SIZE, padding=True,
                       truncation=True, max_length=128, return_tensors="pt")["input_ids"]
    labels[labels == tokenizer.pad_token_id] = -100
    optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5, weight_decay=0.01)
    model.train()
    for _ in range(2):
        loss = model(**encoded, labels=labels).loss
        loss.backward(); optimizer.step(); optimizer.zero_grad(set_to_none=True)
    train_start = time.process_time()
    train_wall_start = time.perf_counter()
    train_steps = 8
    for _ in range(train_steps):
        loss = model(**encoded, labels=labels).loss
        loss.backward(); optimizer.step(); optimizer.zero_grad(set_to_none=True)
    train_cpu = time.process_time() - train_start
    train_wall = time.perf_counter() - train_wall_start

    torch.set_num_threads(1)
    model.eval()
    prompts = [source.replace("posterior probability", f"posterior probability case {i}") for i in range(8)]
    inference_cpu = []
    inference_wall = []
    with torch.inference_mode():
        for prompt in prompts:
            start_cpu, start_wall = time.process_time(), time.perf_counter()
            batch = tokenizer(prompt, truncation=True, max_length=384, return_tensors="pt")
            model.generate(**batch, do_sample=False, num_beams=1, max_new_tokens=256)
            inference_cpu.append(time.process_time() - start_cpu)
            inference_wall.append(time.perf_counter() - start_wall)

    fit_steps = (args.fit_rows + BATCH_SIZE - 1) // BATCH_SIZE * args.epochs
    step_cpu = train_cpu / train_steps
    query_cpu = sum(inference_cpu) / len(inference_cpu)
    model_bytes = sum(p.numel() * p.element_size() for p in model.parameters())
    load_cpu_rss_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    raw_projection = (step_cpu * fit_steps * METHOD_SEEDS
                      + query_cpu * DEV_QE * METHOD_SEEDS
                      + 2 * 60 * METHOD_SEEDS)
    projected_with_margin = raw_projection * 1.15
    cpu_model = next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                      if line.lower().startswith("model name")), "unknown")
    out = {
        "status": "PASS_RESOURCE_PREFLIGHT" if projected_with_margin <= CPU_CAP_SECONDS else "NOT_RUN_RESOURCE_LIMIT",
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "worktree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()),
        "pinned_weights_sha256": sha(weights),
        "package_versions": {n: importlib.metadata.version(n) for n in ("torch", "transformers", "tokenizers", "sentencepiece", "problog", "safetensors", "numpy")},
        "hardware": {"cpu_model": cpu_model, "logical_cpus": os.cpu_count(), "training_threads": 2, "serving_threads": 1},
        "profile": {"training_steps": train_steps, "train_cpu_seconds": train_cpu, "train_wall_seconds": train_wall,
                    "mean_greedy_full_path_query_cpu_seconds": query_cpu,
                    "mean_greedy_full_path_query_wall_seconds": sum(inference_wall) / len(inference_wall),
                    "profile_source_tokens": int(encoded["input_ids"].shape[1]),
                    "profile_target_tokens": int(labels.shape[1]),
                    "profile_query_count": len(prompts), "model_parameter_bytes": model_bytes,
                    "process_peak_rss_kib": load_cpu_rss_kib, "fit_steps_per_route": fit_steps,
                    "epochs": args.epochs},
        "projection": {"paired_route_seed_runs": METHOD_SEEDS, "development_qes_per_route": DEV_QE,
                       "fit_row_upper_bound": args.fit_rows,
                       "unmargined_process_cpu_seconds": raw_projection,
                       "predeclared_margin_multiplier": 1.15,
                       "margined_process_cpu_seconds": projected_with_margin,
                       "registered_cap_seconds": CPU_CAP_SECONDS},
        "task_data_created_or_accessed": False,
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    if projected_with_margin > CPU_CAP_SECONDS:
        raise SystemExit("REGISTERED_RESOURCE_CAP_EXCEEDED")


if __name__ == "__main__":
    main()
