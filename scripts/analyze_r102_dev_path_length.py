#!/usr/bin/env python3
"""Descriptive R102 dev-only error breakdown by shortest accepted path length.

Post-hoc diagnostic only. It deliberately loads development inputs/targets and
frozen checkpoints only; it never reads confirmation files or chooses a model.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

import numpy as np
import torch

from experiments.faustus_r102.common import load_request, PROPERTIES
from experiments.faustus_r102.metrics import target_array, threshold_prediction
from experiments.faustus_r102.model import edge_indices, origin_tensor
from experiments.faustus_r102.route import load_model
from experiments.faustus_r102.train import DEV_SEEDS, FIT_DEV_CELLS, MODEL_SEEDS, DEPTHS
from scripts.verify_faustus_r102 import PATTERNS, normalized_input


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def accepted_distances(validated):
    """Independent regex-position BFS; return shortest edge count per accepted row."""
    _, edges, origins = validated
    graph = defaultdict(list)
    for u, label, inverse, v in edges:
        graph[u].append((label, inverse, v))
    result = {}
    for marker, origin in origins.items():
        for prop, pattern in PATTERNS.items():
            queue = deque([(origin, 0, 0)])
            best = {(origin, 0): 0}
            while queue:
                node, position, distance = queue.popleft()
                if distance != best[(node, position)]:
                    continue
                if position == len(pattern):
                    key = (marker, node, prop)
                    result[key] = min(result.get(key, distance), distance)
                    continue
                label, inverse = pattern[position]
                transitions = []
                if label == "D*":
                    transitions.append((node, position + 1, distance))
                    transitions.extend((target, position, distance + 1)
                                       for edge_label, edge_inverse, target in graph.get(node, ())
                                       if (edge_label, edge_inverse) == ("D", inverse))
                else:
                    transitions.extend((target, position + 1, distance + 1)
                                       for edge_label, edge_inverse, target in graph.get(node, ())
                                       if (edge_label, edge_inverse) == (label, inverse))
                for target, next_position, next_distance in transitions:
                    state = (target, next_position)
                    if next_distance < best.get(state, 1 << 60):
                        best[state] = next_distance
                        queue.append((target, next_position, next_distance))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--models", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    args.out.mkdir(parents=True)

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)

    graphs = []
    for seed in DEV_SEEDS:
        for n_nodes, degree in FIT_DEV_CELLS:
            stem = f"s{seed}_n{n_nodes}_d{degree}.json"
            input_path = args.data / "inputs" / "development" / stem
            target_path = args.data / "targets" / "development" / stem
            raw, validated = load_request(input_path)
            target = json.loads(target_path.read_text())
            gold = target_array(target, validated[2], validated[0])
            graph = {
                "seed": seed, "cell": [n_nodes, degree], "stem": stem,
                "input": input_path, "target": target_path, "validated": validated,
                "edges": edge_indices(validated), "origins": origin_tensor(validated),
                "gold": gold, "distance": accepted_distances(validated),
                "input_sha256": sha(input_path), "target_sha256": sha(target_path),
            }
            # Independently reconstructed positive set must agree with the stored dev target.
            expected = {(m, n, p) for m, n, p in graph["distance"]}
            actual = {(m, n, p) for m, n, p in target.get("accepted", [])}
            if expected != actual:
                raise ValueError(f"regex-distance target mismatch: {stem}; {len(expected ^ actual)} rows")
            graphs.append(graph)

    counters = {str(depth): {"length": Counter(), "property_length": Counter(),
                             "false_positive": Counter(), "property_fp": Counter()}
                for depth in DEPTHS}
    model_rows = []
    for seed in MODEL_SEEDS:
        record = json.loads((args.models / "development_screen.json").read_text())
        model_rec = next(x for x in record["training_models"] if x["model_seed"] == seed)
        checkpoint = args.models / model_rec["checkpoint"]
        if sha(checkpoint) != model_rec["checkpoint_sha256"]:
            raise ValueError(f"checkpoint hash mismatch: {checkpoint}")
        model = load_model(checkpoint)
        model_rows.append({"model_seed": seed, "checkpoint": str(checkpoint),
                           "checkpoint_sha256": sha(checkpoint)})
        for graph in graphs:
            n_nodes = graph["validated"][0]
            for depth in DEPTHS:
                with torch.inference_mode():
                    probs = model(n_nodes, graph["origins"], graph["edges"], depth).sigmoid().cpu().numpy()
                threshold = model_rec["thresholds"][str(depth)]
                predicted = threshold_prediction(probs, threshold)
                pred_rows = set()
                marker_names = list(graph["validated"][2])
                for mi, node, pi in np.argwhere(predicted):
                    pred_rows.add((marker_names[int(mi)], int(node), PROPERTIES[int(pi)]))
                truth = set(graph["distance"])
                c = counters[str(depth)]
                for row, distance in graph["distance"].items():
                    bucket = str(distance) if distance <= 8 else "9+"
                    c["length"][(bucket, "tp" if row in pred_rows else "fn")] += 1
                    c["property_length"][(row[2], bucket, "tp" if row in pred_rows else "fn")] += 1
                for row in pred_rows - truth:
                    c["false_positive"][row[2]] += 1
                    c["property_fp"][row[2]] += 1

    report = {"status": "COMPLETED_DESCRIPTIVE_DEV_ONLY_DIAGNOSTIC",
              "selection_or_gate_changed": False,
              "confirmation_files_opened": False,
              "interpretation": "Post-hoc development-only description; thresholds were calibrated on this same split. No inferential or confirmatory claim.",
              "inputs": [{"stem": x["stem"], "input_sha256": x["input_sha256"],
                          "target_sha256": x["target_sha256"]} for x in graphs],
              "model_checkpoints": model_rows,
              "model_seeds": list(MODEL_SEEDS), "depths": list(DEPTHS),
              "distance_definition": "minimum number of traversed edges in independent regex-position BFS to accept (marker,node,property); D* epsilon transition costs zero; D traversal costs one",
              "results": {}}
    for depth in DEPTHS:
        c = counters[str(depth)]
        lengths = sorted({k[0] for k in c["length"]}, key=lambda x: (x == "9+", int(x.rstrip("+"))))
        report["results"][str(depth)] = {
            "positive_recall_by_minimum_path_length": [
                {"length": bucket,
                 "true_positive": c["length"][(bucket, "tp")],
                 "false_negative": c["length"][(bucket, "fn")],
                 "recall": c["length"][(bucket, "tp")] /
                           max(1, c["length"][(bucket, "tp")] + c["length"][(bucket, "fn")])}
                for bucket in lengths],
            "positive_recall_by_property_and_length": [
                {"property": prop, "length": bucket,
                 "true_positive": c["property_length"][(prop, bucket, "tp")],
                 "false_negative": c["property_length"][(prop, bucket, "fn")],
                 "recall": c["property_length"][(prop, bucket, "tp")] /
                           max(1, c["property_length"][(prop, bucket, "tp")] + c["property_length"][(prop, bucket, "fn")])}
                for prop in PROPERTIES for bucket in lengths
                if c["property_length"][(prop, bucket, "tp")] + c["property_length"][(prop, bucket, "fn")] > 0],
            "false_positive_count_by_property": {p: c["false_positive"][p] for p in PROPERTIES},
            "total_false_positive_count": sum(c["false_positive"].values()),
        }
    report["environment"] = {"python": sys.version, "numpy": np.__version__,
                             "torch": torch.__version__, "platform": platform.platform(),
                             "torch_threads": torch.get_num_threads()}
    report["source_sha256"] = sha(Path(__file__))
    (args.out / "path_length_diagnostic.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "development_graphs": len(graphs),
                      "model_seeds": len(MODEL_SEEDS), "depths": list(DEPTHS),
                      "output": str(args.out / "path_length_diagnostic.json")}, indent=2))


if __name__ == "__main__":
    main()
