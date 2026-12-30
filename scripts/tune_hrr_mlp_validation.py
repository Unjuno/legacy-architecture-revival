#!/usr/bin/env python3
"""Development-only MLP adequacy tuning on archived R4 train/validation data.

This script has no test-data input and refuses to run if the archive already
contains a test split. It is not the confirmatory R4 evaluator.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import time
import warnings
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"

import numpy as np
import scipy
import sklearn
from joblib import dump
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits

from experiments.hrr_memory.hrr_assoc import E, R, sparse_rows, cpu_model

threadpool_limits(limits=1)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True, help="working directory containing archived train/validation episodes")
    p.add_argument("--out", type=Path, required=True, help="new validation-tuning output directory")
    p.add_argument("--hidden", nargs="+", type=int, default=[512, 1024])
    p.add_argument("--max-iter", type=int, default=120)
    args = p.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        raise FileExistsError(f"refusing to overwrite: {args.out}")
    if (args.input / "test.jsonl").exists():
        raise RuntimeError("refusing validation tuning after test data exists in the input archive")
    train_path, val_path = args.input / "train.jsonl", args.input / "validation.jsonl"
    train, val = read_jsonl(train_path), read_jsonl(val_path)
    tx, ty, _ = sparse_rows(train)
    vx, vy, vrows = sparse_rows(val)
    val_nfacts = np.asarray([val[ei]["n_facts"] for ei, _ in vrows])
    mask16 = val_nfacts == 16
    args.out.mkdir(parents=True, exist_ok=True)
    result_rows = []
    for hidden in args.hidden:
        clf = MLPClassifier(hidden_layer_sizes=(hidden,), activation="relu", solver="adam", alpha=1e-4,
                            batch_size=256, learning_rate_init=1e-3, max_iter=args.max_iter,
                            early_stopping=True, validation_fraction=0.1, n_iter_no_change=8,
                            random_state=11)
        started = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            clf.fit(tx, ty)
        elapsed = time.perf_counter() - started
        pred = clf.predict(vx)
        by_count = {}
        for n in (1, 2, 4, 8, 16, 32):
            mask = val_nfacts == n
            by_count[str(n)] = float(np.mean(pred[mask] == vy[mask]))
        model_path = args.out / f"mlp_hidden{hidden}_seed11.joblib"
        dump(clf, model_path)
        result_rows.append({
            "hidden": hidden,
            "seed": 11,
            "max_iter": args.max_iter,
            "n_iter_": int(clf.n_iter_),
            "final_loss": float(clf.loss_),
            "validation_accuracy_all": float(np.mean(pred == vy)),
            "validation_accuracy_16facts": float(np.mean(pred[mask16] == vy[mask16])),
            "validation_accuracy_by_fact_count": by_count,
            "elapsed_fit_s": elapsed,
            "warning_count": len(caught),
            "warnings": [str(w.message) for w in caught],
            "parameter_bytes": int(sum(a.nbytes for a in (*clf.coefs_, *clf.intercepts_))),
            "serialized_model_bytes": model_path.stat().st_size,
            "model_sha256": digest(model_path),
        })
    best = max(result_rows, key=lambda row: (row["validation_accuracy_16facts"], -row["hidden"]))
    summary = {
        "status": "VALIDATION_ONLY_TUNING",
        "confirmatory": False,
        "test_split_generated_or_read": False,
        "input_train_sha256": digest(train_path),
        "input_validation_sha256": digest(val_path),
        "train_episodes": len(train),
        "validation_episodes": len(val),
        "primary_fact_count": 16,
        "selected_by": "highest validation accuracy at 16 facts; ties choose smaller hidden width",
        "candidates": result_rows,
        "best_validation_candidate": best["hidden"],
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "sklearn": sklearn.__version__, "platform": platform.platform(), "cpu_model": cpu_model(), "threads": 1, "entities": E, "relations": R},
    }
    summary_path = args.out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    files = []
    for path in sorted(args.out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            files.append(f"{digest(path)}  {path.relative_to(args.out).as_posix()}")
    (args.out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
