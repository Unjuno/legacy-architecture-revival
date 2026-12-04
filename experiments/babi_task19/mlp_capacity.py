#!/usr/bin/env python3
"""Train/validation-only sparse-feature MLP capacity diagnostic for bAbI Task 19."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import scipy
import sklearn
from joblib import dump
from sklearn.feature_extraction import DictVectorizer
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits

from experiments.babi_task19.feasibility import (
    ARCHIVE, EXPECTED_ARCHIVE_SHA256, TRAIN_MEMBER, VALID_MEMBER,
    parse_split, read_member, cluster_ci, sha256_bytes, cpu_model,
)

threadpool_limits(limits=1)
WIDTHS = (256, 512, 1024)
SEEDS = (11, 22, 33)
MAX_ITER = 400


def feature_dict(ex: dict) -> dict[str, int]:
    features = {f"edge:{s}:{d}:{o}": 1 for s, d, o in ex["facts"]}
    features[f"source:{ex['source']}"] = 1
    features[f"target:{ex['target']}"] = 1
    return features


def target_label(ex: dict) -> str:
    return ",".join(ex["gold"])


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run(out: Path, registered_commit: str) -> dict:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != registered_commit or dirty:
        raise RuntimeError(f"frozen clean commit required: expected {registered_commit}, got {head}; dirty={bool(dirty)}")
    archive_sha = digest_file(ARCHIVE)
    if archive_sha != EXPECTED_ARCHIVE_SHA256:
        raise ValueError(f"source archive SHA-256 mismatch: {archive_sha}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    with __import__("tarfile").open(ARCHIVE, "r:gz") as tf:
        train_raw = read_member(tf, TRAIN_MEMBER)
        valid_raw = read_member(tf, VALID_MEMBER)
    train, train_meta = parse_split(train_raw, "train")
    valid, valid_meta = parse_split(valid_raw, "validation")
    train_labels = [target_label(ex) for ex in train]
    val_labels = [target_label(ex) for ex in valid]
    class_labels = sorted(set(train_labels))
    label_to_id = {label: i for i, label in enumerate(class_labels)}
    train_y = np.asarray([label_to_id[label] for label in train_labels], dtype=np.int64)
    vectorizer = DictVectorizer(dtype=np.float32, sparse=True, sort=True)
    tx = vectorizer.fit_transform([feature_dict(ex) for ex in train])
    vx = vectorizer.transform([feature_dict(ex) for ex in valid])
    # Measure repeatable input transformation separately; vectorizer fit is offline.
    rows = []
    candidate_metrics = []
    for width in WIDTHS:
        for seed in SEEDS:
            model = MLPClassifier(hidden_layer_sizes=(width,), activation="relu", solver="adam",
                                  alpha=1e-4, batch_size=256, learning_rate_init=1e-3,
                                  max_iter=MAX_ITER, early_stopping=True,
                                  validation_fraction=0.1, n_iter_no_change=10,
                                  random_state=seed)
            fit_start = time.perf_counter()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                model.fit(tx, train_y)
            fit_s = time.perf_counter() - fit_start
            pred_ids = model.predict(vx).astype(np.int64)
            pred = np.asarray([class_labels[int(i)] for i in pred_ids], dtype=str)
            exact = [str(p).split(",") == ex["gold"] for p, ex in zip(pred, valid)]
            ex_metric = [dict(ex) for ex in valid]
            pred_key = f"pred_{width}_{seed}"
            for ex, p in zip(ex_metric, pred):
                ex[pred_key] = str(p).split(",")
            ci = cluster_ci(ex_metric, pred_key, seed=9000 + width * 100 + seed, reps=3000)
            model_path = out / f"mlp_width{width}_seed{seed}.joblib"
            dump(model, model_path)
            # Warmup plus repeated full vectorization/prediction. Parsing is included as a shared amortized cost.
            vectorizer.transform([feature_dict(valid[0])])
            model.predict(vx[:1])
            transform_times, predict_times, serialization_times = [], [], []
            for _ in range(5):
                t0 = time.perf_counter(); vx_repeat = vectorizer.transform([feature_dict(ex) for ex in valid]); transform_times.append(time.perf_counter() - t0)
                t0 = time.perf_counter(); pred_repeat = model.predict(vx_repeat).astype(str); predict_times.append(time.perf_counter() - t0)
                t0 = time.perf_counter(); serialized_repeat = [str(x) for x in pred_repeat]; serialization_times.append(time.perf_counter() - t0)
            transform_s = float(np.median(transform_times))
            predict_s = float(np.median(predict_times))
            serial_s = float(np.median(serialization_times))
            parser_per_question = valid_meta["input_parse_seconds"] / len(valid)
            mean_inference_ms = 1000 * (transform_s + predict_s + serial_s) / len(valid)
            mean_end_to_end_ms = 1000 * (parser_per_question + (transform_s + predict_s + serial_s) / len(valid))
            parameter_bytes = int(sum(x.nbytes for x in (*model.coefs_, *model.intercepts_)))
            model_metrics = {"width": width, "seed": seed, "max_iter": MAX_ITER,
                             "n_iter": int(model.n_iter_), "final_loss": float(model.loss_),
                             "validation_exact_accuracy": float(np.mean(exact)),
                             "validation_story_cluster_bootstrap_95ci": ci,
                             "unseen_validation_labels": sorted(set(val_labels) - set(class_labels)),
                             "fit_seconds": fit_s, "convergence_warning_count": len(caught),
                             "warnings": [str(w.message) for w in caught],
                             "parameter_bytes": parameter_bytes,
                             "serialized_model_bytes": model_path.stat().st_size,
                             "vocabulary_size": len(vectorizer.vocabulary_),
                             "feature_transform_ms_per_query": 1000 * transform_s / len(valid),
                             "predict_ms_per_query": 1000 * predict_s / len(valid),
                             "answer_serialization_ms_per_query": 1000 * serial_s / len(valid),
                             "model_path_ms_per_query": mean_inference_ms,
                             "end_to_end_ms_per_query": mean_end_to_end_ms,
                             "validation_prediction_sha256": hashlib.sha256("\n".join(pred).encode()).hexdigest()}
            candidate_metrics.append(model_metrics)
            for i, (ex, p, ok) in enumerate(zip(valid, pred, exact)):
                rows.append({"width": width, "seed": seed, "story_id": ex["story_id"], "question": i,
                             "gold": target_label(ex), "prediction": str(p), "correct": bool(ok)})
    mean_by_width = {str(width): float(np.mean([x["validation_exact_accuracy"] for x in candidate_metrics if x["width"] == width])) for width in WIDTHS}
    chosen = min(WIDTHS, key=lambda width: (-mean_by_width[str(width)], width))
    adequacy = mean_by_width[str(chosen)] >= .95
    predictions_path = out / "validation_predictions.jsonl"
    predictions_path.write_text("\n".join(json.dumps(row, separators=(",", ":")) for row in rows) + "\n")
    vocabulary_json = json.dumps(vectorizer.vocabulary_, sort_keys=True, separators=(",", ":")).encode()
    (out / "vocabulary.json").write_bytes(vocabulary_json)
    summary = {"status": "COMPARATOR_ADEQUACY_PASS" if adequacy else "COMPARATOR_ADEQUACY_FAIL",
               "confirmatory_h3": False, "test_member_read_or_hashed": False,
               "train_used_for_fit": True, "selected_width": chosen,
               "selected_width_mean_validation_accuracy": mean_by_width[str(chosen)],
               "validation_accuracy_by_width_mean": mean_by_width,
               "adequacy_threshold": .95, "selection_rule": "highest mean exact validation accuracy over 3 seeds; ties choose smaller width",
               "train": {**train_meta, "path": TRAIN_MEMBER},
               "validation": {**valid_meta, "path": VALID_MEMBER, "examples": len(valid), "stories": len({x['story_id'] for x in valid})},
               "candidates": candidate_metrics,
               "features": {"type": "binary sparse bag of parsed graph-edge tokens plus source/target tokens", "n_features": len(vectorizer.vocabulary_), "vocabulary_json_bytes": len(vocabulary_json)},
               "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                               "scikit_learn": sklearn.__version__, "platform": platform.platform(),
                               "cpu_model": cpu_model(), "threads": 1,
                               "whole_process_peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)},
               "attribution": "Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698"}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    environment = {"registered_commit": head, "runner": "experiments/babi_task19/mlp_capacity.py",
                   "source_archive_sha256": archive_sha, "train_member_sha256": train_meta["sha256"],
                   "validation_member_sha256": valid_meta["sha256"], "test_member_accessed": False}
    (out / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    files = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            files.append(f"{digest_file(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("registered_commit")
    args = parser.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), indent=2))


if __name__ == "__main__":
    main()
