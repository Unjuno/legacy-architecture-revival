#!/usr/bin/env python3
"""Verify archived out-of-fold shallow-tree predictions and feature records."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.tree_baseline_v2 import (  # noqa: E402
    DEFAULT_INPUT,
    extract_features,
    summarize,
)


def predict_exported_tree(model, features):
    node = 0
    decisions = 0
    while model["children_left"][node] != -1:
        feature = model["feature_index"][node]
        node = model["children_left"][node] if features[feature] <= model["threshold"][node] else model["children_right"][node]
        decisions += 1
    class_values = model["value"][node][0]
    prediction = model["classes"][max(range(len(class_values)), key=class_values.__getitem__)]
    return int(prediction), decisions


def verify(outdir):
    sums = {}
    for line in (outdir / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        sums[name.strip()] = digest
    for name, digest in sums.items():
        if hashlib.sha256((outdir / name).read_bytes()).hexdigest() != digest:
            raise AssertionError(f"checksum mismatch: {name}")
    if hashlib.sha256(DEFAULT_INPUT.read_bytes()).hexdigest() != "b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10":
        raise AssertionError("fixed input hash mismatch")

    rows = json.loads((outdir / "predictions.json").read_text())
    model_rows = json.loads((outdir / "models.json").read_text())
    summary = json.loads((outdir / "summary.json").read_text())
    source_rows = json.loads(DEFAULT_INPUT.read_text())
    source = {(r["seed"], r["example_index"], r["system"]): r for r in source_rows}
    models = {row["heldout_seed"]: row["models"] for row in model_rows}
    if len(rows) != 1620 or len(model_rows) != 3:
        raise AssertionError("unexpected OOF prediction/fold count")
    seen = set()
    for row in rows:
        key = (row["heldout_seed"], row["source_seed"], row["example_index"], row["source_system"])
        if key in seen:
            raise AssertionError(f"duplicate OOF sample: {key}")
        seen.add(key)
        if row["heldout_seed"] != row["source_seed"]:
            raise AssertionError(f"sample in wrong held-out fold: {key}")
        original = source[(row["source_seed"], row["example_index"], row["source_system"])]
        features, costs = extract_features(original)
        if features != row["features"] or costs != row["feature_costs"]:
            raise AssertionError(f"feature record mismatch: {key}")
        if original["gold"] != bool(row["gold"]) or original["predicted"] != bool(row["marker_prediction"]):
            raise AssertionError(f"label/marker mismatch: {key}")
        for model_name, output_name in (("stump", "stump_prediction"), ("tree", "tree_prediction")):
            pred, decisions = predict_exported_tree(models[row["heldout_seed"]][model_name], features)
            if pred != row[output_name] or decisions != row[f"{model_name}_decision_nodes"]:
                raise AssertionError(f"serialized model path mismatch: {key}/{model_name}")
    if summarize(rows) != summary:
        raise AssertionError("summary does not recompute from OOF predictions")
    print("PASS: checksums, fixed input, 1,620 OOF rows, feature recomputation, serialized-tree paths, labels, and summary")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("outdir", nargs="?", default="results/faustus_representation_pilot/tree_baseline_v2_20261203")
    args = parser.parse_args()
    verify((ROOT / args.outdir).resolve())


if __name__ == "__main__":
    main()
