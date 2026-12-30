#!/usr/bin/env python3
"""Independent replay of R101 development and rule-table probe decisions."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from experiments.r101_teacher_pilot.common import MODEL_SEEDS, PROGRAM_SEEDS


def verify(score_dir: Path, data_root: Path):
    report = json.loads((score_dir / "development_screen.json").read_text())
    dev_path = score_dir / report["development_predictions_path"]
    probe_path = score_dir / report["probe_predictions_path"]
    dev = [json.loads(x) for x in dev_path.read_text().splitlines() if x]
    probes = [json.loads(x) for x in probe_path.read_text().splitlines() if x]
    if len(dev) != 3 * 3 * 1200 * 8 or len(probes) != 3 * 3 * 64:
        raise ValueError("prediction row coverage mismatch")
    cells = {(p, m, d): [] for p in PROGRAM_SEEDS for m in MODEL_SEEDS for d in (1, 2, 3, 4)}
    for row in dev:
        pred = float(row["logit"]) >= 0
        if pred != bool(row["prediction"]):
            raise ValueError("stored development prediction differs from logit threshold")
        depth = int(row["depth"])
        if not (1 <= depth <= 4):
            raise ValueError("development depth outside 1..4")
        cells[(row["program_seed"], row["model_seed"], depth)].append(
            (row["graph_id"], pred == bool(row["gold"]))
        )
    observed = {}
    for key, rows in cells.items():
        if len(rows) != 2400:
            raise ValueError(f"cell {key} expected 2,400 queries")
        grouped = {}
        for graph_id, correct in rows:
            grouped.setdefault(graph_id, []).append(correct)
        if len(grouped) != 1200 or any(len(v) != 2 for v in grouped.values()):
            raise ValueError(f"cell {key} graph clustering mismatch")
        observed[key] = float(np.mean([np.mean(v) for _, v in sorted(grouped.items())]))
    probe_index = {(x["program_seed"], x["model_seed"], tuple(x["body_pair"])): x for x in probes}
    for p in PROGRAM_SEEDS:
        program = json.loads((data_root / f"program_{p}" / "program.json").read_text())
        rule_map = {tuple(map(int, x["body"])): int(x["head"]) for x in program["rules"]}
        for m in MODEL_SEEDS:
            for left in range(8):
                for right in range(8):
                    row = probe_index[(p, m, (left, right))]
                    predicted = [int(float(x) >= 0) for x in row["logits"]]
                    target = [int(rule_map.get((left, right)) == head) for head in range(4, 8)]
                    if predicted != target or predicted != row["prediction_vector"]:
                        raise ValueError(f"probe mismatch at {p}/{m}/{left}/{right}")
    return {"status": "PASS", "development_rows": len(dev), "probe_rows": len(probes),
            "development_cell_means_recomputed": len(observed)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("score_dir")
    parser.add_argument("--data", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(Path(args.score_dir), Path(args.data)), sort_keys=True))


if __name__ == "__main__":
    main()
