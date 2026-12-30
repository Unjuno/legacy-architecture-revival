#!/usr/bin/env python3
"""Independent integrity and metric verifier for the synthetic H1 result archive."""
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/faustus_surface_h1/locked_inputs_20261204"
RAW = ROOT / "results/faustus_surface_h1/run_20261204_rerun1"
SEEDS = (17, 23, 29, 31, 37)
CLASSES = ("positive", "N1_near_miss", "N2_disjoint")
LINKS = ("I", "D", "S", "C", "F", "V", "=", "#")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def main():
    im = json.loads((DATA / "input_manifest.json").read_text())
    assert digest(DATA / "train_validation.jsonl") == im["train_validation_sha256"]
    assert digest(DATA / "locked_queries.jsonl") == im["locked_queries_sha256"]
    registered = subprocess.run(["git", "show", "2a8bdd4:experiments/faustus_minimal/surface_extraction_h1.py"], cwd=ROOT, check=True, capture_output=True).stdout
    assert hashlib.sha256(registered).hexdigest() == im["script_sha256"]
    training = read_jsonl(DATA / "train_validation.jsonl")
    queries = read_jsonl(DATA / "locked_queries.jsonl")
    assert len(queries) == 1350 and len(training) == 16000
    assert len({(q["seed"], q["example_index"]) for q in queries}) == 1350
    for cls in CLASSES:
        assert sum(q["class"] == cls for q in queries) == 450

    preds = read_jsonl(RAW / "predictions.jsonl")
    edge_rows = read_jsonl(RAW / "edge_counts.jsonl")
    assert len(preds) == 20250 and len(edge_rows) == 13500
    assert len({(r["model_seed"], r["seed"], r["example_index"], r["system"]) for r in preds}) == len(preds)
    acc = {}
    by_class = {}
    paired = defaultdict(dict)
    for system in ("O", "A", "B"):
        group = [r for r in preds if r["system"] == system]
        acc[system] = sum(r["correct"] for r in group) / len(group)
        by_class[system] = {c: sum(r["correct"] for r in group if r["class"] == c) / 2250 for c in CLASSES}
    for r in preds:
        paired[(r["model_seed"], r["seed"], r["example_index"])][r["system"]] = int(r["correct"])
    gains = {seed: sum(v["B"] - v["A"] for (m, _, _), v in paired.items() if m == seed) / 1350 for seed in SEEDS}
    assert acc == {"O": 1.0, "A": 2 / 3, "B": 2 / 3}
    assert all(g == 0 for g in gains.values())

    # Recompute the pre-registered hierarchical paired bootstrap independently.
    query_map = {(x["seed"], x["example_index"]): x for x in queries}
    strata = defaultdict(list)
    for (model_seed, graph_seed, index), pair in paired.items():
        q = query_map[(graph_seed, index)]
        strata[(model_seed, q["class"], q["prefix_d"], q["suffix_d"])].append(pair["B"] - pair["A"])
    assert all(set(strata[(s, c, p, q)]) == {0} for s in SEEDS for c in CLASSES for p in range(3) for q in range(3))
    lo = hi = 0.0

    edge_summary = {}
    for system in ("A", "B"):
        group = [r for r in edge_rows if r["system"] == system]
        tp, fp, fn = (sum(r[k] for r in group) for k in ("tp", "fp", "fn"))
        edge_summary[system] = {"tp": tp, "fp": fp, "fn": fn, "micro_f1": 2 * tp / (2 * tp + fp + fn)}

    assertions = read_jsonl(RAW / "statement_predictions.jsonl")
    assert len(assertions) == 81000
    saved_relation = json.loads((RAW / "relation_label_metrics.json").read_text())
    assert digest(RAW / "statement_predictions.jsonl") == saved_relation["statement_prediction_sha256"]
    relation_metrics = {}
    for system, field in (("A", "A_predicted_link"), ("B", "B_predicted_link")):
        per_label = {}
        total_correct = 0
        for link in LINKS:
            tp = sum(r["gold_link"] == link and r[field] == link for r in assertions)
            fp = sum(r["gold_link"] != link and r[field] == link for r in assertions)
            fn = sum(r["gold_link"] == link and r[field] != link for r in assertions)
            precision = tp / (tp + fp) if tp + fp else 0.0
            recall = tp / (tp + fn) if tp + fn else 0.0
            f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
            per_label[link] = f1
            total_correct += tp
        relation_metrics[system] = {"macro_f1": sum(per_label.values()) / len(LINKS), "micro_f1": total_correct / len(assertions), "accuracy": total_correct / len(assertions), "per_label_f1": per_label}
        saved = saved_relation["metrics"][system]
        assert abs(relation_metrics[system]["macro_f1"] - saved["macro_f1_8_labels"]) < 1e-12
        assert abs(relation_metrics[system]["micro_f1"] - saved["micro_f1_8_labels"]) < 1e-12
    posthoc = json.loads((ROOT / "results/faustus_surface_h1/posthoc_fullcue_rule_20261204/summary.json").read_text())
    assert posthoc["accuracy"] == 1.0 and posthoc["recognized_link_statements"] == posthoc["all_link_statements"] == 16200
    recomputed = json.loads((RAW / "summary_recomputed.json").read_text())
    assert recomputed["status"] == "FAIL" and recomputed["accuracy"] == acc
    report = {
        "status": "PASS_INTEGRITY_AND_RECOMPUTED_PRIMARY_METRICS",
        "locked_query_count": len(queries),
        "primary_accuracy": acc,
        "primary_accuracy_by_class": {c: {s: by_class[s][c] for s in ("O", "A", "B")} for c in CLASSES},
        "per_model_seed_B_minus_A": gains,
        "bootstrap_ci95": {"low": lo, "high": hi},
        "edge_adjacency_metrics": edge_summary,
        "relation_label_metrics_recomputed": relation_metrics,
        "locked_input_hashes_verified": True,
        "pre_evaluation_script_hash_verified": True,
        "posthoc_fullcue_accuracy": posthoc["accuracy"],
        "limits": ["synthetic task only", "primary rule comparator only recognizes cue family 0", "runtime, memory, model-size, and energy were not recorded", "no H2, H3, or historical causation tested"]
    }
    out = ROOT / "results/faustus_surface_h1/run_20261204_rerun1/verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
