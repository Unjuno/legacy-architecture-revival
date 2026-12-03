#!/usr/bin/env python3
"""Check model/seed coverage, archived CSV/JSON consistency and clean predictions."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path

MODELS = (
    "A_raw_HDC", "B_teacher_HDC", "C_distilled_HDC", "D_attention_teacher",
    "E_plain_MLP_HDC", "F_plain_MLP", "G_distilled_MLP",
)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def verify(directory):
    data = json.loads((directory / "hdc_revival_results.json").read_text())
    with (directory / "hdc_revival_results.csv").open(newline="") as f:
        csv_rows = list(csv.DictReader(f))
    labels, indices, rows = data["test_labels"], data["test_indices"], data["rows"]
    n = len(labels)
    env = data["environment"]
    require(n > 0 and n == len(indices) == env["n_test"], "test size mismatch")
    require(all(type(v) is int and 0 <= v < 10 for v in labels), "bad labels")
    require(all(type(v) is int and 0 <= v < env["n_train"] + n for v in indices), "bad test indices")
    require(len(set(indices)) == n, "duplicate indices")
    seeds = sorted({r["seed"] for r in rows})
    require(bool(seeds), "empty run")
    require(len(rows) == len(csv_rows) == len(seeds) * len(MODELS), "row count mismatch")
    require({(r["seed"], r["model"]) for r in rows} == {(s,m) for s in seeds for m in MODELS}, "model/seed coverage")
    require(set(data["predictions"]) == {str(s) for s in seeds}, "prediction seed mismatch")
    for s in seeds:
        require(set(data["predictions"][str(s)]) == set(MODELS), "prediction model mismatch")
    for r,c in zip(rows,csv_rows):
        require(set(r) == set(c), "CSV columns mismatch")
        for k,v in r.items():
            ok = (math.isfinite(v) and math.isclose(float(c[k]),v,rel_tol=1e-12,abs_tol=1e-12)) if isinstance(v,(int,float)) else c[k] == v
            require(ok, f"CSV mismatch: {k}")
        preds = data["predictions"][str(r["seed"])]
        p, teacher = preds[r["model"]], preds["D_attention_teacher"]
        require(len(p) == len(teacher) == n, "prediction length")
        require(all(type(v) is int and 0 <= v < 10 for v in p), "invalid prediction")
        correct = sum(a == b for a,b in zip(p,labels))
        require(r["n"] == n and r["correct"] == correct, "correct count")
        require(math.isclose(r["acc"], correct/n,abs_tol=1e-12), "accuracy")
        require(math.isclose(r["teacher_agreement"],sum(a==b for a,b in zip(p,teacher))/n,abs_tol=1e-12), "teacher agreement")
        require(r["bytes"] > 0, "invalid model bytes")
        for k in ("acc","noisy_acc","shift_acc","teacher_agreement"):
            require(0 <= r[k] <= 1, f"invalid fraction: {k}")
        for b in ("b1","b128"):
            require(0 < r[b+"_min_us"] <= r[b+"_us"] <= r[b+"_max_us"], "latency range")
    print(f"PASS: {len(rows)} rows, {len(seeds)} seeds, {n} test examples, {len(rows)*n} predictions")
    for m in MODELS:
        group = [r for r in rows if r["model"] == m]
        print(m, f"accuracy={100*statistics.mean(r['acc'] for r in group):.2f}%", f"batch1_us={statistics.median(r['b1_us'] for r in group):.2f}")
    print("Perturbed predictions, peak RSS and energy are not archived.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)
