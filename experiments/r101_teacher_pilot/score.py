"""Score frozen development teachers and the registered table-identification probes."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch

from experiments.r101_teacher_pilot.common import (
    DERIVED_RELATIONS, MODEL_SEEDS, PROGRAM_SEEDS, read_jsonl, sha256_file,
)
from experiments.r101_teacher_pilot.model import QueryRelationalTeacher, predict_clusters

BOOTSTRAP_DRAWS = 20_000
BOOTSTRAP_SEED = 101901
CELL_COUNT = 36
ALPHA_TAIL = 0.05 / CELL_COUNT


def load_model(path):
    model = QueryRelationalTeacher()
    state = torch.load(path, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model


def load_targets(directory: Path, split: str):
    targets = {row["graph_id"]: row["targets"]
               for row in read_jsonl(directory / f"{split}_targets.jsonl")}
    depths = {row["graph_id"]: row["audit_depths"]
              for row in read_jsonl(directory / f"{split}_proof_depth_audit.jsonl")}
    return targets, depths


def build_probe_rows():
    result = []
    for left in range(8):
        for right in range(8):
            result.append({
                "graph_id": f"probe_{left}_{right}", "nodes": 3,
                "edges": [[0, left, 1], [1, right, 2]],
                "queries": [{"query_id": f"q{head}", "source": 0,
                             "relation": head, "target": 2}
                            for head in DERIVED_RELATIONS],
            })
    return result


def expected_probe(program, left, right):
    for rule in program["rules"]:
        if tuple(map(int, rule["body"])) == (left, right):
            return int(rule["head"])
    return None


def bootstrap_lower(cluster_correct, rng):
    values = np.asarray(cluster_correct, dtype=np.float64)
    if len(values) != 1200:
        raise ValueError("expected 1,200 independent development graph clusters per cell")
    draw_indices = rng.integers(0, len(values), size=(BOOTSTRAP_DRAWS, len(values)))
    means = values[draw_indices].mean(axis=1)
    return float(np.quantile(means, ALPHA_TAIL))


def score(data_root: Path, models_root: Path, out_dir: Path, full_audit_path: Path):
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"refusing to overwrite score directory: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    audit = json.loads(full_audit_path.read_text())
    if audit.get("status") != "PASS" or audit.get("errors"):
        raise RuntimeError("independent full label/depth audit must PASS before scoring")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    dev_prediction_rows = []
    probe_prediction_rows = []
    cell_results = []
    probe_results = []
    for program_seed in PROGRAM_SEEDS:
        data_dir = data_root / f"program_{program_seed}"
        program = json.loads((data_dir / "program.json").read_text())
        rules = {(int(x["body"][0]), int(x["body"][1])): int(x["head"])
                 for x in program["rules"]}
        dev_rows = list(read_jsonl(data_dir / "development_requests.jsonl"))
        targets, depths = load_targets(data_dir, "development")
        probes = build_probe_rows()
        for model_seed in MODEL_SEEDS:
            model_path = models_root / f"program_{program_seed}" / f"model_seed_{model_seed}.pt"
            model = load_model(model_path)
            logits_by_graph = predict_clusters(model, dev_rows, batch_size=8)
            correct_by_depth = {d: [] for d in (1, 2, 3, 4)}
            for row in dev_rows:
                tmap = {x["query_id"]: bool(x["answer"]) for x in targets[row["graph_id"]]}
                dmap = {x["query_id"]: x["shortest_depth"] for x in depths[row["graph_id"]]}
                logits = logits_by_graph[row["graph_id"]]
                for query, value in zip(row["queries"], logits):
                    answer = bool(value >= 0.0)
                    gold = tmap[query["query_id"]]
                    depth = int(dmap[query["query_id"]]) if gold else int(query["relation"]) - 3
                    dev_prediction_rows.append({"program_seed": program_seed,
                                                "model_seed": model_seed,
                                                "graph_id": row["graph_id"],
                                                "query_id": query["query_id"],
                                                "logit": float(value), "prediction": answer,
                                                "gold": gold, "depth": depth})
                    correct_by_depth[depth].append((row["graph_id"], answer == gold))
            for depth in (1, 2, 3, 4):
                grouped = {}
                for graph_id, correct in correct_by_depth[depth]:
                    grouped.setdefault(graph_id, []).append(correct)
                cluster_scores = [float(np.mean(grouped[gid])) for gid in sorted(grouped)]
                lower = bootstrap_lower(cluster_scores, rng)
                mean_accuracy = float(np.mean(cluster_scores))
                cell_results.append({"program_seed": program_seed, "model_seed": model_seed,
                                     "depth": depth, "graph_clusters": len(cluster_scores),
                                     "query_accuracy": mean_accuracy,
                                     "simultaneous_95_lower_bound": lower,
                                     "qualifies": lower >= 0.99})

            raw_logits = predict_clusters(model, probes, batch_size=8)
            mismatches = []
            correct = 0
            correct_bits = 0
            for left in range(8):
                for right in range(8):
                    row = raw_logits[f"probe_{left}_{right}"]
                    prediction = [int(float(value) >= 0.0) for value in row]
                    predicted_heads = [head for head, bit in zip(DERIVED_RELATIONS, prediction) if bit]
                    expected_head = rules.get((left, right))
                    expected_vector = [int(head == expected_head) for head in DERIVED_RELATIONS]
                    is_correct = prediction == expected_vector
                    correct += int(is_correct)
                    correct_bits += sum(a == b for a, b in zip(prediction, expected_vector))
                    probe_row = {"program_seed": program_seed, "model_seed": model_seed,
                                 "body_pair": [left, right], "logits": [float(x) for x in row],
                                 "prediction_vector": prediction}
                    probe_prediction_rows.append(probe_row)
                    if not is_correct:
                        mismatches.append({"body_pair": [left, right],
                                           "expected_vector": expected_vector,
                                           "prediction_vector": prediction,
                                           "logits": [float(x) for x in row]})
            probe_results.append({"program_seed": program_seed, "model_seed": model_seed,
                                  "pairs": 64, "head_labels": 256, "correct_head_labels": correct_bits,
                                  "exact_pair_vectors": correct,
                                  "exact_table_recovery": correct == 64,
                                  "mismatches": mismatches})

    dev_path = out_dir / "development_predictions.jsonl"
    probe_path = out_dir / "probe_predictions.jsonl"
    dev_path.write_text("".join(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"
                           for row in dev_prediction_rows))
    probe_path.write_text("".join(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"
                             for row in probe_prediction_rows))
    all_cells = len(cell_results) == 36 and all(row["qualifies"] for row in cell_results)
    all_probes = len(probe_results) == 9 and all(row["exact_table_recovery"] for row in probe_results)
    result = {
        "study_id": "R101_TEACHER_DEPTH_PILOT_001",
        "status": "PASS_ADEQUACY" if all_cells and all_probes else "FAIL_ADEQUACY",
        "independent_label_audit_sha256": sha256_file(full_audit_path),
        "bootstrap_draws": BOOTSTRAP_DRAWS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "simultaneous_alpha_tail": ALPHA_TAIL,
        "development_predictions_path": dev_path.name,
        "development_predictions_sha256": sha256_file(dev_path),
        "probe_predictions_path": probe_path.name,
        "probe_predictions_sha256": sha256_file(probe_path),
        "development_cells": cell_results,
        "probe_cells": probe_results,
        "all_development_cells_qualify": all_cells,
        "all_probe_tables_recovered": all_probes,
    }
    report_path = out_dir / "development_screen.json"
    report_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "cells_passing": sum(x["qualifies"] for x in cell_results),
                      "probe_tables_passing": sum(x["exact_table_recovery"] for x in probe_results)}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--independent-audit", required=True)
    args = parser.parse_args()
    score(Path(args.data), Path(args.models), Path(args.out), Path(args.independent_audit))


if __name__ == "__main__":
    main()
