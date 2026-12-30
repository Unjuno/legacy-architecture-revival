#!/usr/bin/env python3
"""Post-hoc R104 failure attribution from frozen development rows/predictions.

This is descriptive only. It does not fit/select models, change thresholds,
read confirmation, or estimate causal effects.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYSTEM_SEEDS = {"A": ("deterministic",), "F": ("17", "29", "43"),
                "B_mean": ("17", "29", "43"), "B_pair": ("17", "29", "43")}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def mention_order(fact: dict) -> tuple[str, str]:
    source, target, text = fact["source"], fact["target"], fact["text"]
    source_at, target_at = text.find(source), text.find(target)
    if source_at < 0 or target_at < 0 or source_at == target_at:
        raise ValueError(f"cannot recover distinct mention order for {fact['fact_id']}")
    return (source, target) if source_at < target_at else (target, source)


def to_edge(fact: dict, relation: str | None, source_first: bool | None):
    if relation is None or source_first is None:
        return None
    first, second = mention_order(fact)
    source, target = (first, second) if source_first else (second, first)
    return relation, source, target


def execute_one_step(edges: list[tuple[str, str, str]], query: dict, rule: dict) -> bool:
    """Direct nested-loop oracle for the registered single rule application."""
    relation, source, target = query["predicate"], query["source"], query["target"]
    if relation != rule["head"]:
        return False
    left = [(u, v) for r, u, v in edges if r == rule["body1"]]
    right = [(u, v) for r, u, v in edges if r == rule["body2"]]
    return any(u == source and z == target and y == v
               for u, y in left for v, z in right)


def summarize_counts(counter: dict) -> dict:
    result = {}
    for key, pair in sorted(counter.items(), key=lambda kv: str(kv[0])):
        n, correct = pair
        result[str(key)] = {"n": n, "correct": correct,
                            "accuracy": correct / n if n else None}
    return result


def analyze(dev: list[dict], predictions: list[dict]) -> dict:
    pred_by_id = {row["cluster_id"]: row for row in predictions}
    if len(pred_by_id) != len(predictions) or len(dev) != len(predictions):
        raise ValueError("cluster IDs must be unique and row counts must match")
    if {row["cluster_id"] for row in dev} != set(pred_by_id):
        raise ValueError("development/prediction cluster IDs differ")

    output = {"status": "EXPLORATORY_POST_SCREEN_FAILURE_ATTRIBUTION",
              "confirmation_read": False, "thresholds_changed": False,
              "rows": len(dev), "systems": {}}
    for system, seeds in SYSTEM_SEEDS.items():
        output["systems"][system] = {}
        for seed in seeds:
            counts = defaultdict(dict)
            confusions = defaultdict(int)
            pair_failures = defaultdict(int)
            counterfactual = defaultdict(lambda: [0, 0])
            recorded_executor_mismatches = 0

            def add_count(group: str, key, correct: bool) -> None:
                pair = counts[group].setdefault(key, [0, 0])
                pair[0] += 1
                pair[1] += int(correct)
            for row in dev:
                rec = pred_by_id[row["cluster_id"]]
                route = rec["systems"][system][seed]
                gold_facts = row["facts"]
                pred_facts = route["facts"]
                if len(gold_facts) != len(pred_facts):
                    raise ValueError(f"fact count mismatch: {row['cluster_id']}/{system}/{seed}")

                predicted_edges = []
                relation_fixed_edges = []
                direction_fixed_edges = []
                for gold, pred in zip(gold_facts, pred_facts):
                    gold_order = mention_order(gold)
                    gold_direction = gold["source"] == gold_order[0]
                    rel_ok = pred["relation"] == gold["relation"]
                    dir_ok = pred["source_first"] == gold_direction
                    edge_ok = rel_ok and dir_ok
                    key_role = (gold["role"], gold["relation"])
                    add_count("relation_by_role_gold", key_role, rel_ok)
                    add_count("direction_by_role_gold", key_role, dir_ok)
                    add_count("edge_exact_by_role_gold", gold["role"], edge_ok)
                    add_count("relation_by_gold_relation", gold["relation"], rel_ok)
                    add_count("direction_by_gold_relation", gold["relation"], dir_ok)
                    confusion = "ABSTAIN" if pred["relation"] is None else pred["relation"]
                    confusions[(gold["relation"], confusion)] += 1
                    predicted_edges.append(to_edge(gold, pred["relation"], pred["source_first"]))
                    relation_fixed_edges.append(to_edge(gold, gold["relation"], pred["source_first"]))
                    direction_fixed_edges.append(to_edge(gold, pred["relation"], gold_direction))

                predicted_edges = [edge for edge in predicted_edges if edge is not None]
                relation_fixed_edges = [edge for edge in relation_fixed_edges if edge is not None]
                direction_fixed_edges = [edge for edge in direction_fixed_edges if edge is not None]
                rule = row["rule"]
                query_results = {}
                for gold_query, recorded_answer, recorded_gold in zip(
                        row["queries"], route["answers"], rec["gold_answers"]):
                    derived = execute_one_step(predicted_edges, gold_query, rule)
                    if bool(derived) != bool(recorded_answer):
                        recorded_executor_mismatches += 1
                    label = gold_query["answer"]
                    correct = bool(derived) == bool(recorded_gold)
                    add_count("answer_by_gold_label", label, correct)
                    query_results[label] = (bool(derived), bool(recorded_gold))

                    fixed_relation_answer = execute_one_step(relation_fixed_edges, gold_query, rule)
                    fixed_direction_answer = execute_one_step(direction_fixed_edges, gold_query, rule)
                    counterfactual[(label, "predicted")][0] += 1
                    counterfactual[(label, "predicted")][1] += int(correct)
                    counterfactual[(label, "relation_corrected")][0] += 1
                    counterfactual[(label, "relation_corrected")][1] += int(bool(fixed_relation_answer) == bool(recorded_gold))
                    counterfactual[(label, "direction_corrected")][0] += 1
                    counterfactual[(label, "direction_corrected")][1] += int(bool(fixed_direction_answer) == bool(recorded_gold))

                pair_correct = all(pred == gold for pred, gold in query_results.values())
                add_count("exact_pair", "all_clusters", pair_correct)
                if not pair_correct:
                    wrong_labels = tuple(sorted(label for label, (pred, gold) in query_results.items() if pred != gold))
                    pair_failures["+".join(wrong_labels)] += 1
                for orientation in ("forward", "reverse"):
                    if row["orientation"] == orientation:
                        add_count("exact_pair_by_orientation", orientation, pair_correct)
                add_count("exact_pair_by_schema_orientation", (row["schema_index"], row["orientation"]), pair_correct)

                # Cluster-level counterfactual: replace one predicted field for
                # every fact with its gold counterpart, then rerun both queries.
                for name, edges in (("predicted", predicted_edges),
                                    ("relation_corrected", relation_fixed_edges),
                                    ("direction_corrected", direction_fixed_edges)):
                    ok = all(execute_one_step(edges, q, rule) == (q["answer"] == "TRUE") for q in row["queries"])
                    counterfactual[("pair", name)][0] += 1
                    counterfactual[("pair", name)][1] += int(ok)

            output["systems"][system][seed] = {
                "relation_accuracy_by_role_and_gold_relation": summarize_counts(counts["relation_by_role_gold"]),
                "direction_accuracy_by_role_and_gold_relation": summarize_counts(counts["direction_by_role_gold"]),
                "edge_exact_accuracy_by_role": summarize_counts(counts["edge_exact_by_role_gold"]),
                "relation_accuracy_by_gold_relation": summarize_counts(counts["relation_by_gold_relation"]),
                "direction_accuracy_by_gold_relation": summarize_counts(counts["direction_by_gold_relation"]),
                "relation_confusion_gold_to_predicted": {f"{a}->{b}": n for (a, b), n in sorted(confusions.items())},
                "answer_accuracy_by_gold_label": summarize_counts(counts["answer_by_gold_label"]),
                "exact_pair_accuracy": summarize_counts(counts["exact_pair"])["all_clusters"],
                "exact_pair_accuracy_by_orientation": summarize_counts(counts["exact_pair_by_orientation"]),
                "exact_pair_accuracy_by_schema_orientation": summarize_counts(counts["exact_pair_by_schema_orientation"]),
                "failed_pair_query_pattern_counts": dict(sorted(pair_failures.items())),
                "query_level_counterfactual_accuracy": {
                    f"{label}:{mode}": {"n": n, "correct": correct, "accuracy": correct / n if n else None}
                    for (label, mode), (n, correct) in sorted(counterfactual.items(), key=lambda item: str(item[0])) if label != "pair"},
                "pair_level_counterfactual_accuracy": {
                    mode: {"n": n, "correct": correct, "accuracy": correct / n if n else None}
                    for (label, mode), (n, correct) in sorted(counterfactual.items()) if label == "pair"},
                "recorded_executor_answer_mismatches": recorded_executor_mismatches,
            }
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dev = args.dev if args.dev.is_absolute() else ROOT / args.dev
    predictions = args.predictions if args.predictions.is_absolute() else ROOT / args.predictions
    output = args.output if args.output.is_absolute() else ROOT / args.output
    result = analyze(read_jsonl(dev), read_jsonl(predictions))
    result["input_sha256"] = {"development": sha(dev), "predictions": sha(predictions)}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "rows": result["rows"],
                      "confirmation_read": result["confirmation_read"],
                      "input_sha256": result["input_sha256"],
                      "executor_answer_mismatches": {s: {seed: d["recorded_executor_answer_mismatches"]
                         for seed, d in runs.items()} for s, runs in result["systems"].items()}}, indent=2))


if __name__ == "__main__":
    main()
