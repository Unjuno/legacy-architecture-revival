#!/usr/bin/env python3
"""Rebuild every preregistered R64 paired-cluster bootstrap draw from metrics."""
import argparse, json
from pathlib import Path
import numpy as np


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metrics", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    metrics = json.loads(Path(a.metrics).read_text())
    systems = metrics["per_system"]
    seeds = [str(s) for s in metrics["evaluation"]["seeds"]]
    n = len(systems["A"]["fixed"]["cluster_accuracy"])
    pairs = {
        "C_minus_A": ("C", np.asarray([systems["C"][s]["cluster_accuracy"] for s in seeds]), np.asarray([systems["A"]["fixed"]["cluster_accuracy"]])),
        "C_minus_B": ("B", np.asarray([systems["C"][s]["cluster_accuracy"] for s in seeds]), np.asarray([systems["B"][s]["cluster_accuracy"] for s in seeds])),
        "C_minus_F": ("F", np.asarray([systems["C"][s]["cluster_accuracy"] for s in seeds]), np.asarray([systems["F"][s]["cluster_accuracy"] for s in seeds])),
    }
    result = {"unit": "paired_graph_cluster", "resamples": 10000, "seed": 64161, "development_clusters": n, "draws": {}}
    for name, (_, x, y) in pairs.items():
        rng = np.random.default_rng(64161)
        values = []
        for _ in range(10000):
            ix = rng.integers(0, n, n)
            values.append(float(np.mean(x[:, ix]) - np.mean(y[:, ix])))
        result["draws"][name] = values
    Path(a.output).write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
