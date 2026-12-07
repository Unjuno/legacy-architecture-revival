"""Train five lightweight logistic readouts on the fit split only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import sklearn
import torch
import transformers
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

from .feature_extractor import BGEOrderedSpanEncoder, MODEL_ID, MODEL_REVISION


SEEDS = (17, 23, 41, 73, 101)
CLASSES = ("A_TO_B", "B_TO_A", "NO_EDGE")
ROOT = Path(__file__).resolve().parents[2]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def load_fit_rows(inputs_path: Path, gold_path: Path):
    inputs = read_jsonl(inputs_path)
    gold = read_jsonl(gold_path)
    if len(inputs) != len(gold):
        raise ValueError("fit input/gold theory counts differ")
    texts, pairs, labels = [], [], []
    for data, truth in zip(inputs, gold):
        if data["case_id"] != truth["case_id"] or truth["split"] != "fit":
            raise ValueError("mismatched or non-fit record supplied to readout training")
        if data["queries"]:
            raise ValueError("fit inputs must not contain answer queries")
        row_map = {row["row_id"]: row for row in data["premises"]}
        if set(row_map) != set(truth["premise_labels"]):
            raise ValueError("fit premise labels do not align with input rows")
        if set(truth["premise_labels"].values()) != set(CLASSES):
            raise ValueError("fit split does not contain all three relation classes")
        for row in data["premises"]:
            texts.append(row["text"])
            pairs.append(tuple(row["candidate_pair"]))
            labels.append(truth["premise_labels"][row["row_id"]])
    if not texts:
        raise ValueError("fit split contains no labeled premises")
    if set(labels) != set(CLASSES):
        raise ValueError("combined fit rows do not contain all classes")
    return texts, pairs, np.asarray(labels, dtype=object)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit-inputs", type=Path, required=True)
    parser.add_argument("--fit-gold", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--registration-record", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--feature-extractor", type=Path, default=Path(__file__).with_name("feature_extractor.py"))
    args = parser.parse_args()

    registration = json.loads(args.registration_record.read_text(encoding="utf-8"))
    if registration.get("status") != "REGISTERED":
        raise SystemExit("refusing head training before the H1 protocol is REGISTERED")
    if registration.get("protocol_sha256") != sha256(args.protocol):
        raise SystemExit("registration record does not match the supplied protocol hash")
    if registration.get("training_runner_sha256") != sha256(Path(__file__)):
        raise SystemExit("registration record does not match this head-training code")
    if registration.get("feature_extractor_sha256") != sha256(args.feature_extractor):
        raise SystemExit("registration record does not match this feature extractor")
    if registration.get("model_id") != MODEL_ID or registration.get("model_revision") != MODEL_REVISION:
        raise SystemExit("registration model ID/revision differs from this runner")
    if registration.get("training_seeds") != list(SEEDS):
        raise SystemExit("registered readout seeds differ from this runner")
    expected_readout = {"solver": "saga", "penalty": "l2", "C": 1.0, "max_iter": 3000, "tol": 1e-4}
    if registration.get("readout") != expected_readout:
        raise SystemExit("registered readout hyperparameters differ from this runner")
    if registration.get("model_weights_sha256") != sha256(args.model_dir / "model.safetensors"):
        raise SystemExit("local pinned BGE weight hash differs from registration")

    started = time.perf_counter()
    texts, pairs, labels = load_fit_rows(args.fit_inputs, args.fit_gold)
    load_seconds = time.perf_counter() - started
    encoder_start = time.perf_counter()
    encoder = BGEOrderedSpanEncoder(args.model_dir, threads=2)
    encoder_load_seconds = time.perf_counter() - encoder_start
    feature_start = time.perf_counter()
    features = encoder.encode(texts, pairs, batch_size=32)
    feature_seconds = time.perf_counter() - feature_start
    if features.shape != (len(labels), 3 * encoder.hidden_size):
        raise RuntimeError("unexpected fit feature shape")

    args.output_dir.mkdir(parents=True, exist_ok=False)
    head_records = []
    for seed in SEEDS:
        estimator = LogisticRegression(
            solver="saga", penalty="l2", C=1.0, max_iter=3000, tol=1e-4,
            random_state=seed, n_jobs=1,
        )
        fit_start = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            estimator.fit(features, labels)
        fit_seconds = time.perf_counter() - fit_start
        head_path = args.output_dir / f"head_seed_{seed}.joblib"
        joblib.dump(estimator, head_path, compress=3)
        head_records.append({
            "seed": seed,
            "path": head_path.name,
            "sha256": sha256(head_path),
            "size_bytes": head_path.stat().st_size,
            "fit_seconds": fit_seconds,
            "n_iter": estimator.n_iter_.tolist(),
            "convergence_warnings": [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)],
        })

    manifest = {
        "status": "TRAINED_ON_FIT_ONLY",
        "protocol_sha256": sha256(args.protocol),
        "registration_sha256": sha256(args.registration_record),
        "fit_inputs_sha256": sha256(args.fit_inputs),
        "fit_gold_sha256": sha256(args.fit_gold),
        "feature_extractor_sha256": sha256(args.feature_extractor),
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "model_weights_sha256": sha256(args.model_dir / "model.safetensors"),
        "training_examples": len(labels),
        "feature_shape": list(features.shape),
        "label_counts": {label: int(np.sum(labels == label)) for label in CLASSES},
        "seeds": list(SEEDS),
        "offline_fit_data_load_seconds": load_seconds,
        "offline_encoder_load_seconds": encoder_load_seconds,
        "offline_feature_extraction_seconds": feature_seconds,
        "heads": head_records,
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "sklearn": sklearn.__version__,
            "joblib": joblib.__version__,
            "numpy": np.__version__,
            "cpu_count": os.cpu_count(),
            "torch_threads": torch.get_num_threads(),
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "elapsed_seconds": time.perf_counter() - started,
    }
    manifest_path = args.output_dir / "training_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
