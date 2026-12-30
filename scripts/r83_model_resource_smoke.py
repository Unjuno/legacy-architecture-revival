#!/usr/bin/env python3
"""One-shot local BGE load/forward resource smoke; does not score quality."""

import argparse
import hashlib
import json
import platform
import resource
import time
from pathlib import Path

import torch
from transformers import AutoModel, AutoTokenizer


TEXTS = (
    "If alpha holds, then beta follows.",
    "beta results from alpha.",
    "gamma brings about delta.",
    "The record lists theta alongside lambda.",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()

    model_path = args.model_dir / "model.safetensors"
    torch.set_num_threads(args.threads)
    start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True)
    model = AutoModel.from_pretrained(args.model_dir, local_files_only=True).eval()
    load_seconds = time.perf_counter() - start

    start = time.perf_counter()
    with torch.inference_mode():
        tokens = tokenizer(list(TEXTS), padding=True, truncation=True, return_tensors="pt")
        outputs = model(**tokens)
    forward_seconds = time.perf_counter() - start

    print(json.dumps({
        "status": "SMOKE_PASS",
        "model_id": "BAAI/bge-small-en-v1.5",
        "revision": "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a",
        "model_sha256": sha256(model_path),
        "texts": list(TEXTS),
        "quality_scored": False,
        "output_shape": list(outputs.last_hidden_state.shape),
        "load_seconds": load_seconds,
        "first_forward_seconds": forward_seconds,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "torch_threads": torch.get_num_threads(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": __import__("transformers").__version__,
        "platform": platform.platform(),
    }, indent=2))


if __name__ == "__main__":
    main()
