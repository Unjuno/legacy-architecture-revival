#!/usr/bin/env python3
"""Fit-free execution and adequacy screen using only fit/dev archives."""
from __future__ import annotations

import argparse
import hashlib
import json
import resource
import time
from pathlib import Path

import numpy as np

from marker_runtime import answer_query, closure_masks
from serve_mlp import load_model, predict
from features import feature


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def parse(path: Path):
    started = time.perf_counter_ns()
    data = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return data, time.perf_counter_ns() - started


def evaluate_mlp(data, model):
    preds, gold = [], []
    for theory in data:
        for stratum in sorted(theory["queries_by_stratum"]):
            group = theory["queries_by_stratum"][stratum]
            for q in group:
                preds.append(predict(model, theory["edges"], q["facts"], q["target"]))
                gold.append(q["label"])
    return np.asarray(preds, dtype=np.int8), np.asarray(gold, dtype=np.int8)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--fit", type=Path, required=True)
    p.add_argument("--dev", type=Path, required=True)
    p.add_argument("--models", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    from threadpoolctl import threadpool_limits
    threadpool_limits(limits=1)
    fit, fit_parse_ns = parse(a.fit)
    dev, dev_parse_ns = parse(a.dev)
    if not fit or not dev:
        raise SystemExit("fit and dev archives must be nonempty")
    marker_correct = 0
    marker_total = 0
    # Marker output must match every development label before model adequacy is considered.
    for theory in dev:
        closure = closure_masks(16, theory["edges"])
        for group in theory["queries_by_stratum"].values():
            for q in group:
                marker_correct += answer_query(closure, q["facts"], q["target"]) == q["label"]
                marker_total += 1
    seed_results = []
    for seed in [17, 29, 43]:
        model_path = a.models / f"seed_{seed}.npz"
        model = load_model(model_path)
        pred, gold = evaluate_mlp(dev, model)
        accuracy = float(np.mean(pred == gold))
        seed_results.append({"seed": seed, "accuracy": accuracy, "adequacy_pass": accuracy >= 0.95, "prediction_count": len(gold), "weights_sha256": sha(model_path)})
        identities = []
        for theory in dev:
            for stratum in sorted(theory["queries_by_stratum"]):
                for q in theory["queries_by_stratum"][stratum]:
                    identities.append((theory["theory_id"], q["query_id"]))
        lines = [{"seed": seed, "index": i, "theory_id": identities[i][0], "query_id": identities[i][1], "prediction": int(value)} for i, value in enumerate(pred)]
        (a.out / f"dev_predictions_seed_{seed}.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines), encoding="utf-8")
    prediction_hashes = {path.name: sha(path) for path in sorted(a.out.glob("dev_predictions_seed_*.jsonl"))}
    (a.out / "prediction_manifest.json").write_text(json.dumps({"predictions": prediction_hashes}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    adequate = all(x["adequacy_pass"] for x in seed_results)
    report = {"status": "DEV_SCREEN_ONLY", "fit_sha256": sha(a.fit), "dev_sha256": sha(a.dev), "fit_theories": len(fit), "dev_theories": len(dev), "dev_parse_ns": dev_parse_ns, "fit_parse_ns": fit_parse_ns, "marker_exact": marker_correct == marker_total, "marker_correct": marker_correct, "marker_total": marker_total, "mlp_seeds": seed_results, "all_mlp_adequate": adequate, "confirmation_allowed": adequate and marker_correct == marker_total, "full_path_timing": "NOT_RUN", "threadpool_info": threadpoolctl_info(), "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (a.out / "dev_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


def threadpoolctl_info():
    from threadpoolctl import threadpool_info
    return threadpool_info()


if __name__ == "__main__":
    main()
