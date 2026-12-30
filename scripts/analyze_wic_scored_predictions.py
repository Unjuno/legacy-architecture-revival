#!/usr/bin/env python3
"""Post-hoc descriptive counts for the frozen WiC score; does not refit or retune."""
import argparse
import json
from collections import Counter
from pathlib import Path

SEEDS = (17, 29, 43, 71, 101)
ARMS = ("A", "B", "F", "D")
PAIRS = (("B", "A"), ("A", "F"), ("B", "D"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", type=Path)
    parser.add_argument("aggregate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records = [json.loads(line) for line in args.predictions.read_text().splitlines() if line]
    if not records or len({r["row_hash"] for r in records}) != len(records):
        raise SystemExit("empty or duplicate row hashes")
    y = [int(r["gold"]) for r in records]
    if any(v not in (0, 1) for v in y):
        raise SystemExit("non-binary labels")
    for row in records:
        if set(map(int, row["predictions"])) != set(SEEDS):
            raise SystemExit("seed inventory mismatch")
        for seed in SEEDS:
            if set(row["predictions"][str(seed)]) != set(ARMS):
                raise SystemExit("arm inventory mismatch")
            if any(row["predictions"][str(seed)][arm] not in (0, 1) for arm in ARMS):
                raise SystemExit("non-binary prediction")

    per_seed = {}
    pair_discordance = {f"{left}_vs_{right}": {"left_only_correct": 0, "right_only_correct": 0,
                                                   "both_correct": 0, "both_wrong": 0}
                        for left, right in PAIRS}
    pooled = {arm: Counter() for arm in ARMS}
    for seed in SEEDS:
        cfs = {}
        per_seed[str(seed)] = {"accuracy": {}, "confusion_TN_FP_FN_TP": {}}
        for arm in ARMS:
            pred = [r["predictions"][str(seed)][arm] for r in records]
            tn = sum(a == 0 and b == 0 for a, b in zip(y, pred))
            fp = sum(a == 0 and b == 1 for a, b in zip(y, pred))
            fn = sum(a == 1 and b == 0 for a, b in zip(y, pred))
            tp = sum(a == 1 and b == 1 for a, b in zip(y, pred))
            per_seed[str(seed)]["accuracy"][arm] = (tn + tp) / len(y)
            per_seed[str(seed)]["confusion_TN_FP_FN_TP"][arm] = [tn, fp, fn, tp]
            pooled[arm].update({"TN": tn, "FP": fp, "FN": fn, "TP": tp})
            cfs[arm] = [a == b for a, b in zip(y, pred)]
        for left, right in PAIRS:
            key = f"{left}_vs_{right}"
            for lc, rc in zip(cfs[left], cfs[right]):
                if lc and rc:
                    pair_discordance[key]["both_correct"] += 1
                elif not lc and not rc:
                    pair_discordance[key]["both_wrong"] += 1
                elif lc:
                    pair_discordance[key]["left_only_correct"] += 1
                else:
                    pair_discordance[key]["right_only_correct"] += 1

    agg = json.loads(args.aggregate.read_text())
    for arm in ARMS:
        recomputed = sum(per_seed[str(s)]["accuracy"][arm] for s in SEEDS) / len(SEEDS)
        if abs(recomputed - agg["accuracy"][arm]["mean_seed_accuracy"]) > 1e-12:
            raise SystemExit(f"aggregate accuracy mismatch for {arm}")
    result = {
        "status": "POSTHOC_DESCRIPTIVE_AUDIT_PASS",
        "purpose": "aggregate confusion and paired correctness counts only; no gate or model selection changed",
        "unique_row_hashes": len(records),
        "labels_F_T": {"F": y.count(0), "T": y.count(1)},
        "per_seed_accuracy": per_seed,
        "confusion_counts_summed_over_five_seeds": {arm: dict(pooled[arm]) for arm in ARMS},
        "paired_correctness_counts_summed_over_five_seeds": pair_discordance,
        "aggregate_accuracy_crosscheck": "PASS",
        "resampling_or_inference": "none; frozen score run's registered hierarchical intervals remain authoritative",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "unique_row_hashes", "labels_F_T", "confusion_counts_summed_over_five_seeds", "paired_correctness_counts_summed_over_five_seeds", "aggregate_accuracy_crosscheck")}, indent=2))


if __name__ == "__main__":
    main()
