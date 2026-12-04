#!/usr/bin/env python3
"""Finite-sample spectral reconstruction for a known two-state stochastic WFA."""
import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np

ALPHABET = ("a", "b")
SEEDS = (17, 23, 29, 31, 37)
SAMPLE_SIZES = (100, 500, 2000, 10000)
BOOTSTRAP_SEED = 314159
BOOTSTRAP_N = 10_000
RANK = 2
MAX_EVAL_LENGTH = 8
BASIS = ("", "a", "b")
TOLERANCE = 1e-10
PI = np.array([0.6, 0.4], dtype=np.float64)
BETA = np.array([0.54, 0.50], dtype=np.float64)
TRANSITIONS = {
    "a": np.array([[0.28, 0.04], [0.02, 0.25]], dtype=np.float64),
    "b": np.array([[0.12, 0.02], [0.08, 0.15]], dtype=np.float64),
}


def exact_probability(sequence):
    state = PI.copy()
    for symbol in sequence:
        state = state @ TRANSITIONS[symbol]
    return float(state @ BETA)


def exact_basis_check():
    row_sums = np.zeros(2)
    for matrix in TRANSITIONS.values():
        row_sums += matrix.sum(axis=1)
    if not np.allclose(row_sums + BETA, np.ones(2), atol=TOLERANCE, rtol=0):
        raise AssertionError("source transitions and stop weights do not normalize")
    h = np.array([[exact_probability(p + s) for s in BASIS] for p in BASIS])
    rank = int(np.linalg.matrix_rank(h, tol=1e-12))
    support = ["".join(x) for n in range(MAX_EVAL_LENGTH + 1) for x in itertools.product(ALPHABET, repeat=n)]
    mass = sum(exact_probability(x) for x in support)
    return {"rank": rank, "hankel": h, "support_size": len(support), "support_mass": mass,
            "support_tail_mass": 1.0 - mass, "row_transition_sums": row_sums}


def sample_one(rng):
    state = 0 if rng.random() < PI[0] else 1
    chars = []
    while True:
        x = rng.random()
        stop = BETA[state]
        if x < stop:
            return "".join(chars), False
        x -= stop
        for symbol in ALPHABET:
            row = TRANSITIONS[symbol][state]
            for next_state, weight in enumerate(row):
                if x < weight:
                    chars.append(symbol)
                    state = next_state
                    break
                x -= weight
            else:
                continue
            break
        else:
            raise AssertionError("transition sampler failed to select a normalized outcome")


def empirical_moments(counts, n):
    def f(x):
        return counts.get(x, 0) / n
    h = np.array([[f(p + s) for s in BASIS] for p in BASIS], dtype=np.float64)
    hp = np.array([f(p) for p in BASIS], dtype=np.float64)
    hs = np.array([f(s) for s in BASIS], dtype=np.float64)
    h_sigma = {sym: np.array([[f(p + sym + s) for s in BASIS] for p in BASIS], dtype=np.float64) for sym in ALPHABET}
    return h, hp, hs, h_sigma


def fit_spectral(counts, n):
    h, hp, hs, h_sigma = empirical_moments(counts, n)
    u, singular, vt = np.linalg.svd(h, full_matrices=False)
    v = vt[:RANK].T
    f = u[:, :RANK] * singular[:RANK]
    f_pinv = np.linalg.pinv(f, rcond=1e-12)
    alpha0 = hs @ v
    alpha_inf = f_pinv @ hp
    matrices = {sym: f_pinv @ h_sigma[sym] @ v for sym in ALPHABET}
    params = np.concatenate([alpha0.ravel(), alpha_inf.ravel()] + [matrices[s].ravel() for s in ALPHABET])
    if not np.isfinite(params).all():
        raise FloatingPointError("non-finite spectral parameters")
    return {"alpha0": alpha0, "alpha_inf": alpha_inf, "transitions": matrices,
            "singular_values": singular, "empirical_hankel_rank": int(np.linalg.matrix_rank(h, tol=1e-12)),
            "parameter_bytes": params.nbytes}


def score_model(sequence, model):
    state = model["alpha0"].copy()
    for symbol in sequence:
        state = state @ model["transitions"][symbol]
    return float(state @ model["alpha_inf"])


def bootstrap_gain(seed_errors):
    rng = random.Random(BOOTSTRAP_SEED)
    gains = [v[100] - v[10000] for v in seed_errors.values()]
    samples = []
    for _ in range(BOOTSTRAP_N):
        samples.append(sum(rng.choice(gains) for _ in gains) / len(gains))
    samples.sort()
    return {"replicates": BOOTSTRAP_N, "seed": BOOTSTRAP_SEED,
            "ci95_low": samples[249], "ci95_high": samples[9749],
            "mean_error_reduction": sum(gains) / len(gains),
            "mean_relative_error_reduction": (sum(gains) / len(gains)) / (sum(v[100] for v in seed_errors.values()) / len(seed_errors))}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(outdir):
    outdir.mkdir(parents=True, exist_ok=False)
    analytic = exact_basis_check()
    if analytic["rank"] != RANK:
        summary = {"status": "NOT_RUN_INVALID_BASIS", "analytic_basis_rank": analytic["rank"], "expected_rank": RANK}
        (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps(summary, indent=2)); return
    eval_sequences = ["".join(x) for n in range(MAX_EVAL_LENGTH + 1) for x in itertools.product(ALPHABET, repeat=n)]
    truth = {x: exact_probability(x) for x in eval_sequences}
    denominator = sum(truth.values())
    all_predictions, train_sequences, fit_summaries, seed_errors = [], [], [], {}
    stream_times = {}
    start_all = time.perf_counter()
    for seed in SEEDS:
        rng = random.Random(seed)
        generated = []
        capped = 0
        start_gen = time.perf_counter()
        for i in range(max(SAMPLE_SIZES)):
            text, hit_cap = sample_one(rng)
            generated.append(text)
            capped += int(hit_cap)
            train_sequences.append({"seed": seed, "sample_index": i, "sequence": text, "length": len(text), "hit_max_length_cap": hit_cap})
        stream_times[str(seed)] = {"generation_seconds": time.perf_counter() - start_gen, "capped_sequences": capped}
        seed_errors[seed] = {}
        for n in SAMPLE_SIZES:
            counts = {}
            for text in generated[:n]:
                counts[text] = counts.get(text, 0) + 1
            start_fit = time.perf_counter()
            model = fit_spectral(counts, n)
            fit_seconds = time.perf_counter() - start_fit
            model_path = outdir / f"model_seed{seed}_n{n}.npz"
            np.savez(model_path, alpha0=model["alpha0"], alpha_inf=model["alpha_inf"],
                     a=model["transitions"]["a"], b=model["transitions"]["b"], singular_values=model["singular_values"])
            start_eval = time.perf_counter()
            scores = {x: score_model(x, model) for x in eval_sequences}
            evaluation_seconds = time.perf_counter() - start_eval
            if not all(math.isfinite(v) for v in scores.values()):
                raise FloatingPointError(f"non-finite predictions for seed={seed}, N={n}")
            error = sum(abs(scores[x] - truth[x]) for x in eval_sequences) / denominator
            negative_fraction = sum(v < 0 for v in scores.values()) / len(scores)
            predicted_mass = sum(scores.values())
            seed_errors[seed][n] = error
            fit_summary = {"seed": seed, "sample_size": n, "normalized_l1_error": error,
                           "negative_score_fraction": negative_fraction, "predicted_mass_length_0_to_8": predicted_mass,
                           "analytic_mass_length_0_to_8": denominator,
                           "empirical_hankel_rank": model["empirical_hankel_rank"],
                           "singular_values": model["singular_values"].tolist(),
                           "parameter_bytes": model["parameter_bytes"], "model_file_bytes": model_path.stat().st_size,
                           "fit_seconds": fit_seconds,
                           "evaluation_seconds_511_strings": evaluation_seconds}
            fit_summaries.append(fit_summary)
            for text in eval_sequences:
                all_predictions.append({"seed": seed, "sample_size": n, "sequence": text,
                                        "true_probability": truth[text], "estimated_probability": scores[text],
                                        "absolute_error": abs(scores[text] - truth[text])})
    (outdir / "training_sequences.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in train_sequences))
    (outdir / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in all_predictions))
    (outdir / "fit_metrics.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in fit_summaries))
    errors_by_n = {n: [seed_errors[s][n] for s in SEEDS] for n in SAMPLE_SIZES}
    mean_errors = {str(n): sum(errors_by_n[n]) / len(SEEDS) for n in SAMPLE_SIZES}
    gain = bootstrap_gain(seed_errors)
    nonincreasing = all(mean_errors[str(SAMPLE_SIZES[i + 1])] <= mean_errors[str(SAMPLE_SIZES[i])] for i in range(len(SAMPLE_SIZES) - 1))
    all_finite = all(math.isfinite(x) for values in seed_errors.values() for x in values)
    if gain["ci95_high"] <= 0 or any(mean_errors[str(n)] > mean_errors[str(SAMPLE_SIZES[0])] for n in SAMPLE_SIZES[1:]):
        status = "FAIL"
    elif nonincreasing and gain["mean_relative_error_reduction"] >= 0.25 and gain["ci95_low"] > 0 and all_finite:
        status = "PASS"
    else:
        status = "UNCERTAIN"
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    summary = {"status": status, "analytic_basis_rank": analytic["rank"], "sample_sizes": SAMPLE_SIZES,
               "seeds": SEEDS, "mean_normalized_l1_error": mean_errors,
               "mean_error_nonincreasing": nonincreasing, "paired_bootstrap": gain,
               "per_seed_errors": {str(s): {str(n): seed_errors[s][n] for n in SAMPLE_SIZES} for s in SEEDS},
               "support_size_0_to_8": len(eval_sequences), "analytic_support_mass": denominator,
               "capped_sample_count": sum(v["capped_sequences"] for v in stream_times.values()),
               "sample_generation": stream_times, "fit_records": fit_summaries,
               "wall_seconds_all_generation_fit_and_scoring": time.perf_counter() - start_all,
               "peak_rss_platform_units": peak_rss,
               "peak_rss_units_note": "Linux resource.getrusage ru_maxrss is KiB",
               "cpu_model": next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), platform.processor()),
               "exposed_cpu_count": os.cpu_count(), "numpy": np.__version__, "python": sys.version,
               "thread_env": {k: os.getenv(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"protocol": "research/R2_WFA_FINITE_SAMPLE_PLAN.md", "registered_plan_commit": "721d192",
                "script_sha256": sha256(Path(__file__)), "training_sequences_sha256": sha256(outdir / "training_sequences.jsonl"),
                "predictions_sha256": sha256(outdir / "predictions.jsonl"), "fit_metrics_sha256": sha256(outdir / "fit_metrics.jsonl"),
                "source_parameters": {"pi": PI.tolist(), "beta": BETA.tolist(), "transitions": {k: v.tolist() for k, v in TRANSITIONS.items()}},
                "basis": BASIS, "rank": RANK, "sample_sizes": SAMPLE_SIZES, "seeds": SEEDS,
                "analytic_basis_hankel": analytic["hankel"].tolist(), "analytic_support_tail_mass": analytic["support_tail_mass"]}
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"status": status, "mean_normalized_l1_error": mean_errors, "paired_bootstrap": gain,
                      "mean_error_nonincreasing": nonincreasing, "capped_sample_count": summary["capped_sample_count"],
                      "wall_seconds": summary["wall_seconds_all_generation_fit_and_scoring"], "peak_rss": peak_rss}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="analytic source normalization and basis check only")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.check:
        result = exact_basis_check()
        print(json.dumps({"rank": result["rank"], "hankel": result["hankel"].tolist(),
                          "support_mass_0_to_8": result["support_mass"], "tail_mass": result["support_tail_mass"]}, indent=2))
        return
    if args.out is None:
        parser.error("--out required unless --check")
    run(args.out)


if __name__ == "__main__":
    main()
