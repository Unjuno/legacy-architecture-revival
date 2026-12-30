#!/usr/bin/env python3
"""Descriptive cluster-bootstrap uncertainty for the R65 v2 teacher gate."""
import argparse
import json
from pathlib import Path
import numpy as np


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--training-report", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--resamples", type=int, default=10000)
    p.add_argument("--seed", type=int, default=65172)
    a = p.parse_args()
    report = json.loads(Path(a.training_report).read_text())
    out = {"status": "SUPPLEMENTAL_TEACHER_ADEQUACY_CI", "unit": "development_graph_cluster", "resamples": a.resamples, "seed": a.seed, "per_seed": {}}
    for seed, item in report["seeds"].items():
        x = np.asarray(item["development"]["cluster_accuracy"], dtype=float)
        rng = np.random.default_rng(a.seed)
        draws = [float(np.mean(x[rng.integers(0, len(x), len(x))])) for _ in range(a.resamples)]
        out["per_seed"][seed] = {"point_accuracy": float(np.mean(x)), "ci95_percentile": [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))], "draws": draws}
    Path(a.output).write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(json.dumps({k: {s: {key: v[key] for key in ("point_accuracy", "ci95_percentile")} for s, v in val.items()} if k == "per_seed" else val for k, val in out.items()}, sort_keys=True))


if __name__ == "__main__":
    main()
