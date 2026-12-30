#!/usr/bin/env python3
"""Exact Hankel/SVD reconstruction fixture for a tiny WFA."""
import argparse
import hashlib
import itertools
import json
import platform
import sys
from pathlib import Path

import numpy as np

ALPHABET = ("a", "b")
ALPHA0 = np.array([1.0, -1.0])
ALPHA_INF = np.array([2.0, 1.0])
TRANSITIONS = {
    "a": np.array([[1.0, 1.0], [0.0, 1.0]]),
    "b": np.array([[0.0, 1.0], [1.0, 0.0]]),
}
BASIS = ("", "a", "b")
MAX_LENGTH = 6
RANK = 2
TOLERANCE = 1e-8


def original_value(sequence):
    state = ALPHA0.copy()
    for symbol in sequence:
        state = state @ TRANSITIONS[symbol]
    return float(state @ ALPHA_INF)


def reconstructed_value(sequence, alpha0, alpha_inf, transitions):
    state = alpha0.copy()
    for symbol in sequence:
        state = state @ transitions[symbol]
    return float(state @ alpha_inf)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recover():
    h = np.array([[original_value(p + s) for s in BASIS] for p in BASIS])
    hp = np.array([original_value(p) for p in BASIS])
    hs = np.array([original_value(s) for s in BASIS])
    h_sigma = {
        symbol: np.array([[original_value(p + symbol + s) for s in BASIS] for p in BASIS])
        for symbol in ALPHABET
    }
    u, singular, vt = np.linalg.svd(h, full_matrices=False)
    numerical_rank = int(np.linalg.matrix_rank(h, tol=1e-10))
    v = vt[:RANK].T
    f = u[:, :RANK] * singular[:RANK]
    alpha0 = hs @ v
    alpha_inf = np.linalg.pinv(f) @ hp
    transitions = {symbol: np.linalg.pinv(f) @ h_sigma[symbol] @ v for symbol in ALPHABET}
    return h, singular, numerical_rank, alpha0, alpha_inf, transitions


def run(outdir):
    outdir.mkdir(parents=True, exist_ok=False)
    h, singular, numerical_rank, alpha0, alpha_inf, transitions = recover()
    rows = []
    for length in range(MAX_LENGTH + 1):
        for sequence in itertools.product(ALPHABET, repeat=length):
            original = original_value(sequence)
            reconstructed = reconstructed_value(sequence, alpha0, alpha_inf, transitions)
            error = abs(original - reconstructed)
            rows.append({"sequence": "".join(sequence), "length": length, "original_value": original,
                         "reconstructed_value": reconstructed, "absolute_error": error})
    max_error = max(r["absolute_error"] for r in rows)
    mean_error = sum(r["absolute_error"] for r in rows) / len(rows)
    status = "PASS" if numerical_rank == RANK and max_error <= TOLERANCE else "FAIL"
    (outdir / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    summary = {"status": status, "sequence_count": len(rows), "basis": BASIS, "expected_rank": RANK,
               "numerical_rank": numerical_rank, "singular_values": singular.tolist(),
               "absolute_tolerance": TOLERANCE, "max_absolute_error": max_error,
               "mean_absolute_error": mean_error, "empty_string_original": rows[0]["original_value"],
               "empty_string_reconstructed": rows[0]["reconstructed_value"]}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"plan": "research/R2_WFA_SPECTRAL_RECONSTRUCTION_PLAN.md", "registered_plan_commit": "90b767d",
                "script_sha256": sha256(Path(__file__)), "prediction_sha256": sha256(outdir / "predictions.jsonl"),
                "numpy": np.__version__, "python": sys.version, "platform": platform.platform(),
                "hankel": h.tolist(), "alpha0": ALPHA0.tolist(), "alpha_inf": ALPHA_INF.tolist(),
                "transitions": {k: v.tolist() for k, v in TRANSITIONS.items()}}
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    if status != "PASS":
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    run(args.out)


if __name__ == "__main__":
    main()
