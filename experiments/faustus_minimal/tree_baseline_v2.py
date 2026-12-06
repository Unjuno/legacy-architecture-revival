#!/usr/bin/env python3
"""Exploratory shallow-tree baseline on archived R1 graph records."""
import argparse
import hashlib
import json
import platform
import random
import statistics
from collections import Counter, defaultdict, deque
from pathlib import Path

import numpy as np
import sklearn
from sklearn.tree import DecisionTreeClassifier

try:
    from .marker_states import propagate_with_stats, propose_collisions
except ImportError:
    from marker_states import propagate_with_stats, propose_collisions


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "results/faustus_representation_pilot/relation_task_v2_20261203/metrics.json"
INPUT_SHA256 = "b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10"
PROTOCOL_COMMIT = "b6cebcc6cf1672380eb98959e6287dc3c6dc49920"
SEEDS = (111, 222, 333)
BOOTSTRAP_SEED = 314159
BOOTSTRAP_REPLICATES = 10_000
LINKS = ("I", "D", "S", "C", "F", "V")
DIRECTED_LINKS = tuple((link, inverse) for link in LINKS for inverse in (False, True))


def feature_names():
    names = ["left_target_reachable", "right_target_reachable", "left_shortest_distance", "right_shortest_distance", "shared_reachable_vertex_count", "target_in_shared_reachable"]
    for side in ("left", "right"):
        names.extend(f"{side}_shortest_path_{link}_{'INV' if inverse else 'FWD'}_count" for link, inverse in DIRECTED_LINKS)
    for direction in ("incoming", "outgoing"):
        names.extend(f"target_{direction}_{link}_{'INV' if inverse else 'FWD'}_count" for link, inverse in DIRECTED_LINKS)
    assert len(names) == 54
    return names


def build_graph(raw_edges):
    adjacency = defaultdict(list)
    incident_in = Counter()
    incident_out = Counter()
    nodes = set()
    for source, link, inverse, target in raw_edges:
        adjacency[source].append((link, inverse, target))
        incident_out[(source, link, inverse)] += 1
        incident_in[(target, link, inverse)] += 1
        nodes.update((source, target))
    for node in adjacency:
        adjacency[node].sort()
    return dict(adjacency), incident_in, incident_out, nodes


def untyped_bfs(adjacency, origin):
    queue = deque((origin,))
    predecessor = {origin: None}
    edge_attempts = 0
    expansions = 0
    while queue:
        node = queue.popleft()
        expansions += 1
        for link, inverse, target in adjacency.get(node, ()):
            edge_attempts += 1
            if target not in predecessor:
                predecessor[target] = (node, link, inverse)
                queue.append(target)
    return predecessor, {"vertex_expansions": expansions, "edge_attempts": edge_attempts}


def shortest_path_signature(predecessor, origin, target):
    if target not in predecessor:
        return -1, Counter()
    path = []
    node = target
    while node != origin:
        prev, link, inverse = predecessor[node]
        path.append((link, inverse))
        node = prev
    path.reverse()
    return len(path), Counter(path)


def extract_features(row):
    adjacency, incoming, outgoing, nodes = build_graph(row["graph_edges"])
    left, right = row["origins"].values()
    pred_left, cost_left = untyped_bfs(adjacency, left)
    pred_right, cost_right = untyped_bfs(adjacency, right)
    target = row["target"]
    left_dist, left_sig = shortest_path_signature(pred_left, left, target)
    right_dist, right_sig = shortest_path_signature(pred_right, right, target)
    shared = set(pred_left) & set(pred_right)
    vector = [
        int(target in pred_left),
        int(target in pred_right),
        left_dist,
        right_dist,
        len(shared),
        int(target in shared),
    ]
    for signature in (left_sig, right_sig):
        vector.extend(signature[(link, inverse)] for link, inverse in DIRECTED_LINKS)
    for direction_counts in (incoming, outgoing):
        vector.extend(direction_counts[(target, link, inverse)] if direction_counts is incoming else direction_counts[(target, link, inverse)] for link, inverse in DIRECTED_LINKS)
    # The same tuple keys are used by incoming/outgoing counters; each counter
    # is indexed by the target vertex, direction-independent edge label.
    return vector, {
        "bfs_vertex_expansions": cost_left["vertex_expansions"] + cost_right["vertex_expansions"],
        "bfs_edge_attempts": cost_left["edge_attempts"] + cost_right["edge_attempts"],
        "incident_edge_scans": len(row["graph_edges"]),
        "serialized_feature_vector_bytes": len(json.dumps(vector).encode()),
    }


def marker_prediction(row):
    graph, _, _, _ = build_graph(row["graph_edges"])
    accepted, stats = propagate_with_stats(graph, row["origins"])
    candidates = propose_collisions(accepted)
    predicted = any(item["suggestion_class"] == "Double Elaboration" and item["concept"] == row["target"] for item in candidates)
    return predicted, stats


def export_tree(model, names):
    tree = model.tree_
    values = tree.value.tolist()
    return {
        "classes": [int(x) for x in model.classes_],
        "node_count": int(tree.node_count),
        "max_depth": int(tree.max_depth),
        "feature_names": names,
        "children_left": tree.children_left.tolist(),
        "children_right": tree.children_right.tolist(),
        "feature_index": tree.feature.tolist(),
        "threshold": tree.threshold.tolist(),
        "value": values,
        "feature_importances": model.feature_importances_.tolist(),
    }


def bootstrap_difference(rows, model_key):
    strata = defaultdict(list)
    for row in rows:
        key = (row["heldout_seed"], row["source_system"], row["class"], row["prefix_d"], row["suffix_d"])
        marker_correct = int(row["marker_prediction"] == row["gold"])
        model_correct = int(row[model_key] == row["gold"])
        strata[key].append(marker_correct - model_correct)
    if len(strata) != 162 or any(len(values) != 10 for values in strata.values()):
        raise AssertionError("unexpected seed/system/class/path-shape test strata")
    per_seed = {
        str(seed): statistics.mean(value for key, vals in strata.items() if key[0] == seed for value in vals)
        for seed in SEEDS
    }
    point = statistics.mean(statistics.mean(values) for values in strata.values())
    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    keys = sorted(strata)
    for _ in range(BOOTSTRAP_REPLICATES):
        boot.append(statistics.mean(
            statistics.mean(rng.choice(strata[key]) for _ in strata[key])
            for key in keys
        ))
    boot.sort()
    return {
        "marker_minus_model_accuracy": point,
        "ci95_low": boot[249],
        "ci95_high": boot[9749],
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "resampling": "paired examples within heldout_seed x source_system x class x prefix_D x suffix_D; equal-weight stratum mean",
        "per_seed_gain": per_seed,
    }


def run(input_path, outdir):
    raw = input_path.read_bytes()
    input_hash = hashlib.sha256(raw).hexdigest()
    if input_hash != INPUT_SHA256:
        raise ValueError(f"unexpected input SHA-256 {input_hash}")
    source_rows = json.loads(raw)
    names = feature_names()
    all_features = []
    feature_costs = []
    marker_rows = []
    for row in source_rows:
        vector, costs = extract_features(row)
        marker_pred, marker_stats = marker_prediction(row)
        if marker_pred != row["predicted"]:
            raise AssertionError(f"recomputed marker prediction differs at {row['seed']}/{row['example_index']}/{row['system']}")
        all_features.append(vector)
        feature_costs.append(costs)
        marker_rows.append({"prediction": marker_pred, "stats": marker_stats})

    X = np.asarray(all_features, dtype=float)
    y = np.asarray([int(row["gold"]) for row in source_rows], dtype=int)
    seed_values = np.asarray([row["seed"] for row in source_rows], dtype=int)
    model_predictions = {"stump": [None] * len(source_rows), "tree": [None] * len(source_rows)}
    model_work = {"stump": [None] * len(source_rows), "tree": [None] * len(source_rows)}
    model_records = []
    heldout_rows = []

    for heldout_seed in SEEDS:
        train_idx = np.where(seed_values != heldout_seed)[0]
        test_idx = np.where(seed_values == heldout_seed)[0]
        if len(train_idx) != 1080 or len(test_idx) != 540:
            raise AssertionError("unexpected seed-fold sizes")
        fold_models = {}
        for key, depth in (("stump", 1), ("tree", 3)):
            model = DecisionTreeClassifier(
                max_depth=depth,
                min_samples_leaf=5,
                criterion="gini",
                class_weight=None,
                random_state=20261203,
            )
            model.fit(X[train_idx], y[train_idx])
            preds = model.predict(X[test_idx]).astype(int)
            paths = model.decision_path(X[test_idx])
            decision_nodes = (np.diff(paths.indptr) - 1).astype(int)
            for j, idx in enumerate(test_idx):
                model_predictions[key][idx] = int(preds[j])
                model_work[key][idx] = int(decision_nodes[j])
            fold_models[key] = model
        model_records.append({
            "heldout_seed": heldout_seed,
            "train_records": int(len(train_idx)),
            "test_records": int(len(test_idx)),
            "models": {key: export_tree(model, names) for key, model in fold_models.items()},
        })
        for idx in test_idx:
            source = source_rows[int(idx)]
            row = {
                "heldout_seed": heldout_seed,
                "source_seed": source["seed"],
                "example_index": source["example_index"],
                "source_system": source["system"],
                "class": source["class"],
                "prefix_d": source["prefix_d"],
                "suffix_d": source["suffix_d"],
                "gold": int(y[idx]),
                "marker_prediction": int(marker_rows[idx]["prediction"]),
                "stump_prediction": model_predictions["stump"][idx],
                "tree_prediction": model_predictions["tree"][idx],
                "feature_names": names,
                "features": all_features[idx],
                "feature_costs": feature_costs[idx],
                "marker_work": marker_rows[idx]["stats"],
                "stump_decision_nodes": model_work["stump"][idx],
                "tree_decision_nodes": model_work["tree"][idx],
            }
            heldout_rows.append(row)

    outdir.mkdir(parents=True, exist_ok=False)
    (outdir / "predictions.json").write_text(json.dumps(heldout_rows, indent=2) + "\n")
    (outdir / "models.json").write_text(json.dumps(model_records, indent=2) + "\n")
    summary = summarize(heldout_rows)
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {
        "status": "EXPLORATORY_H3_SYNTHETIC_SECONDARY_ANALYSIS",
        "protocol": "research/R1_TREE_BASELINE_PLAN.md",
        "protocol_commit": PROTOCOL_COMMIT,
        "input_path": str(input_path.relative_to(ROOT)) if input_path.is_relative_to(ROOT) else str(input_path),
        "input_sha256": input_hash,
        "input_records": len(source_rows),
        "out_of_fold_predictions_per_system": len(heldout_rows),
        "folds": [{"heldout_seed": seed, "train_records": 1080, "test_records": 540} for seed in SEEDS],
        "feature_count": len(names),
        "feature_names": names,
        "tree_parameters": {"criterion": "gini", "max_depth": [1, 3], "min_samples_leaf": 5, "class_weight": None, "random_state": 20261203},
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scikit_learn": sklearn.__version__,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "experiment_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "timings_measured": False,
        "limits": ["secondary analysis of previously inspected synthetic data", "no unseen path-shape test", "non-neural shallow trees only", "operation counts have different units from marker state counts", "no latency, memory, throughput, energy, real-data or H2 test"],
    }
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def summarize(rows):
    systems = ("marker_prediction", "stump_prediction", "tree_prediction")
    accuracy = {}
    for system in systems:
        accuracy[system] = sum(row[system] == row["gold"] for row in rows) / len(rows)
    by_quality_class = {}
    for quality in ("oracle", "degraded"):
        by_quality_class[quality] = {}
        for cls in ("positive", "N1_near_miss", "N2_disjoint"):
            subset = [row for row in rows if row["source_system"] == quality and row["class"] == cls]
            by_quality_class[quality][cls] = {
                system: sum(row[system] == row["gold"] for row in subset) / len(subset)
                for system in systems
            }
    per_seed = {}
    for seed in SEEDS:
        subset = [row for row in rows if row["heldout_seed"] == seed]
        per_seed[str(seed)] = {system: sum(row[system] == row["gold"] for row in subset) / len(subset) for system in systems}
    comparisons = {}
    for model in ("tree_prediction", "stump_prediction"):
        comparisons[model] = bootstrap_difference(rows, model)
    operations = {
        key: {
            "feature_extraction_bfs_edge_attempts": {
                "sum": sum(row["feature_costs"]["bfs_edge_attempts"] for row in rows),
                "mean": statistics.mean(row["feature_costs"]["bfs_edge_attempts"] for row in rows),
            },
            "feature_extraction_incident_edge_scans": {
                "sum": sum(row["feature_costs"]["incident_edge_scans"] for row in rows),
                "mean": statistics.mean(row["feature_costs"]["incident_edge_scans"] for row in rows),
            },
            "decision_nodes_evaluated": {
                "sum": sum(row[f"{key}_decision_nodes"] for row in rows),
                "mean": statistics.mean(row[f"{key}_decision_nodes"] for row in rows),
                "median": statistics.median(row[f"{key}_decision_nodes"] for row in rows),
            },
        }
        for key in ("stump", "tree")
    }
    marker_ops = {
        "state_expansions": {"sum": sum(row["marker_work"]["state_expansions"] for row in rows), "mean": statistics.mean(row["marker_work"]["state_expansions"] for row in rows)},
        "edge_transition_attempts": {"sum": sum(row["marker_work"]["edge_transition_attempts"] for row in rows), "mean": statistics.mean(row["marker_work"]["edge_transition_attempts"] for row in rows)},
    }
    return {
        "n_out_of_fold_examples": len(rows),
        "overall_accuracy": accuracy,
        "accuracy_by_graph_quality_and_class": by_quality_class,
        "accuracy_by_heldout_seed": per_seed,
        "marker_minus_model_bootstrap": comparisons,
        "operation_counts": {"feature_models": operations, "marker": marker_ops},
        "h3_synthetic_depth3_status": (
            "PASS" if comparisons["tree_prediction"]["ci95_low"] > 0 and all(v > 0 for v in comparisons["tree_prediction"]["per_seed_gain"].values())
            else "FAIL" if comparisons["tree_prediction"]["ci95_high"] <= 0
            else "UNCERTAIN"
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run(args.input.resolve(), Path(args.out).resolve())


if __name__ == "__main__":
    main()
