#!/usr/bin/env python3
"""Independently validate the registered fresh-stream QWA archive."""
import hashlib
import itertools
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/wfa_qwa_fresh_sample_20261204"
ALPH = ("a", "b")
SEEDS = (41, 43, 47, 53, 59)
SIZES = (100, 500, 2000, 10000)
PI = np.array([.6, .4]); BETA = np.array([.54, .5])
A = {"a": np.array([[.28,.04],[.02,.25]]), "b": np.array([[.12,.02],[.08,.15]])}
BASIS = ("", "a", "b")


def sample(rng):
    state = 0 if rng.random() < PI[0] else 1
    chars = []
    while True:
        x = rng.random()
        if x < BETA[state]: return "".join(chars)
        x -= BETA[state]
        for c in ALPH:
            for ns, w in enumerate(A[c][state]):
                if x < w:
                    chars.append(c); state = ns; break
                x -= w
            else: continue
            break


def exact(text):
    v = PI.copy()
    for c in text: v = v @ A[c]
    return float(v @ BETA)


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    expected = []
    streams = {}
    for seed in SEEDS:
        rng = random.Random(seed); streams[seed] = [sample(rng) for _ in range(max(SIZES))]
        expected.extend({"seed": seed, "index": i, "sequence": x, "length": len(x)} for i,x in enumerate(streams[seed]))
    actual = [json.loads(x) for x in (RUN/"training_sequences.jsonl").read_text().splitlines()]
    assert actual == expected, "training streams differ from independent regeneration"
    strings = ["".join(x) for n in range(9) for x in itertools.product(ALPH, repeat=n)]
    truth = {x: exact(x) for x in strings}; denom = sum(truth.values())
    metrics = [json.loads(x) for x in (RUN/"fit_metrics.jsonl").read_text().splitlines()]
    preds = [json.loads(x) for x in (RUN/"predictions.jsonl").read_text().splitlines()]
    assert len(metrics) == 20 and len(preds) == 0, "unexpected fit or prediction count for all-divergent QWA run"
    for row in metrics:
        seed, n = row["seed"], row["sample_size"]
        model = np.load(RUN/f"model_seed{seed}_n{n}.npz")
        alpha = np.kron(model["alpha0"], model["alpha0"])
        beta = np.kron(model["beta"], model["beta"])
        mats = {c: np.kron(model[c], model[c]) for c in ALPH}
        total = mats["a"] + mats["b"]
        rho = float(max(abs(np.linalg.eigvals(total))))
        assert math.isclose(rho, row["spectral_radius"], rel_tol=1e-11, abs_tol=1e-11)
        assert rho >= 1 - 1e-12 and row["convergent"] is False
        assert row["normalized_l1_error"] is None and row["normalizer"] is None
    summary = json.loads((RUN/"summary.json").read_text())
    assert summary["status"] == "FAIL" and summary["by_sample_size"]["10000"]["convergent"] == 0
    out = {"status": "PASS", "meaning": "archive reproducibility and divergence classification verified; QWA study itself FAIL",
           "training_sequences": len(actual), "fit_records": len(metrics), "predictions": len(preds),
           "all_20_fits_nonconvergent": all(not r["convergent"] for r in metrics),
           "checksums": {name:digest(RUN/name) for name in ("training_sequences.jsonl","predictions.jsonl","fit_metrics.jsonl","summary.json")}}
    (RUN/"verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))

if __name__ == "__main__": main()
