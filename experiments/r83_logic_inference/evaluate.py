"""Full-path R83 A/B/O evaluation runner (guarded; no evaluation data yet)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import time
from pathlib import Path

import joblib
import numpy as np
import sklearn
import torch

from .baseline_a import classify_pair
from .environment import validate_environment
from .executor import answer
from .feature_extractor import BGEOrderedSpanEncoder, MODEL_ID, MODEL_REVISION
from .review_gate import validate_review_gate
from .semantics import Rule, Theory
from .train_head import CLASSES, SEEDS


EXPECTED = {
    "development": {"start": 202000, "count": 200},
    "confirmation": {"start": 303000, "count": 400},
}
BOOTSTRAP_SEED = 20261207
BOOTSTRAP_REPLICATES = 10000
BOOTSTRAP_BATCH = 32


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def _rules_from_predictions(rows, predictions):
    rules = []
    for row, label in zip(rows, predictions):
        left, right = row["candidate_pair"]
        if label == "A_TO_B":
            rules.append(Rule((left,), right))
        elif label == "B_TO_A":
            rules.append(Rule((right,), left))
        elif label not in ("NO_EDGE", "UNPARSED"):
            raise ValueError(f"invalid predicted relation class: {label}")
    return tuple(rules)


def _answer_queries(rules, queries):
    predictions = {}
    for query in queries:
        theory = Theory(frozenset({query["start"]}), rules)
        predictions[query["query_id"]] = answer(theory, query["target"])
    return predictions


def _graph_bytes(rules):
    payload = [{"antecedents": list(rule.antecedents), "consequent": rule.consequent}
               for rule in rules]
    return len(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def predict_a(data):
    started = time.perf_counter()
    rows = data["premises"]
    predicted_labels = [classify_pair(row["text"], *row["candidate_pair"]) for row in rows]
    rules = _rules_from_predictions(rows, predicted_labels)
    query_answers = _answer_queries(rules, data["queries"])
    elapsed = time.perf_counter() - started
    return {"edge_labels": dict(zip((r["row_id"] for r in rows), predicted_labels)),
            "query_answers": query_answers, "graph_bytes": _graph_bytes(rules), "path_seconds": elapsed}


def predict_o(data, gold):
    started = time.perf_counter()
    rules = tuple(Rule((source,), target) for source, target in gold["gold_edges"])
    query_answers = _answer_queries(rules, data["queries"])
    elapsed = time.perf_counter() - started
    return {"query_answers": query_answers, "graph_bytes": _graph_bytes(rules), "path_seconds": elapsed}


def predict_b(data, head, encoder):
    """Measure the complete model route, including encoding and the same executor."""
    started = time.perf_counter()
    rows = data["premises"]
    texts = [row["text"] for row in rows]
    pairs = [tuple(row["candidate_pair"]) for row in rows]
    features = encoder.encode(texts, pairs, batch_size=32)
    feature_seconds = time.perf_counter() - started
    predicted_labels = head.predict(features).tolist()
    rules = _rules_from_predictions(rows, predicted_labels)
    query_answers = _answer_queries(rules, data["queries"])
    elapsed = time.perf_counter() - started
    return {"edge_labels": dict(zip((r["row_id"] for r in rows), predicted_labels)),
            "query_answers": query_answers, "graph_bytes": _graph_bytes(rules), "feature_seconds": feature_seconds,
            "downstream_seconds": elapsed - feature_seconds, "path_seconds": elapsed}


def metrics_for(edge_predictions, query_predictions, gold):
    confusion = {truth: {pred: 0 for pred in (*CLASSES, "UNPARSED")} for truth in CLASSES}
    for row_id, truth in gold["premise_labels"].items():
        predicted = edge_predictions.get(row_id)
        if predicted is not None:
            confusion[truth][predicted] += 1
    per_class = {}
    for label in CLASSES:
        tp = confusion[label][label]
        fp = sum(confusion[other][label] for other in CLASSES if other != label)
        fn = sum(confusion[label][other] for other in (*CLASSES, "UNPARSED") if other != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        per_class[label] = {"precision": precision, "recall": recall,
                            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0}
    n = len(gold["query_labels"])
    correct = sum(query_predictions[qid] is truth for qid, truth in gold["query_labels"].items())
    strata = {}
    for stratum in set(gold["query_strata"].values()):
        qids = [qid for qid, value in gold["query_strata"].items() if value == stratum]
        strata[stratum] = {"n": len(qids), "correct": sum(query_predictions[qid] is gold["query_labels"][qid] for qid in qids)}
    depths = {}
    for qid, depth in gold.get("query_shortest_depth", {}).items():
        entry = depths.setdefault(str(depth), {"n": 0, "correct": 0})
        entry["n"] += 1
        entry["correct"] += query_predictions[qid] == gold["query_labels"][qid]
    for entry in depths.values():
        entry["accuracy"] = entry["correct"] / entry["n"] if entry["n"] else None
    cue_metrics = {}
    for row_id, family in gold.get("premise_cue_families", {}).items():
        entry = cue_metrics.setdefault(family, {"n": 0, "correct": 0})
        entry["n"] += 1
        entry["correct"] += edge_predictions.get(row_id) == gold["premise_labels"][row_id]
    for entry in cue_metrics.values():
        entry["accuracy"] = entry["correct"] / entry["n"] if entry["n"] else None
    return {
        "edge_confusion": confusion,
        "edge_macro_f1": float(np.mean([value["f1"] for value in per_class.values()])),
        "edge_per_class": per_class,
        "query_count": n,
        "query_correct": correct,
        "query_accuracy": correct / n if n else None,
        "query_strata": strata,
        "query_by_shortest_proof_depth": depths,
        "edge_by_cue_family": cue_metrics,
    }


def _heldout_positive_accuracy(metrics):
    row = metrics["query_strata"].get("HELDOUT_DEPENDENT_POSITIVE", {"n": 0, "correct": 0})
    return row["correct"] / row["n"] if row["n"] else None


def hierarchical_bootstrap(a_correct: np.ndarray, b_correct: np.ndarray):
    """Paired bootstrap: head seeds, theory clusters, then queries within cluster."""
    seeds, theories, queries = b_correct.shape
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    effects = np.empty(BOOTSTRAP_REPLICATES, dtype=np.float64)
    for start in range(0, BOOTSTRAP_REPLICATES, BOOTSTRAP_BATCH):
        count = min(BOOTSTRAP_BATCH, BOOTSTRAP_REPLICATES - start)
        chosen_seeds = rng.integers(0, seeds, size=(count, seeds))
        chosen_theories = rng.integers(0, theories, size=(count, theories))
        query_indices = rng.integers(0, queries, size=(count, seeds, theories, queries))
        b_sample = b_correct[chosen_seeds[:, :, None, None],
                             chosen_theories[:, None, :, None], query_indices]
        a_sample = a_correct[chosen_theories[:, None, :, None], query_indices]
        effects[start:start + count] = (b_sample - a_sample).mean(axis=(1, 2, 3))
    return effects


def cluster_query_bootstrap(values: np.ndarray, seed: int):
    """Resample theory clusters and then paired query positions within clusters."""
    theories, queries = values.shape
    rng = np.random.default_rng(seed)
    effects = np.empty(BOOTSTRAP_REPLICATES, dtype=np.float64)
    for start in range(0, BOOTSTRAP_REPLICATES, BOOTSTRAP_BATCH):
        count = min(BOOTSTRAP_BATCH, BOOTSTRAP_REPLICATES - start)
        chosen_theories = rng.integers(0, theories, size=(count, theories))
        query_indices = rng.integers(0, queries, size=(count, theories, queries))
        sample = values[chosen_theories[:, :, None], query_indices]
        effects[start:start + count] = sample.mean(axis=(1, 2))
    return effects


def cluster_ratio_bootstrap(correct_counts: np.ndarray, total_counts: np.ndarray, seed: int):
    """Theory-cluster bootstrap of per-cue accuracy ratios."""
    theories, groups = correct_counts.shape
    rng = np.random.default_rng(seed)
    effects = np.empty((BOOTSTRAP_REPLICATES, groups), dtype=np.float64)
    for start in range(0, BOOTSTRAP_REPLICATES, BOOTSTRAP_BATCH):
        count = min(BOOTSTRAP_BATCH, BOOTSTRAP_REPLICATES - start)
        chosen = rng.integers(0, theories, size=(count, theories))
        numerators = correct_counts[chosen].sum(axis=1)
        denominators = total_counts[chosen].sum(axis=1)
        effects[start:start + count] = np.divide(
            numerators, denominators, out=np.full_like(numerators, np.nan, dtype=np.float64),
            where=denominators > 0,
        )
    return effects


def _audit_check(path: Path, split: str, inputs_path: Path, gold_path: Path):
    audit = json.loads(path.read_text(encoding="utf-8"))
    if audit.get("status") != "PASS_INDEPENDENT_RECORD_AND_ORACLE_AUDIT":
        raise SystemExit("supplied independent record/oracle audit did not PASS")
    record = next((row for row in audit.get("records", []) if row.get("split") == split), None)
    if record is None or record.get("inputs_sha256") != sha256(inputs_path) or record.get("gold_sha256") != sha256(gold_path):
        raise SystemExit("audit report hashes do not match evaluation inputs/gold")
    return sha256(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(EXPECTED), required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--audit-report", type=Path, required=True)
    parser.add_argument("--fit-manifest", type=Path, required=True)
    parser.add_argument("--heads-dir", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--registration-record", type=Path, required=True)
    parser.add_argument("--review-source-manifest", type=Path, required=True)
    parser.add_argument("--review-workbook", type=Path, required=True)
    parser.add_argument("--review-attestation", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--development-gate", type=Path)
    parser.add_argument("--feature-extractor", type=Path, default=Path(__file__).with_name("feature_extractor.py"))
    parser.add_argument("--model-manifest", type=Path, default=Path(__file__).with_name("model_manifest.json"))
    args = parser.parse_args()

    try:
        locked_package_count = validate_environment(Path(__file__).with_name("requirements-lock.txt"))
    except RuntimeError as error:
        raise SystemExit(str(error)) from error

    registration = json.loads(args.registration_record.read_text(encoding="utf-8"))
    if registration.get("status") != "REGISTERED":
        raise SystemExit("refusing evaluation before protocol registration")
    validate_review_gate(registration, args.review_source_manifest, args.review_workbook,
                         args.review_attestation, Path(__file__).with_name("cue_families.json"))
    protocol_sha = sha256(args.protocol)
    if registration.get("protocol_sha256") != protocol_sha:
        raise SystemExit("registration protocol hash mismatch")
    if registration.get("evaluation_runner_sha256") != sha256(Path(__file__)):
        raise SystemExit("registration evaluation-runner hash mismatch")
    registered_sources = {
        "generator_sha256": Path(__file__).with_name("generator.py"),
        "verifier_sha256": Path(__file__).resolve().parents[2] / "scripts/verify_r83_generated.py",
        "cue_manifest_sha256": Path(__file__).with_name("cue_families.json"),
        "training_runner_sha256": Path(__file__).with_name("train_head.py"),
        "baseline_a_sha256": Path(__file__).with_name("baseline_a.py"),
        "executor_sha256": Path(__file__).with_name("executor.py"),
        "semantics_sha256": Path(__file__).with_name("semantics.py"),
        "oracle_sha256": Path(__file__).with_name("oracle.py"),
        "registration_schema_sha256": Path(__file__).with_name("registration.schema.json"),
        "requirements_in_sha256": Path(__file__).with_name("requirements.in"),
        "environment_lock_sha256": Path(__file__).with_name("requirements-lock.txt"),
        "environment_guard_sha256": Path(__file__).with_name("environment.py"),
        "review_gate_sha256": Path(__file__).with_name("review_gate.py"),
    }
    for field, path in registered_sources.items():
        if registration.get(field) != sha256(path):
            raise SystemExit(f"registration record is not bound to {field.removesuffix('_sha256')}")
    if registration.get("feature_extractor_sha256") != sha256(args.feature_extractor):
        raise SystemExit("registration feature-extractor hash mismatch")
    if registration.get("model_id") != MODEL_ID or registration.get("model_revision") != MODEL_REVISION:
        raise SystemExit("registration model ID/revision mismatch")
    if registration.get("model_weights_sha256") != sha256(args.model_dir / "model.safetensors"):
        raise SystemExit("pinned model weight hash mismatch")
    model_manifest = json.loads(args.model_manifest.read_text(encoding="utf-8"))
    if model_manifest.get("model_id") != MODEL_ID or model_manifest.get("immutable_revision") != MODEL_REVISION:
        raise SystemExit("model asset manifest ID/revision mismatch")
    if registration.get("model_asset_manifest_sha256") != sha256(args.model_manifest):
        raise SystemExit("model asset manifest hash differs from registration")
    for asset in model_manifest["files"]:
        asset_path = args.model_dir / asset["path"]
        if asset_path.stat().st_size != asset["size_bytes"] or sha256(asset_path) != asset["sha256"]:
            raise SystemExit(f"pinned model asset mismatch: {asset['path']}")
    audit_sha = _audit_check(args.audit_report, args.split, args.inputs, args.gold)
    fit_manifest = json.loads(args.fit_manifest.read_text(encoding="utf-8"))
    if fit_manifest.get("status") != "TRAINED_ON_FIT_ONLY" or fit_manifest.get("protocol_sha256") != protocol_sha:
        raise SystemExit("fit-head manifest is not valid for this registered protocol")
    if fit_manifest.get("registration_sha256") != sha256(args.registration_record):
        raise SystemExit("fit heads were trained under a different protocol registration")
    if fit_manifest.get("model_asset_manifest_sha256") != sha256(args.model_manifest):
        raise SystemExit("fit heads were trained against a different model asset manifest")
    if (fit_manifest.get("requirements_in_sha256") != registration.get("requirements_in_sha256")
            or fit_manifest.get("environment_lock_sha256") != registration.get("environment_lock_sha256")
            or fit_manifest.get("environment_guard_sha256") != registration.get("environment_guard_sha256")):
        raise SystemExit("fit heads were trained under a different dependency specification/lock")
    if fit_manifest.get("seeds") != list(SEEDS):
        raise SystemExit("trained head seed list differs from protocol")
    if fit_manifest.get("readout") != registration.get("readout"):
        raise SystemExit("trained readout settings differ from registered settings")
    if args.split == "confirmation":
        if args.development_gate is None:
            raise SystemExit("confirmation evaluation requires the archived development gate")
        gate = json.loads(args.development_gate.read_text(encoding="utf-8"))
        if gate.get("status") != "PASS" or gate.get("protocol_sha256") != protocol_sha:
            raise SystemExit("confirmation requires a development PASS for this protocol")
        if gate.get("fit_inputs_sha256") != fit_manifest.get("fit_inputs_sha256"):
            raise SystemExit("development gate and trained head use different fit inputs")
        if gate.get("fit_gold_sha256") != fit_manifest.get("fit_gold_sha256"):
            raise SystemExit("development gate and trained head use different fit gold labels")

    data_rows = read_jsonl(args.inputs)
    gold_rows = read_jsonl(args.gold)
    if len(data_rows) != len(gold_rows) or len(data_rows) != EXPECTED[args.split]["count"]:
        raise SystemExit("unexpected evaluation theory count")
    if args.output_dir.exists():
        raise SystemExit("refusing to overwrite an existing evaluation output directory")

    head_load_start = time.perf_counter()
    heads = {}
    head_manifest_by_seed = {row["seed"]: row for row in fit_manifest["heads"]}
    for seed in SEEDS:
        head_path = args.heads_dir / f"head_seed_{seed}.joblib"
        if sha256(head_path) != head_manifest_by_seed[seed]["sha256"]:
            raise SystemExit(f"head artifact hash mismatch for seed {seed}")
        heads[seed] = joblib.load(head_path)
    head_load_seconds = time.perf_counter() - head_load_start

    encoder_start = time.perf_counter()
    encoder = BGEOrderedSpanEncoder(args.model_dir, threads=2)
    encoder_load_seconds = time.perf_counter() - encoder_start

    predictions = {"A": [], "O": [], **{f"B_seed_{seed}": [] for seed in SEEDS}}
    timing_rows = []
    for data, gold in zip(data_rows, gold_rows):
        if data["case_id"] != gold["case_id"] or gold["split"] != args.split:
            raise ValueError("evaluation input/gold case mismatch")
        a = predict_a(data)
        o = predict_o(data, gold)
        predictions["A"].append((a, gold))
        predictions["O"].append((o, gold))
        for seed in SEEDS:
            result = predict_b(data, heads[seed], encoder)
            predictions[f"B_seed_{seed}"].append((result, gold))
            timing_rows.append({"case_id": data["case_id"], "route": f"B_seed_{seed}",
                                "feature_seconds": result["feature_seconds"], "downstream_seconds": result["downstream_seconds"],
                                "path_seconds": result["path_seconds"],
                                "query_count": len(data["queries"])})
        timing_rows.append({"case_id": data["case_id"], "route": "A", "path_seconds": a["path_seconds"],
                            "query_count": len(data["queries"])})
        timing_rows.append({"case_id": data["case_id"], "route": "O_DIAGNOSTIC",
                            "path_seconds": o["path_seconds"], "query_count": len(data["queries"])})

    aggregate = {}
    for route, rows in predictions.items():
        all_edge_predictions, all_query_predictions, combined_gold = {}, {}, {}
        per_theory = []
        for theory_index, (result, gold) in enumerate(rows):
            all_edge_predictions.update({f"{theory_index}:{key}": value for key, value in result.get("edge_labels", {}).items()})
            all_query_predictions.update({f"{theory_index}:{key}": value for key, value in result["query_answers"].items()})
            combined_gold["premise_labels"] = {**combined_gold.get("premise_labels", {}),
                                                  **{f"{theory_index}:{key}": value for key, value in gold["premise_labels"].items()}}
            combined_gold["premise_cue_families"] = {**combined_gold.get("premise_cue_families", {}),
                                                       **{f"{theory_index}:{key}": value["cue_family"]
                                                          for key, value in gold["premise_metadata"].items()}}
            combined_gold["query_labels"] = {**combined_gold.get("query_labels", {}),
                                                **{f"{theory_index}:{key}": value for key, value in gold["query_labels"].items()}}
            combined_gold["query_strata"] = {**combined_gold.get("query_strata", {}),
                                                **{f"{theory_index}:{key}": value for key, value in gold["query_strata"].items()}}
            combined_gold["query_shortest_depth"] = {**combined_gold.get("query_shortest_depth", {}),
                                                        **{f"{theory_index}:{key}": value
                                                           for key, value in gold["query_shortest_depth"].items()}}
            per_theory.append(result)
        aggregate[route] = metrics_for(all_edge_predictions, all_query_predictions, combined_gold)
        aggregate[route]["theory_count"] = len(rows)
        if route.startswith("B_"):
            aggregate[route]["mean_feature_seconds_per_theory"] = float(np.mean([r["feature_seconds"] for r in per_theory]))
            aggregate[route]["mean_downstream_seconds_per_theory"] = float(np.mean([r["downstream_seconds"] for r in per_theory]))
            aggregate[route]["mean_path_seconds_per_theory"] = float(np.mean([r["path_seconds"] for r in per_theory]))
        else:
            aggregate[route]["mean_path_seconds_per_theory"] = float(np.mean([r["path_seconds"] for r in per_theory]))
        aggregate[route]["mean_graph_bytes_per_theory"] = float(np.mean([r["graph_bytes"] for r in per_theory]))
    aggregate["O"]["edge_macro_f1"] = None
    aggregate["O"]["edge_per_class"] = None
    aggregate["O"]["edge_confusion"] = None
    aggregate["O"]["edge_by_cue_family"] = None

    cue_families = sorted({meta["cue_family"] for gold in gold_rows for meta in gold["premise_metadata"].values()})
    cue_intervals = {}
    for route_index, route in enumerate(["A", *[f"B_seed_{seed}" for seed in SEEDS]]):
        correct_counts = np.zeros((len(data_rows), len(cue_families)), dtype=np.int32)
        total_counts = np.zeros_like(correct_counts)
        for theory_index, (result, gold) in enumerate(predictions[route]):
            edge_predictions = result.get("edge_labels", {})
            for row_id, metadata in gold["premise_metadata"].items():
                family_index = cue_families.index(metadata["cue_family"])
                total_counts[theory_index, family_index] += 1
                correct_counts[theory_index, family_index] += edge_predictions.get(row_id) == gold["premise_labels"][row_id]
        draws = cluster_ratio_bootstrap(correct_counts, total_counts, BOOTSTRAP_SEED + route_index)
        cue_intervals[route] = {}
        for family_index, family in enumerate(cue_families):
            total = int(total_counts[:, family_index].sum())
            correct = int(correct_counts[:, family_index].sum())
            cue_intervals[route][family] = {
                "n": total,
                "correct": correct,
                "accuracy": correct / total if total else None,
                "ci95": [float(v) for v in np.nanquantile(draws[:, family_index], [0.025, 0.975])] if total else None,
            }

    a_accuracy = aggregate["A"]["query_accuracy"]
    b_accuracies = [aggregate[f"B_seed_{seed}"]["query_accuracy"] for seed in SEEDS]
    b_macro = [aggregate[f"B_seed_{seed}"]["edge_macro_f1"] for seed in SEEDS]
    b_heldout = [_heldout_positive_accuracy(aggregate[f"B_seed_{seed}"]) for seed in SEEDS]
    o_exact = aggregate["O"]["query_accuracy"] == 1.0
    mean_b_accuracy = float(np.mean(b_accuracies))
    mean_b_macro = float(np.mean(b_macro))
    mean_b_heldout = float(np.mean(b_heldout))
    mean_difference = mean_b_accuracy - a_accuracy
    bootstrap_effects = None
    query_intervals = None
    if data_rows and data_rows[0]["queries"]:
        qids = list(gold_rows[0]["query_labels"])
        query_strata_names = [gold_rows[0]["query_strata"][qid] for qid in qids]
        a_correct = np.zeros((len(data_rows), len(qids)), dtype=np.float32)
        b_correct = np.zeros((len(SEEDS), len(data_rows), len(qids)), dtype=np.float32)
        for theory_index, (_, gold) in enumerate(predictions["A"]):
            a_answers = predictions["A"][theory_index][0]["query_answers"]
            for query_index, qid in enumerate(qids):
                truth = gold["query_labels"][qid]
                a_correct[theory_index, query_index] = float(a_answers[qid] == truth)
                for seed_index, seed in enumerate(SEEDS):
                    b_answers = predictions[f"B_seed_{seed}"][theory_index][0]["query_answers"]
                    b_correct[seed_index, theory_index, query_index] = float(b_answers[qid] == truth)
        if args.split == "confirmation":
            bootstrap_effects = hierarchical_bootstrap(a_correct, b_correct)
        query_intervals = {"bootstrap_replicates": BOOTSTRAP_REPLICATES,
                           "seed": BOOTSTRAP_SEED,
                           "A": {}, "B_by_seed": {}, "paired_difference_B_minus_A_by_seed": {}}
        for stratum in ["ALL", *sorted(set(query_strata_names))]:
            positions = np.arange(len(qids)) if stratum == "ALL" else np.array(
                [i for i, value in enumerate(query_strata_names) if value == stratum])
            a_values = a_correct[:, positions]
            a_draws = cluster_query_bootstrap(a_values, BOOTSTRAP_SEED + len(query_intervals["A"]))
            query_intervals["A"][stratum] = {
                "accuracy": float(a_values.mean()),
                "ci95": [float(v) for v in np.quantile(a_draws, [0.025, 0.975])],
                "queries_per_theory": len(positions),
            }
            query_intervals["B_by_seed"][stratum] = {}
            query_intervals["paired_difference_B_minus_A_by_seed"][stratum] = {}
            for seed_index, seed in enumerate(SEEDS):
                b_values = b_correct[seed_index][:, positions]
                b_draws = cluster_query_bootstrap(b_values, BOOTSTRAP_SEED + seed + len(positions))
                difference_draws = cluster_query_bootstrap(b_values - a_values, BOOTSTRAP_SEED + 2 * seed + len(positions))
                query_intervals["B_by_seed"][stratum][str(seed)] = {
                    "accuracy": float(b_values.mean()),
                    "ci95": [float(v) for v in np.quantile(b_draws, [0.025, 0.975])],
                }
                query_intervals["paired_difference_B_minus_A_by_seed"][stratum][str(seed)] = {
                    "mean_difference": float((b_values - a_values).mean()),
                    "ci95": [float(v) for v in np.quantile(difference_draws, [0.025, 0.975])],
                }
    ci = None if bootstrap_effects is None else [float(x) for x in np.quantile(bootstrap_effects, [0.025, 0.975])]

    if args.split == "development":
        baseline_ceiling = a_accuracy >= 0.995
        baseline_low = a_accuracy < 0.55
        model_ok = mean_b_macro >= 0.90 and mean_b_accuracy >= 0.90 and mean_b_heldout >= 0.80
        improvement_ok = mean_difference >= 0.05
        status = "PASS" if o_exact and not baseline_ceiling and not baseline_low and model_ok and improvement_ok else "FAIL"
        gate_status = ("NOT_RUN_CEILING" if baseline_ceiling else
                       "NOT_RUN_INADEQUATE_BASELINE" if baseline_low else
                       "NOT_RUN_MODEL_ADEQUACY" if not model_ok or not o_exact else
                       "NOT_RUN_NO_B_ADVANTAGE" if not improvement_ok else "PASS")
        development_gate = {
            "status": gate_status,
            "protocol_sha256": protocol_sha,
            "fit_inputs_sha256": fit_manifest["fit_inputs_sha256"],
            "fit_gold_sha256": fit_manifest["fit_gold_sha256"],
            "development_inputs_sha256": sha256(args.inputs),
            "development_gold_sha256": sha256(args.gold),
            "evaluation_status": status,
            "mean_A_accuracy": a_accuracy,
            "mean_B_accuracy": mean_b_accuracy,
            "mean_B_edge_macro_f1": mean_b_macro,
            "mean_B_heldout_positive_accuracy": mean_b_heldout,
            "mean_B_minus_A": mean_difference,
            "O_exact": o_exact,
        }
        if not o_exact:
            development_gate["status"] = "NOT_RUN_ORACLE_MISMATCH"
    else:
        h1_pass = (o_exact and mean_b_accuracy >= 0.99 and mean_difference >= 0.05
                   and ci[0] > 0 and mean_b_heldout >= 0.90)
        h1_fail = (mean_b_accuracy < 0.99 or ci[1] <= 0 or mean_b_heldout < 0.90)
        status = "INVALID_ORACLE_PARITY" if not o_exact else "PASS" if h1_pass else "FAIL" if h1_fail else "UNCERTAIN"
        development_gate = None

    report = {
        "status": status,
        "split": args.split,
        "h1_status": "NOT_RUN" if args.split == "development" else "NOT_RUN_ORACLE_MISMATCH" if not o_exact else status,
        "protocol_sha256": protocol_sha,
        "registration_sha256": sha256(args.registration_record),
        "audit_report_sha256": audit_sha,
        "inputs_sha256": sha256(args.inputs),
        "gold_sha256": sha256(args.gold),
        "fit_training_manifest_sha256": sha256(args.fit_manifest),
        "requirements_in_sha256": registration["requirements_in_sha256"],
        "environment_lock_sha256": registration["environment_lock_sha256"],
        "seed_metrics": aggregate,
        "mean_B_accuracy": mean_b_accuracy,
        "mean_A_accuracy": a_accuracy,
        "mean_B_minus_A": mean_difference,
        "mean_B_edge_macro_f1": mean_b_macro,
        "mean_B_heldout_positive_accuracy": mean_b_heldout,
        "O_exact": o_exact,
        "bootstrap": None if bootstrap_effects is None else {
            "replicates": BOOTSTRAP_REPLICATES,
            "seed": BOOTSTRAP_SEED,
            "ci95": ci,
            "effect_values": bootstrap_effects.tolist(),
        },
        "query_accuracy_intervals": query_intervals,
        "edge_accuracy_intervals_by_cue_family": cue_intervals,
        "resource": {
            "encoder_load_seconds": encoder_load_seconds,
            "heads_load_seconds": head_load_seconds,
            "model_weight_bytes": (args.model_dir / "model.safetensors").stat().st_size,
            "model_asset_bytes_total": sum(asset["size_bytes"] for asset in model_manifest["files"]),
            "head_artifact_bytes_total": sum((args.heads_dir / f"head_seed_{seed}.joblib").stat().st_size for seed in SEEDS),
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "cpu_count": os.cpu_count(),
            "cpu_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "cpu_model": platform.processor(),
            "torch_threads": torch.get_num_threads(),
            "inference_dtype": "float32",
            "encoder_batch_size": 32,
            "locked_package_count": locked_package_count,
            "python": platform.python_version(),
            "torch": torch.__version__,
            "sklearn": sklearn.__version__,
            "model_id": MODEL_ID,
            "model_revision": MODEL_REVISION,
        },
    }
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with (args.output_dir / "predictions.jsonl").open("x", encoding="utf-8") as stream:
        for index, data in enumerate(data_rows):
            row = {"case_id": data["case_id"], "A": predictions["A"][index][0], "O": predictions["O"][index][0]}
            for seed in SEEDS:
                row[f"B_seed_{seed}"] = predictions[f"B_seed_{seed}"][index][0]
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    with (args.output_dir / "timings.jsonl").open("x", encoding="utf-8") as stream:
        for row in timing_rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    if development_gate is not None:
        (args.output_dir / "development_gate.json").write_text(json.dumps(development_gate, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "split": args.split, "mean_A": a_accuracy,
                      "mean_B": mean_b_accuracy, "mean_B_minus_A": mean_difference,
                      "development_gate": development_gate}, indent=2))


if __name__ == "__main__":
    main()
