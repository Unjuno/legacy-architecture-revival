#!/usr/bin/env python3
"""Data-free BGE candidate-span pooling smoke; no labels or quality scores."""

import argparse
import json
import platform
import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.r83_logic_inference.feature_extractor import BGEOrderedSpanEncoder


TEXTS = [
    "If pabcdefgh holds, then pijklmnop follows.",
    "There is no case in which pqrstuvwx holds but pyzabcdef does not.",
    "All interpretations satisfying plmnopqrs also satisfy ptuvwxyz.",
    "The record lists paaaaaaaa alongside pbbbbbbbb.",
]
PAIRS = [
    ("pabcdefgh", "pijklmnop"),
    ("pqrstuvwx", "pyzabcdef"),
    ("plmnopqrs", "ptuvwxyz"),
    ("paaaaaaaa", "pbbbbbbbb"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    start = time.perf_counter()
    encoder = BGEOrderedSpanEncoder(args.model_dir, threads=args.threads)
    load_seconds = time.perf_counter() - start
    start = time.perf_counter()
    matrix = encoder.encode(TEXTS, PAIRS, batch_size=4)
    encode_seconds = time.perf_counter() - start
    print(json.dumps({
        "status": "PASS_FEATURE_SHAPE_ONLY",
        "model_id": "BAAI/bge-small-en-v1.5",
        "revision": "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a",
        "hand_authored_text_count": len(TEXTS),
        "feature_shape": list(matrix.shape),
        "finite": bool(__import__("numpy").isfinite(matrix).all()),
        "quality_scored": False,
        "load_seconds": load_seconds,
        "first_batch_seconds": encode_seconds,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "threads": args.threads,
        "python": platform.python_version(),
    }, indent=2))


if __name__ == "__main__":
    main()
