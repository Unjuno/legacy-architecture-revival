#!/usr/bin/env python3
"""Post-hoc QWA probability-validity diagnostic on the viewed finite-sample WFA fits."""
import hashlib
import itertools
import json
import argparse
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/wfa_finite_sample_20261204"
SEEDS = (17, 23, 29, 31, 37)
SIZES = (100, 500, 2000, 10000)
ALPHABET = ("a", "b")
PI = np.array([0.6, 0.4])
BETA = np.array([0.54, 0.50])
TRANS = {"a": np.array([[0.28, 0.04], [0.02, 0.25]]), "b": np.array([[0.12, 0.02], [0.08, 0.15]])}


def exact_prob(text):
    v = PI.copy()
    for c in text:
        v = v @ TRANS[c]
    return float(v @ BETA)


def qwa_prob(text, a0, beta, mats, z):
    v = a0.copy()
    for c in text:
        v = v @ mats[c]
    return float(v @ beta) / z


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=SOURCE / "posthoc_qwa_diagnostic")
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    eval_strings = ["".join(x) for n in range(9) for x in itertools.product(ALPHABET, repeat=n)]
    truth = {x: exact_prob(x) for x in eval_strings}
    support_mass = sum(truth.values())
    records, fit_records = [], []
    for seed in SEEDS:
        for n in SIZES:
            path = SOURCE / f"model_seed{seed}_n{n}.npz"
            with np.load(path) as saved:
                alpha0, beta = saved["alpha0"], saved["alpha_inf"]
                base = {"a": saved["a"], "b": saved["b"]}
            alpha = np.kron(alpha0, alpha0)
            terminal = np.kron(beta, beta)
            matrices = {c: np.kron(base[c], base[c]) for c in ALPHABET}
            total_transition = sum(matrices.values())
            rho = float(max(abs(np.linalg.eigvals(total_transition))))
            if rho < 1.0 - 1e-12:
                z = float(alpha @ np.linalg.solve(np.eye(total_transition.shape[0]) - total_transition, terminal))
            else:
                z = None
            valid = z is not None and np.isfinite(z) and z > 0
            if valid:
                predictions = {x: qwa_prob(x, alpha, terminal, matrices, z) for x in eval_strings}
                err = sum(abs(predictions[x] - truth[x]) for x in eval_strings) / support_mass
                finite_mass = sum(predictions.values())
                negative_count = sum(predictions[x] < -1e-12 for x in eval_strings)
                fit_records.append({"seed": seed, "sample_size": n, "convergent": True, "spectral_radius": rho,
                                    "normalizer": z, "support_mass_length_0_to_8": finite_mass,
                                    "support_tail_mass": 1.0 - finite_mass, "normalized_l1_error": err,
                                    "negative_score_count": negative_count, "states_after_square": len(alpha),
                                    "base_wa_parameter_bytes": 96})
                for text in eval_strings:
                    records.append({"seed": seed, "sample_size": n, "sequence": text,
                                    "true_probability": truth[text], "qwa_probability": predictions[text]})
            else:
                fit_records.append({"seed": seed, "sample_size": n, "convergent": False,
                                    "spectral_radius": rho, "normalizer": z, "support_mass_length_0_to_8": None,
                                    "support_tail_mass": None, "normalized_l1_error": None,
                                    "negative_score_count": 0, "states_after_square": len(alpha),
                                    "base_wa_parameter_bytes": 96})
    (out / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records))
    (out / "fit_metrics.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in fit_records))
    by_size = {}
    for n in SIZES:
        rows = [r for r in fit_records if r["sample_size"] == n]
        valid_rows = [r for r in rows if r["convergent"]]
        by_size[str(n)] = {"convergent_fits": len(valid_rows), "total_fits": len(rows),
                           "mean_normalized_l1_error_if_convergent": (sum(r["normalized_l1_error"] for r in valid_rows) / len(valid_rows) if valid_rows else None),
                           "mean_support_mass_if_convergent": (sum(r["support_mass_length_0_to_8"] for r in valid_rows) / len(valid_rows) if valid_rows else None),
                           "mean_spectral_radius": sum(r["spectral_radius"] for r in rows) / len(rows)}
    summary = {"status": "POST_HOC_EXPLORATORY_ONLY", "reuse": "same source WFA, sample streams, ranks and bases as the registered WFA; no confirmatory claim",
               "transform": "QWA with symbol matrices A_sigma tensor A_sigma; normalize by alpha_Q (I - sum A_sigma_Q)^-1 beta_Q when spectral radius < 1 and normalizer finite positive",
               "source_support_mass_length_0_to_8": support_mass, "by_sample_size": by_size,
               "note": "QWA scores are nonnegative by squaring, but an infinite-string distribution is available only for convergent fits; this diagnostic does not update the registered primary status."}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
