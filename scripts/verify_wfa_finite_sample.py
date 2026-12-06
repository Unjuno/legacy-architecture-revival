#!/usr/bin/env python3
"""Independent regeneration and metric check for the finite-sample WFA run."""
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/wfa_finite_sample_20261204"
PI = (0.6, 0.4)
BETA = (0.54, 0.50)
AA = ((0.28, 0.04), (0.02, 0.25))
AB = ((0.12, 0.02), (0.08, 0.15))
TRANS = {"a": AA, "b": AB}
ALPHABET = ("a", "b")
SEEDS = (17, 23, 29, 31, 37)
SIZES = (100, 500, 2000, 10000)
MAXLEN = 8
RANK = 2
BOOTSTRAP_SEED = 314159
BOOTSTRAP_N = 10_000


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def source_prob(text):
    state = list(PI)
    for symbol in text:
        matrix = TRANS[symbol]
        state = [sum(state[i] * matrix[i][j] for i in range(2)) for j in range(2)]
    return sum(state[i] * BETA[i] for i in range(2))


def sample_independently(rng):
    state = 0 if rng.random() < PI[0] else 1
    output = []
    while True:
        draw = rng.random()
        if draw < BETA[state]:
            return "".join(output)
        draw -= BETA[state]
        selected = False
        for symbol in ALPHABET:
            for next_state, weight in enumerate(TRANS[symbol][state]):
                if draw < weight:
                    output.append(symbol)
                    state = next_state
                    selected = True
                    break
                draw -= weight
            if selected:
                break
        assert selected


def fit_independently(samples, n):
    counts = Counter(samples[:n])
    f = lambda text: counts[text] / n
    basis = ("", "a", "b")
    h = np.array([[f(p + s) for s in basis] for p in basis])
    hp = np.array([f(p) for p in basis])
    hs = np.array([f(s) for s in basis])
    hsigma = {sym: np.array([[f(p + sym + s) for s in basis] for p in basis]) for sym in ALPHABET}
    u, singular, vt = np.linalg.svd(h, full_matrices=False)
    v = vt[:RANK].T
    factor = u[:, :RANK] * singular[:RANK]
    inverse = np.linalg.pinv(factor, rcond=1e-12)
    alpha0 = hs @ v
    alpha_inf = inverse @ hp
    matrices = {sym: inverse @ hsigma[sym] @ v for sym in ALPHABET}
    return alpha0, alpha_inf, matrices


def model_value(text, model):
    state = model["alpha0"].copy()
    for sym in text:
        state = state @ model[sym]
    return float(state @ model["alpha_inf"])


def main():
    manifest = json.loads((OUT / "manifest.json").read_text())
    assert sha(OUT / "training_sequences.jsonl") == manifest["training_sequences_sha256"]
    assert sha(OUT / "predictions.jsonl") == manifest["predictions_sha256"]
    assert sha(OUT / "fit_metrics.jsonl") == manifest["fit_metrics_sha256"]
    training = read_jsonl(OUT / "training_sequences.jsonl")
    predictions = read_jsonl(OUT / "predictions.jsonl")
    fit_metrics = read_jsonl(OUT / "fit_metrics.jsonl")
    assert len(training) == len(SEEDS) * max(SIZES) == 50000
    assert len(predictions) == len(SEEDS) * len(SIZES) * 511 == 10220
    assert len(fit_metrics) == len(SEEDS) * len(SIZES) == 20

    stream_map = {}
    for seed in SEEDS:
        stream = [r["sequence"] for r in training if r["seed"] == seed]
        assert len(stream) == 10000
        rng = random.Random(seed)
        regenerated = [sample_independently(rng) for _ in range(10000)]
        assert stream == regenerated
        assert all(r["sample_index"] == i and not r["hit_max_length_cap"] for i, r in enumerate([x for x in training if x["seed"] == seed]))
        stream_map[seed] = stream

    eval_strings = ["".join(x) for n in range(MAXLEN + 1) for x in itertools.product(ALPHABET, repeat=n)]
    truth = {x: source_prob(x) for x in eval_strings}
    denominator = sum(truth.values())
    by_fit = {(r["seed"], r["sample_size"], r["sequence"]): r for r in predictions}
    computed = {}
    errors_by_seed = {s: {} for s in SEEDS}
    for seed in SEEDS:
        for n in SIZES:
            alpha0, alphainf, matrices = fit_independently(stream_map[seed], n)
            model = {"alpha0": alpha0, "alpha_inf": alphainf, **matrices}
            saved = np.load(OUT / f"model_seed{seed}_n{n}.npz")
            assert np.allclose(saved["alpha0"], alpha0, atol=1e-12, rtol=0)
            assert np.allclose(saved["alpha_inf"], alphainf, atol=1e-12, rtol=0)
            assert np.allclose(saved["a"], matrices["a"], atol=1e-12, rtol=0)
            assert np.allclose(saved["b"], matrices["b"], atol=1e-12, rtol=0)
            absolute = 0.0
            for text in eval_strings:
                pred = model_value(text, model)
                row = by_fit[(seed, n, text)]
                assert abs(pred - row["estimated_probability"]) <= 1e-12
                assert abs(truth[text] - row["true_probability"]) <= 1e-12
                absolute += abs(pred - truth[text])
            errors_by_seed[seed][n] = absolute / denominator
            computed[(seed, n)] = errors_by_seed[seed][n]

    means = {str(n): sum(errors_by_seed[s][n] for s in SEEDS) / len(SEEDS) for n in SIZES}
    deltas = [errors_by_seed[s][100] - errors_by_seed[s][10000] for s in SEEDS]
    rng = random.Random(BOOTSTRAP_SEED)
    boots = sorted(sum(rng.choice(deltas) for _ in SEEDS) / len(SEEDS) for _ in range(BOOTSTRAP_N))
    ci = [boots[249], boots[9749]]
    summary = json.loads((OUT / "summary.json").read_text())
    assert all(abs(means[str(n)] - summary["mean_normalized_l1_error"][str(n)]) < 1e-12 for n in SIZES)
    assert all(abs(ci[i] - summary["paired_bootstrap"]["ci95_low" if i == 0 else "ci95_high"]) < 1e-12 for i in range(2))
    assert summary["status"] == "PASS"
    result = {"status": "PASS_REGENERATED_SAMPLES_MODELS_AND_METRICS", "training_rows": len(training),
              "prediction_rows": len(predictions), "mean_normalized_l1_error": means,
              "paired_bootstrap_ci95_error_reduction": ci,
              "mean_relative_error_reduction": (sum(deltas) / len(deltas)) / (sum(errors_by_seed[s][100] for s in SEEDS) / len(SEEDS)),
              "sample_streams_regenerated": True, "all_saved_model_parameters_verified": True,
              "all_10220_scores_verified": True}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
