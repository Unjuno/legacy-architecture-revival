#!/usr/bin/env python3
"""Independent post-run replay of the frozen R101 attempt-004 score artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from experiments.r101_teacher_pilot.common import MODEL_SEEDS, PROGRAM_SEEDS

BOOTSTRAP_DRAWS = 20_000
BOOTSTRAP_SEED = 101901
ALPHA_TAIL = 0.05 / 36


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


def replay(score_dir: Path, data_root: Path):
    report_path = score_dir / "development_screen.json"
    report = json.loads(report_path.read_text())
    dev_path = score_dir / report["development_predictions_path"]
    probe_path = score_dir / report["probe_predictions_path"]
    dev = jsonl(dev_path)
    probes = jsonl(probe_path)
    if sha(dev_path) != report["development_predictions_sha256"]:
        raise ValueError("development prediction hash mismatch")
    if sha(probe_path) != report["probe_predictions_sha256"]:
        raise ValueError("probe prediction hash mismatch")
    if len(dev) != 86_400 or len(probes) != 576:
        raise ValueError("prediction row coverage mismatch")

    keys = [(p, m, d) for p in PROGRAM_SEEDS for m in MODEL_SEEDS for d in (1, 2, 3, 4)]
    by_cell = {key: {} for key in keys}
    seen_queries = set()
    for row in dev:
        key = (int(row["program_seed"]), int(row["model_seed"]), int(row["depth"]))
        if key not in by_cell:
            raise ValueError(f"unexpected development cell: {key}")
        identity = (key, row["graph_id"], row["query_id"])
        if identity in seen_queries:
            raise ValueError(f"duplicate development prediction: {identity}")
        seen_queries.add(identity)
        prediction = float(row["logit"]) >= 0.0
        if prediction != bool(row["prediction"]):
            raise ValueError("stored prediction does not match thresholded logit")
        graph = by_cell[key].setdefault(row["graph_id"], [])
        graph.append(prediction == bool(row["gold"]))

    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    recomputed_cells = []
    for key in keys:
        clusters = by_cell[key]
        if len(clusters) != 1200 or any(len(values) != 2 for values in clusters.values()):
            raise ValueError(f"graph-cluster coverage mismatch in {key}")
        ordered = [float(np.mean(clusters[g])) for g in sorted(clusters)]
        indices = rng.integers(0, len(ordered), size=(BOOTSTRAP_DRAWS, len(ordered)))
        lower = float(np.quantile(np.asarray(ordered)[indices].mean(axis=1), ALPHA_TAIL))
        mean = float(np.mean(ordered))
        recomputed_cells.append({"program_seed": key[0], "model_seed": key[1], "depth": key[2],
                                 "graph_clusters": len(clusters),
                                 "query_accuracy": mean, "simultaneous_95_lower_bound": lower,
                                 "qualifies": lower >= 0.99})
    expected_cells = report["development_cells"]
    for actual, expected in zip(recomputed_cells, expected_cells):
        if any(actual[field] != expected[field] for field in
               ("program_seed", "model_seed", "depth", "graph_clusters", "query_accuracy",
                "simultaneous_95_lower_bound", "qualifies")):
            raise ValueError("independent development metrics/bootstrap do not match frozen score report")

    program_rules = {}
    for p in PROGRAM_SEEDS:
        program = json.loads((data_root / f"program_{p}" / "program.json").read_text())
        program_rules[p] = {(int(r["body"][0]), int(r["body"][1])): int(r["head"])
                            for r in program["rules"]}
    probe_index = {}
    for row in probes:
        key = (int(row["program_seed"]), int(row["model_seed"]), tuple(row["body_pair"]))
        if key in probe_index:
            raise ValueError(f"duplicate rule-table probe {key}")
        probe_index[key] = row
    replayed_probes = []
    for p in PROGRAM_SEEDS:
        for m in MODEL_SEEDS:
            exact_pairs = 0
            correct_bits = 0
            for left in range(8):
                for right in range(8):
                    row = probe_index[(p, m, (left, right))]
                    pred = [int(float(x) >= 0.0) for x in row["logits"]]
                    if pred != row["prediction_vector"]:
                        raise ValueError("stored probe vector does not match its logits")
                    expected_head = program_rules[p].get((left, right))
                    target = [int(expected_head == h) for h in (4, 5, 6, 7)]
                    exact_pairs += int(pred == target)
                    correct_bits += sum(a == b for a, b in zip(pred, target))
            source = next(x for x in report["probe_cells"]
                          if x["program_seed"] == p and x["model_seed"] == m)
            result = {"program_seed": p, "model_seed": m, "exact_pair_vectors": exact_pairs,
                      "correct_head_labels": correct_bits, "pairs": 64, "head_labels": 256,
                      "exact_table_recovery": exact_pairs == 64}
            if (result["exact_pair_vectors"] != source["exact_pair_vectors"]
                    or result["correct_head_labels"] != source["correct_head_labels"]):
                raise ValueError("independent probe metrics do not match score report")
            replayed_probes.append(result)
    all_dev = all(x["qualifies"] for x in recomputed_cells)
    all_tables = all(x["exact_table_recovery"] for x in replayed_probes)
    expected_status = "PASS_ADEQUACY" if all_dev and all_tables else "FAIL_ADEQUACY"
    if report["status"] != expected_status:
        raise ValueError("overall screen status does not follow preregistered gates")
    return {"status": "PASS_INDEPENDENT_REPLAY", "screen_status": expected_status,
            "development_rows": len(dev), "development_cells_recomputed": len(recomputed_cells),
            "development_cells_passed": sum(x["qualifies"] for x in recomputed_cells),
            "probe_rows": len(probes), "probe_tables_replayed": replayed_probes,
            "all_probe_tables_recovered": all_tables}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("score_dir")
    parser.add_argument("--data", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    result = replay(Path(args.score_dir), Path(args.data))
    Path(args.report).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "screen_status": result["screen_status"],
                      "development_cells_passed": result["development_cells_passed"],
                      "exact_probe_tables": sum(x["exact_table_recovery"]
                                                 for x in result["probe_tables_replayed"])}, sort_keys=True))


if __name__ == "__main__":
    main()
