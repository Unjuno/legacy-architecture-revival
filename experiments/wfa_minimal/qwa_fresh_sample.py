#!/usr/bin/env python3
"""Fresh-stream square-root spectral estimation and QWA normalization."""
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
SEEDS = (41, 43, 47, 53, 59)
SIZES = (100, 500, 2000, 10000)
BASIS = ("", "a", "b")
RANK = 3
MAXLEN = 8
BOOT_N = 10000
BOOT_SEED = 271828
PI = np.array([0.6, 0.4])
BETA = np.array([0.54, 0.50])
A = {"a": np.array([[0.28, 0.04], [0.02, 0.25]]), "b": np.array([[0.12, 0.02], [0.08, 0.15]])}


def p(x):
    v = PI.copy()
    for c in x:
        v = v @ A[c]
    return float(v @ BETA)


def sample_one(rng):
    state = 0 if rng.random() < PI[0] else 1
    chars = []
    while True:
        x = rng.random()
        if x < BETA[state]:
            return "".join(chars)
        x -= BETA[state]
        for c in ALPHABET:
            for ns, weight in enumerate(A[c][state]):
                if x < weight:
                    chars.append(c)
                    state = ns
                    break
                x -= weight
            else:
                continue
            break
        else:
            raise AssertionError("invalid transition draw")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fit(counts, n):
    def q(x):
        return math.sqrt(counts.get(x, 0) / n)
    h = np.array([[q(x + y) for y in BASIS] for x in BASIS])
    hp = np.array([q(x) for x in BASIS])
    hs = hp.copy()
    hsig = {c: np.array([[q(x + c + y) for y in BASIS] for x in BASIS]) for c in ALPHABET}
    u, s, vt = np.linalg.svd(h, full_matrices=False)
    v = vt[:RANK].T
    f = u[:, :RANK] * s[:RANK]
    fp = np.linalg.pinv(f, rcond=1e-12)
    a0 = hs @ v
    beta = fp @ hp
    mats = {c: fp @ hsig[c] @ v for c in ALPHABET}
    return a0, beta, mats, s, int(np.linalg.matrix_rank(h, tol=1e-12))


def qwa(a0, beta, mats, strings):
    alpha = np.kron(a0, a0)
    terminal = np.kron(beta, beta)
    trans = {c: np.kron(mats[c], mats[c]) for c in ALPHABET}
    total = trans["a"] + trans["b"]
    rho = float(max(abs(np.linalg.eigvals(total))))
    z = None
    if rho < 1 - 1e-12:
        z = float(alpha @ np.linalg.solve(np.eye(len(alpha)) - total, terminal))
    valid = z is not None and math.isfinite(z) and z > 0
    pred = {}
    if valid:
        for text in strings:
            state = alpha.copy()
            for c in text:
                state = state @ trans[c]
            pred[text] = float(state @ terminal) / z
    return pred, rho, z, trans


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    strings = ["".join(x) for n in range(MAXLEN + 1) for x in itertools.product(ALPHABET, repeat=n)]
    truth = {x: p(x) for x in strings}
    denom = sum(truth.values())
    hroot = np.array([[math.sqrt(p(x + y)) for y in BASIS] for x in BASIS])
    analytic_rank = int(np.linalg.matrix_rank(hroot, tol=1e-12))
    if analytic_rank != RANK:
        raise RuntimeError(f"predeclared rank invalid: expected {RANK}, got {analytic_rank}")
    seq_records, pred_records, metrics = [], [], []
    errors = {s: {} for s in SEEDS}
    t0 = time.perf_counter()
    for seed in SEEDS:
        rng = random.Random(seed)
        generated = [sample_one(rng) for _ in range(max(SIZES))]
        seq_records.extend({"seed": seed, "index": i, "sequence": x, "length": len(x)} for i, x in enumerate(generated))
        for n in SIZES:
            counts = {}
            for x in generated[:n]:
                counts[x] = counts.get(x, 0) + 1
            a0, beta, mats, singular, empirical_rank = fit(counts, n)
            pred, rho, z, lifted = qwa(a0, beta, mats, strings)
            convergent = bool(pred)
            err = None
            mass = None
            neg = None
            if convergent:
                err = sum(abs(pred[x] - truth[x]) for x in strings) / denom
                mass = sum(pred.values())
                neg = sum(value < -1e-12 for value in pred.values())
                errors[seed][n] = err
                for x in strings:
                    pred_records.append({"seed": seed, "sample_size": n, "sequence": x, "true_probability": truth[x], "qwa_probability": pred[x]})
            else:
                errors[seed][n] = None
            model_path = out / f"model_seed{seed}_n{n}.npz"
            np.savez(model_path, alpha0=a0, beta=beta, a=mats["a"], b=mats["b"], singular_values=singular)
            metrics.append({"seed": seed, "sample_size": n, "convergent": convergent, "spectral_radius": rho, "normalizer": z,
                            "normalized_l1_error": err, "support_mass_length_0_to_8": mass, "negative_scores": neg,
                            "states_after_square": len(a0) ** 2, "parameter_bytes_base_wfa": int(a0.nbytes + beta.nbytes + mats["a"].nbytes + mats["b"].nbytes),
                            "empirical_square_root_hankel_rank": empirical_rank, "singular_values": singular.tolist()})
    (out / "training_sequences.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in seq_records))
    (out / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in pred_records))
    (out / "fit_metrics.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in metrics))
    by_n = {}
    for n in SIZES:
        rows = [r for r in metrics if r["sample_size"] == n]
        vals = [r["normalized_l1_error"] for r in rows if r["convergent"]]
        by_n[str(n)] = {"convergent": len(vals), "total": len(rows), "mean_l1_if_convergent": sum(vals) / len(vals) if vals else None}
    gains = [errors[s][100] - errors[s][10000] for s in SEEDS if errors[s][100] is not None and errors[s][10000] is not None]
    ci = None
    if len(gains) == len(SEEDS):
        rng = random.Random(BOOT_SEED)
        boots = sorted(sum(rng.choice(gains) for _ in gains) / len(gains) for _ in range(BOOT_N))
        ci = [boots[249], boots[9749]]
        mean_reduction = sum(gains) / len(gains)
        relative = mean_reduction / (sum(errors[s][100] for s in SEEDS) / len(SEEDS))
    else:
        mean_reduction = relative = None
    monotonic = all(by_n[str(SIZES[i + 1])]["mean_l1_if_convergent"] is not None and by_n[str(SIZES[i])]["mean_l1_if_convergent"] is not None and by_n[str(SIZES[i + 1])]["mean_l1_if_convergent"] <= by_n[str(SIZES[i])]["mean_l1_if_convergent"] for i in range(len(SIZES)-1))
    all_valid = all(r["convergent"] and r["negative_scores"] == 0 for r in metrics)
    if by_n["10000"]["convergent"] <= 1 or (ci is not None and ci[1] <= 0):
        status = "FAIL"
    elif all_valid and monotonic and relative >= 0.25 and ci[0] > 0:
        status = "PASS"
    else:
        status = "UNCERTAIN"
    summary = {"status": status, "protocol": "research/R2_WFA_PROBABILITY_VALIDITY_PLAN.md", "analytic_sqrt_hankel_rank": analytic_rank,
               "sample_sizes": SIZES, "seeds": SEEDS, "by_sample_size": by_n, "mean_reduction_100_to_10000": mean_reduction,
               "relative_reduction": relative, "paired_seed_bootstrap_95_ci": ci, "mean_curve_nonincreasing": monotonic,
               "all_fits_convergent_nonnegative": all_valid, "per_seed_errors": errors,
               "source_support_mass_length_0_to_8": denom, "wall_seconds": time.perf_counter()-t0,
               "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
               "cpu_model": next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")), platform.processor()),
               "python": sys.version, "numpy": np.__version__, "exposed_cpu_count": os.cpu_count(),
               "thread_env": {k: os.getenv(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")}}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"plan_commit": "PENDING_PRE_RUN_COMMIT", "script_sha256": sha(Path(__file__)), "source": {"pi": PI.tolist(), "beta": BETA.tolist(), "transitions": {k:v.tolist() for k,v in A.items()}},
                "basis": BASIS, "rank": RANK, "seeds": SEEDS, "sample_sizes": SIZES,
                "training_sequences_sha256": sha(out/"training_sequences.jsonl"), "predictions_sha256": sha(out/"predictions.jsonl"), "fit_metrics_sha256": sha(out/"fit_metrics.jsonl")}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: summary[k] for k in ("status","by_sample_size","mean_reduction_100_to_10000","relative_reduction","paired_seed_bootstrap_95_ci","all_fits_convergent_nonnegative","wall_seconds","peak_rss_kib")}, indent=2))


if __name__ == "__main__":
    main()
