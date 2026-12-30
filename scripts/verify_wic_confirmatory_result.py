#!/usr/bin/env python3
"""Independent replay of the frozen WiC score and seed/target bootstrap."""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import zipfile
import numpy as np

SEEDS = (17, 29, 43, 71, 101)
ARMS = ("A", "B", "F", "D")
DRAWS = 10_000
BOOT_SEED = 9171


def parse(z, split):
    data = z.read(f"{split}/{split}.data.txt").decode().splitlines()
    labels = z.read(f"{split}/{split}.gold.txt").decode().splitlines()
    assert len(data) == len(labels)
    out = []
    for n, (line, label) in enumerate(zip(data, labels), 1):
        word, pos, ij, left, right = line.split("\t")
        i, j = map(int, ij.split("-"))
        for sentence, index in ((left, i), (right, j)):
            assert 0 <= index < len(sentence.split()), (split, n, index)
        out.append({"split": split, "line": n, "word": word, "pos": pos, "i": i, "j": j,
                    "left": left, "right": right, "y": int(label == "T")})
    return out


def norm(s):
    return " ".join(s.casefold().split())


def duplicate_key(r):
    return (r["word"].casefold(), r["pos"], tuple(sorted((norm(r["left"]), norm(r["right"])))) )


def contexts(r):
    return {(r["word"].casefold(), r["pos"], norm(r["left"])),
            (r["word"].casefold(), r["pos"], norm(r["right"]))}


def unique_rows(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[duplicate_key(row)].append(row)
    keep = []
    for group in groups.values():
        if len({r["y"] for r in group}) == 1:
            keep.append(group[0])
    return sorted(keep, key=lambda r: r["line"])


def remove_context_overlap(higher, lower):
    seen = set().union(*(contexts(r) for r in higher)) if higher else set()
    return [r for r in lower if not (contexts(r) & seen)]


def score(y, p):
    return float(np.mean(np.asarray(y) == np.asarray(p)))


def ci(v):
    return [float(np.quantile(v, .025)), float(np.quantile(v, .975))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, default=Path("/tmp/legacy-wic-v1/WiC_dataset.zip"))
    ap.add_argument("--predictions", type=Path, default=Path("/tmp/legacy-wic-v1/study/score/raw_predictions.jsonl"))
    ap.add_argument("--aggregate", type=Path, default=Path("results/wic_sense_context_20261210_attempt002/aggregate_metrics.json"))
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    with zipfile.ZipFile(a.archive) as z:
        tr, dv, te = (parse(z, s) for s in ("train", "dev", "test"))
    tr = unique_rows(tr)
    dv = remove_context_overlap(tr, unique_rows(dv))
    te = remove_context_overlap(dv, remove_context_overlap(tr, unique_rows(te)))
    raw = [json.loads(line) for line in a.predictions.read_text().splitlines() if line]
    assert len(te) == len(raw)
    hashes = [hashlib.sha256((r["word"] + "\0" + r["left"] + "\0" + r["right"]).encode()).hexdigest() for r in te]
    assert hashes == [r["row_hash"] for r in raw], "test row identity/order differs from frozen predictions"
    y = np.asarray([r["y"] for r in te], dtype=np.int64)
    preds = {s: {arm: np.asarray([r["predictions"][str(s)][arm] for r in raw], dtype=np.int64)
                 for arm in ARMS} for s in SEEDS}
    per_seed = {str(s): {arm: score(y, preds[s][arm]) for arm in ARMS} for s in SEEDS}
    targets = np.asarray([r["word"].casefold() for r in te])
    unique_targets = np.unique(targets)
    groups = {w: np.flatnonzero(targets == w) for w in unique_targets}
    rng = np.random.default_rng(BOOT_SEED)
    dists = {"H1_B_minus_A": [], "H3_A_minus_F": [], "B_minus_D_diagnostic": []}
    per_arm_dist = {arm: [] for arm in ARMS}
    for _ in range(DRAWS):
        ss = rng.choice(list(SEEDS), size=len(SEEDS), replace=True)
        ws = rng.choice(unique_targets, size=len(unique_targets), replace=True)
        ix = np.concatenate([groups[w] for w in ws])
        vals = {arm: float(np.mean([score(y[ix], preds[s][arm][ix]) for s in ss])) for arm in ARMS}
        for arm in ARMS:
            per_arm_dist[arm].append(vals[arm])
        dists["H1_B_minus_A"].append(vals["B"] - vals["A"])
        dists["H3_A_minus_F"].append(vals["A"] - vals["F"])
        dists["B_minus_D_diagnostic"].append(vals["B"] - vals["D"])
    aggregate = json.loads(a.aggregate.read_text())
    derived = {"per_seed_accuracy": per_seed,
               "mean_seed_accuracy": {arm: float(np.mean([per_seed[str(s)][arm] for s in SEEDS])) for arm in ARMS},
               "bootstrap_ci95": {k: ci(v) for k, v in dists.items()},
               "per_arm_bootstrap_ci95": {arm: ci(v) for arm, v in per_arm_dist.items()},
               "test_rows": len(te), "train_rows_after_filter": len(tr), "dev_rows_after_filter": len(dv),
               "unique_test_target_words": len(unique_targets),
               "row_hash_and_order_replay": "PASS", "registered_bootstrap_replay": "PASS"}
    for arm in ARMS:
        assert abs(derived["mean_seed_accuracy"][arm] - aggregate["accuracy"][arm]["mean_seed_accuracy"]) < 1e-12
        assert np.allclose(derived["per_arm_bootstrap_ci95"][arm],
                           aggregate["bootstrap"]["per_arm_accuracy"][arm]["ci95_percentile"], atol=1e-12)
    for key, archived in (("H1_B_minus_A", "delta_B_minus_A_H1"),
                          ("H3_A_minus_F", "delta_A_minus_F_H3"),
                          ("B_minus_D_diagnostic", "delta_B_minus_D_diagnostic")):
        assert np.allclose(derived["bootstrap_ci95"][key],
                           aggregate["bootstrap"][archived]["ci95_percentile"], atol=1e-12)
    a.output.write_text(json.dumps(derived, indent=2, sort_keys=True) + "\n")
    print(json.dumps(derived, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
