"""CPU-only synthetic feature profile for the pinned MiniLM snapshot."""
from __future__ import annotations

import hashlib
import json
import random
import resource
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from transformers import AutoModel, AutoTokenizer

REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_DIR = Path("/tmp/legacy-minilm-1110a243")
WEIGHT_SHA256 = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"
SEEDS = (7301, 7302, 7303, 7304, 7305)
PAIRS = 12_000
BATCH_SIZES = (1, 8, 32)
SAMPLE_CONTEXTS = 192
MAX_LENGTH = 128

NOUNS = "acorn artist basket captain desert engine farmer garden harbor island jacket kitten lantern market needle orchard planet quartz river saddle temple umbrella valley window xylophone yogurt zephyr".split()
VERBS = "visited measured collected described repaired observed carried designed explored followed compared noticed recorded".split()


def verify_weights():
    p = MODEL_DIR / "model.safetensors"
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if p.stat().st_size != 90_868_376 or h != WEIGHT_SHA256:
        raise RuntimeError(f"pinned weight mismatch: bytes={p.stat().st_size} sha256={h}")
    return {"path": str(p), "bytes": p.stat().st_size, "sha256": h, "revision": REVISION}


def make_examples(count, seed, prefix):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        left, right = rng.choice(NOUNS), rng.choice(NOUNS)
        verb = rng.choice(VERBS)
        left_context = f"Yesterday the {left} group {verb} several old objects near the northern location during the annual science meeting number {i}."
        right_context = f"This morning the {right} team {verb} many unusual items beside the quiet space before the public history lecture number {i}."
        rows.append({"pair_id": f"{prefix}{i:05d}",
                     "left": {"target": left, "context": left_context},
                     "right": {"target": right, "context": right_context}})
    return rows


def target_span(text, target):
    haystack, needle = text.casefold(), target.casefold()
    starts, pos = [], 0
    while True:
        found = haystack.find(needle, pos)
        if found < 0:
            break
        starts.append(found)
        pos = found + max(1, len(needle))
    if len(starts) != 1:
        raise ValueError(f"target must occur exactly once: {target!r} in {text!r}")
    return starts[0], starts[0] + len(target)


def encode_targets(tokenizer, model, rows, batch_size):
    texts = [r[side]["context"] for r in rows for side in ("left", "right")]
    targets = [r[side]["target"] for r in rows for side in ("left", "right")]
    vectors = np.empty((len(texts), 384), dtype=np.float32)
    start = time.perf_counter()
    with torch.inference_mode():
        for lo in range(0, len(texts), batch_size):
            hi = min(lo + batch_size, len(texts))
            batch_texts = texts[lo:hi]
            batch_targets = targets[lo:hi]
            encoded = tokenizer(batch_texts, return_tensors="pt", padding=True,
                                truncation=True, max_length=MAX_LENGTH,
                                return_offsets_mapping=True)
            offsets = encoded.pop("offset_mapping").numpy()
            out = model(**encoded).last_hidden_state
            for j, (txt, target) in enumerate(zip(batch_texts, batch_targets)):
                a, b = target_span(txt, target)
                token_mask = np.array([(int(x) < b and int(y) > a) for x, y in offsets[j]], dtype=bool)
                if not token_mask.any():
                    raise RuntimeError(f"tokenizer did not align target {target!r}")
                vectors[lo + j] = out[j, torch.from_numpy(token_mask)].mean(dim=0).cpu().numpy()
    return vectors, time.perf_counter() - start


def main():
    torch.set_num_threads(5)
    torch.set_num_interop_threads(1)
    weight_record = verify_weights()
    load_start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True, use_fast=True)
    model = AutoModel.from_pretrained(MODEL_DIR, local_files_only=True, use_safetensors=True)
    model.eval()
    model_load_seconds = time.perf_counter() - load_start
    if model.config.hidden_size != 384:
        raise RuntimeError(f"unexpected hidden size {model.config.hidden_size}")

    sample = make_examples(SAMPLE_CONTEXTS // 2, seed=80421, prefix="scale")
    batch_profiles = []
    for batch_size in BATCH_SIZES:
        vectors, elapsed = encode_targets(tokenizer, model, sample, batch_size)
        if vectors.shape != (SAMPLE_CONTEXTS, 384) or not np.isfinite(vectors).all():
            raise RuntimeError("invalid sample feature matrix")
        batch_profiles.append({"batch_size": batch_size, "contexts": SAMPLE_CONTEXTS,
                               "seconds": elapsed, "contexts_per_second": SAMPLE_CONTEXTS / elapsed,
                               "feature_shape": list(vectors.shape),
                               "feature_sha256": hashlib.sha256(vectors.tobytes()).hexdigest()})

    rows = make_examples(PAIRS, seed=80422, prefix="cache")
    flat, extraction_seconds = encode_targets(tokenizer, model, rows, batch_size=32)
    paired = flat.reshape(PAIRS, 2, 384).reshape(PAIRS, 768)
    if not np.isfinite(paired).all():
        raise RuntimeError("non-finite pair feature")
    cache_hash = hashlib.sha256(paired.tobytes()).hexdigest()
    cache_bytes = int(paired.nbytes)
    seed_fits = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        y = np.tile(np.array([0, 1], dtype=np.int8), PAIRS // 2)
        rng.shuffle(y)
        start = time.perf_counter()
        head = LogisticRegression(solver="lbfgs", max_iter=200, C=1.0, random_state=seed)
        head.fit(paired, y)
        seed_fits.append({"seed": seed, "seconds": time.perf_counter() - start,
                          "n_iter": head.n_iter_.tolist(),
                          "coefficients_finite": bool(np.isfinite(head.coef_).all())})

    model_bytes = sum((MODEL_DIR / f).stat().st_size for f in
                      ("model.safetensors", "config.json", "tokenizer.json", "tokenizer_config.json", "vocab.txt", "special_tokens_map.json")
                      if (MODEL_DIR / f).exists())
    result = {
        "status": "PASS_SYNTHETIC_MINILM_FEATURE_PROFILE_ONLY",
        "model": weight_record,
        "model_license": "Apache-2.0 per pinned Hub metadata",
        "model_files_total_bytes": model_bytes,
        "runtime": {"torch": torch.__version__, "hidden_size": model.config.hidden_size,
                    "max_length": MAX_LENGTH, "device": "cpu", "threads": 5},
        "model_load_seconds_after_imports": model_load_seconds,
        "batch_profiles": batch_profiles,
        "synthetic_pair_rows": PAIRS,
        "target_contexts_encoded": int(flat.shape[0]),
        "pair_feature_shape": list(paired.shape),
        "pair_feature_cache_bytes": cache_bytes,
        "pair_feature_cache_sha256": cache_hash,
        "feature_extraction_seconds_batch32": extraction_seconds,
        "pair_rows_per_second": PAIRS / extraction_seconds,
        "five_seed_head_fits": seed_fits,
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limits": ["synthetic contexts only", "no WHiC/FraCaS or WordNet accessed",
                   "no accuracy or H1/H2/H3 result", "feature cache is in memory and not archived",
                   "pairing/pooling is a project representation choice", "CPU-specific profile only"],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
