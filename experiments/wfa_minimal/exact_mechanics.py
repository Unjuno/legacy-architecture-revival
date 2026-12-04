#!/usr/bin/env python3
"""Exact tiny WFA evaluator fixture based on Balle et al. (2014), §2."""
import argparse
import hashlib
import itertools
import json
import platform
import sys
from pathlib import Path

ALPHABET = ("a", "b")
ALPHA0 = (1, -1)
ALPHA_INF = (2, 1)
TRANSITIONS = {
    "a": ((1, 1), (0, 1)),
    "b": ((0, 1), (1, 0)),
}
MAX_LENGTH = 6


def evaluate_by_matrices(sequence):
    """Evaluate alpha0^T A_x1 ... A_xn alpha_inf with Python integers."""
    state = list(ALPHA0)
    for symbol in sequence:
        matrix = TRANSITIONS[symbol]
        state = [sum(state[i] * matrix[i][j] for i in range(2)) for j in range(2)]
    return sum(state[i] * ALPHA_INF[i] for i in range(2))


def evaluate_by_paths(sequence):
    """Independent expanded sum over all hidden-state paths."""
    total = 0
    n = len(sequence)
    for states in itertools.product(range(2), repeat=n + 1):
        value = ALPHA0[states[0]]
        for t, symbol in enumerate(sequence):
            value *= TRANSITIONS[symbol][states[t]][states[t + 1]]
        value *= ALPHA_INF[states[-1]]
        total += value
    return total


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(outdir):
    outdir.mkdir(parents=True, exist_ok=False)
    rows = []
    for length in range(MAX_LENGTH + 1):
        for sequence in itertools.product(ALPHABET, repeat=length):
            rows.append({"sequence": "".join(sequence), "length": length,
                         "matrix_value": evaluate_by_matrices(sequence),
                         "enumerated_path_value": evaluate_by_paths(sequence)})
    mismatches = [r for r in rows if r["matrix_value"] != r["enumerated_path_value"]]
    if mismatches:
        status = "FAIL"
    else:
        status = "PASS"
    (outdir / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    summary = {"status": status, "sequences": len(rows), "lengths": list(range(MAX_LENGTH + 1)),
               "empty_string_value": evaluate_by_matrices(()), "empty_dot_product": sum(ALPHA0[i] * ALPHA_INF[i] for i in range(2)),
               "mismatches": len(mismatches), "max_abs_weight": max(abs(r["matrix_value"]) for r in rows)}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"plan": "research/R2_WFA_MECHANICS_PLAN.md", "registered_plan_commit": "9b10fd7",
                "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
                "script_sha256": sha256(Path(__file__)), "alphabet": ALPHABET,
                "alpha0": ALPHA0, "alpha_inf": ALPHA_INF, "transitions": TRANSITIONS,
                "max_length": MAX_LENGTH, "output_sha256": sha256(outdir / "predictions.jsonl")}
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
