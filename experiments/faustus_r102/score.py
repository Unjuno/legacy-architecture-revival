"""Score frozen R102 confirmation predictions and registered bootstrap gates."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
from pathlib import Path

import numpy as np
import torch

from experiments.faustus_r102.common import PROPERTIES, load_request
from experiments.faustus_r102.metrics import confusion, metrics_from_counts, target_array
from experiments.faustus_r102.train import MODEL_SEEDS
from experiments.faustus_r102.generate import verify_freeze

CELLS_IN = ((256, 2), (256, 8), (800, 2), (800, 8))
CELLS_OOD = ((800, 32), (1600, 8))
CONFIRM_SEEDS = tuple(range(93001, 93040, 2))
BOOTSTRAP_DRAWS = 20_000
BOOTSTRAP_SEED = 95001


def file_sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_set(rows):
    def freeze(value):
        if isinstance(value, list):
            return tuple(freeze(x) for x in value)
        if isinstance(value, dict):
            return tuple(sorted((k, freeze(v)) for k, v in value.items()))
        return value
    return {freeze(x) for x in rows}


def descriptors_for(accepted):
    by_node = {}
    rules = (("Elaboration", "Elaboration", "Double Elaboration"),
             ("Elaboration", "Ref", "Elaboration"),
             ("Ref", "Ref", "Reference Resolution"),
             ("Constraint", "View", "View Application"),
             ("Elaboration", "Filler", "Concretion"),
             ("Elaboration", "Filler", "Relation Concretion"))
    for marker, node, prop in accepted:
        by_node.setdefault(node, {}).setdefault(prop, set()).add(marker)
    result = set()
    for node, shapes in by_node.items():
        for a0, b0, kind in rules:
            a, b = sorted((a0, b0))
            left = shapes.get(a, set())
            right = left if a == b else shapes.get(b, set())
            for marker_a in left:
                for marker_b in right:
                    if marker_a != marker_b:
                        result.add((node, *sorted((marker_a, marker_b)), kind))
    return result


def factored_descriptors_for(accepted):
    """Independent grouped marker-set projection used as the secondary output."""
    by_node = {}
    rules = (("Elaboration", "Elaboration", "Double Elaboration"),
             ("Elaboration", "Ref", "Elaboration"),
             ("Ref", "Ref", "Reference Resolution"),
             ("Constraint", "View", "View Application"),
             ("Elaboration", "Filler", "Concretion"),
             ("Elaboration", "Filler", "Relation Concretion"))
    for marker, node, prop in accepted:
        by_node.setdefault(node, {}).setdefault(prop, set()).add(marker)
    result = set()
    for node, shapes in by_node.items():
        for a0, b0, kind in rules:
            a, b = sorted((a0, b0))
            left = tuple(sorted(shapes.get(a, ())))
            right = left if a == b else tuple(sorted(shapes.get(b, ())))
            if left and right:
                result.add((node, a, b, kind, left, right))
    return result


def blank_counts():
    return {"tp": np.zeros(len(PROPERTIES), dtype=np.int64),
            "fp": np.zeros(len(PROPERTIES), dtype=np.int64),
            "fn": np.zeros(len(PROPERTIES), dtype=np.int64),
            "exact_correct": 0, "exact_total": 0}


def add_counts(dst, src):
    out = {key: np.array(dst[key], copy=True) if key in ("tp", "fp", "fn") else dst[key]
           for key in ("tp", "fp", "fn", "exact_correct", "exact_total")}
    for key in ("tp", "fp", "fn"):
        out[key] += src[key]
    out["exact_correct"] += src["exact_correct"]
    out["exact_total"] += src["exact_total"]
    return out


def sum_counts(rows):
    out = blank_counts()
    for row in rows:
        out = add_counts(out, row)
    return out


def counts_for_split(by_method, method, model_seed_list, graph_seed_list, cell):
    rows = []
    for seed in graph_seed_list:
        for model_seed in model_seed_list:
            rows.append(by_method[method][(seed, model_seed, cell)])
    return sum_counts(rows)


def bootstraps(by_method, latency, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED):
    rng = random.Random(seed)
    samples = {"f1_delta": [], "exact_delta": [], "speed_ratio": []}
    for _ in range(draws):
        graph_seeds = [rng.choice(CONFIRM_SEEDS) for _ in CONFIRM_SEEDS]
        model_seeds = [rng.choice(MODEL_SEEDS) for _ in MODEL_SEEDS]
        f1s = {"M0": [], "GNN": []}
        exacts = {"M0": [], "GNN": []}
        for cell in CELLS_IN:
            for method in ("M0", "GNN"):
                counts = counts_for_split(by_method, method, model_seeds, graph_seeds, cell)
                metrics = metrics_from_counts(counts)
                f1s[method].append(metrics["micro_f1"])
                exacts[method].append(metrics["exact_per_marker_accuracy"])
        samples["f1_delta"].append(statistics.mean(f1s["GNN"]) - statistics.mean(f1s["M0"]))
        samples["exact_delta"].append(statistics.mean(exacts["GNN"]) - statistics.mean(exacts["M0"]))
        t0, tn = [], []
        for graph_seed in graph_seeds:
            for model_seed in model_seeds:
                for cell in CELLS_IN:
                    t0.append(latency[("M0", graph_seed, model_seed, cell)])
                    tn.append(latency[("GNN", graph_seed, model_seed, cell)])
        samples["speed_ratio"].append(statistics.median(t0) / statistics.median(tn))
    return {key: {"ci95": [float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))],
                  "mean": float(np.mean(vals))} for key, vals in samples.items()}


def score(data_dir: str, models_dir: str, confirm_dir: str, out_path: str):
    data = Path(data_dir)
    models = Path(models_dir)
    confirmation = Path(confirm_dir)
    out = Path(out_path)
    if out.exists():
        raise FileExistsError(out)
    freeze = verify_freeze(data / "code_freeze.json")
    if json.loads((confirmation / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("confirmation scorer does not match frozen code/data revision")
    if json.loads((data / "data_verification.json").read_text()).get("status") != "PASS":
        raise RuntimeError("independent dataset audit did not PASS")
    env = json.loads((confirmation / "environment.json").read_text())
    if env.get("targets_read") is not False:
        raise RuntimeError("confirmation stage must not read target sidecars")
    if env.get("development_screen_sha256") != file_sha(models / "development_screen.json"):
        raise RuntimeError("confirmation screen hash mismatch")
    if env.get("selected_config_sha256") != file_sha(models / "selected_config.json"):
        raise RuntimeError("confirmation selected-config hash mismatch")
    dev_screen = json.loads((models / "development_screen.json").read_text())
    selected_config = json.loads((models / "selected_config.json").read_text())
    if (dev_screen.get("status") != "DEV_QUALIFIED" or
        selected_config.get("selected_depth") != dev_screen.get("chosen_depth")):
        raise RuntimeError("confirmation model selection is not bound to a qualifying development screen")
    for line in (confirmation / "SHA256SUMS").read_text().splitlines():
        expected_hash, rel = line.split("  ", 1)
        if file_sha(confirmation / rel) != expected_hash:
            raise RuntimeError(f"confirmation archive hash mismatch: {rel}")

    input_manifest = [x for x in json.loads((data / "inputs_manifest.json").read_text())
                      if x["split"] == "confirmation"]
    target_manifest = [x for x in json.loads((data / "targets_manifest.json").read_text())
                       if x["split"] == "confirmation"]
    target_by_path = {x["path"]: x for x in target_manifest}
    expected_target_paths = {f"targets/confirmation/{Path(x['path']).name}" for x in input_manifest}
    if set(target_by_path) != expected_target_paths:
        raise RuntimeError("confirmation target manifest does not exactly cover registered graphs")
    prediction_manifest = json.loads((confirmation / "predictions_manifest.json").read_text())
    prediction_by_key = {}
    for p in prediction_manifest:
        key = (p["method"], p.get("model_seed"), p["seed"], p["nodes"], p["degree"])
        if key in prediction_by_key:
            raise RuntimeError(f"duplicate prediction manifest key {key}")
        prediction_by_key[key] = p
    expected_prediction_keys = set()
    for item in input_manifest:
        expected_prediction_keys.add(("M0", None, item["seed"], item["nodes"], item["degree"]))
        for model_seed in MODEL_SEEDS:
            expected_prediction_keys.add(("GNN", model_seed, item["seed"], item["nodes"], item["degree"]))
    if set(prediction_by_key) != expected_prediction_keys:
        raise RuntimeError("confirmation prediction manifest does not exactly cover registered methods/seeds/cells")
    expected_n = len(CONFIRM_SEEDS) * (len(CELLS_IN) + len(CELLS_OOD))
    if len(input_manifest) != expected_n or len(target_manifest) != expected_n:
        raise RuntimeError("confirmation data manifest count mismatch")

    method_counts = {"M0": {}, "GNN": {}}
    descriptor_match = {"M0": 0, "GNN": 0}
    descriptor_total = {"M0": 0, "GNN": 0}
    mechanics_errors = []
    for item in input_manifest:
        stem = Path(item["path"]).name
        target_item = target_by_path.get(f"targets/confirmation/{stem}")
        if target_item is None:
            raise RuntimeError(f"missing confirmation target manifest for {stem}")
        request_path = data / item["path"]
        _, validated = load_request(request_path)
        target_path = data / target_item["path"]
        if file_sha(target_path) != target_item["sha256"]:
            raise RuntimeError(f"target hash mismatch for {stem}")
        target = json.loads(target_path.read_text())
        gold_set = canonical_set(target["accepted"])
        gold_desc = canonical_set(target["descriptors"])
        gold = target_array(target, validated[2], validated[0])
        cell = (item["nodes"], item["degree"])
        seed = item["seed"]

        methods = [("M0", None)] + [("GNN", model_seed) for model_seed in MODEL_SEEDS]
        for method, model_seed in methods:
            pred_item = prediction_by_key.get((method, model_seed, seed, *cell))
            if pred_item is None:
                mechanics_errors.append((stem, method, model_seed, "missing_prediction"))
                continue
            pred_path = confirmation / pred_item["path"]
            if file_sha(pred_path) != pred_item["sha256"]:
                mechanics_errors.append((stem, method, model_seed, "prediction_hash"))
                continue
            prediction = json.loads(pred_path.read_text())
            if not isinstance(prediction, dict) or set(prediction) != {"accepted", "descriptors"}:
                mechanics_errors.append((stem, method, model_seed, "prediction_output_schema"))
                continue
            pred_set = canonical_set(prediction["accepted"])
            pred_desc = canonical_set(prediction["descriptors"])
            if method == "M0":
                if pred_set != gold_set:
                    mechanics_errors.append((stem, "M0", "target_mismatch"))
                if pred_desc != gold_desc or pred_desc != factored_descriptors_for(pred_set):
                    mechanics_errors.append((stem, "M0", "descriptor_mismatch"))
            valid_rows = all(
                isinstance(row, list) and len(row) == 3 and isinstance(row[0], str) and row[0] in validated[2]
                and not isinstance(row[1], bool) and isinstance(row[1], int) and 0 <= row[1] < validated[0]
                and row[2] in PROPERTIES
                for row in prediction["accepted"]
            )
            if not valid_rows or len(pred_set) != len(prediction["accepted"]):
                mechanics_errors.append((stem, method, model_seed, "prediction_schema_or_duplicate"))
                continue
            if pred_desc != factored_descriptors_for(pred_set):
                mechanics_errors.append((stem, method, model_seed, "descriptor_projection_mismatch"))
            descriptor_match[method] += int(pred_desc == gold_desc)
            descriptor_total[method] += 1
            if method == "M0":
                model_reps = MODEL_SEEDS
            else:
                model_reps = (model_seed,)
            for rep_model in model_reps:
                pred_mask = np.zeros_like(gold)
                marker_to_row = {name: i for i, name in enumerate(sorted(validated[2]))}
                property_to_col = {name: i for i, name in enumerate(PROPERTIES)}
                for marker, node, prop in pred_set:
                    if marker not in marker_to_row or not 0 <= int(node) < validated[0] or prop not in property_to_col:
                        mechanics_errors.append((stem, method, model_seed, "prediction_schema"))
                        continue
                    pred_mask[marker_to_row[marker], int(node), property_to_col[prop]] = True
                c = confusion(pred_mask, gold)
                key = (seed, rep_model, cell)
                method_counts[method][key] = c

    if mechanics_errors:
        result = {"status": "MECHANICS_FAIL_H3_NOT_RUN", "error_count": len(mechanics_errors),
                  "errors": mechanics_errors[:100], "H1": "NOT_RUN", "H2": "NOT_RUN"}
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2) + "\n")
        return result

    timing_rows = json.loads((confirmation / "timings.json").read_text())
    timing_reps = {}
    for row in timing_rows:
        key = (row["method"], row["seed"], row["model_seed"], (row["nodes"], row["degree"]))
        timing_reps.setdefault(key, []).append(row["full_ns"])
    latency = {key: statistics.median(values) for key, values in timing_reps.items()}
    expected_timing_groups = 2 * len(CONFIRM_SEEDS) * len(MODEL_SEEDS) * (len(CELLS_IN) + len(CELLS_OOD))
    if len(latency) != expected_timing_groups or any(len(v) != 10 for v in timing_reps.values()):
        raise RuntimeError("confirmation timing repetitions/count mismatch")
    expected_timing_keys = {
        (method, seed, model_seed, cell)
        for seed in CONFIRM_SEEDS for cell in CELLS_IN + CELLS_OOD
        for model_seed in MODEL_SEEDS for method in ("M0", "GNN")
    }
    if set(latency) != expected_timing_keys:
        raise RuntimeError("confirmation timing rows do not exactly cover registered methods/seeds/cells")

    cell_results = {}
    for cell in CELLS_IN + CELLS_OOD:
        for method in ("M0", "GNN"):
            model_seed_list = MODEL_SEEDS
            seed_list = CONFIRM_SEEDS
            counts = counts_for_split(method_counts, method, model_seed_list, seed_list, cell)
            cell_results.setdefault(f"{cell[0]}_{cell[1]}", {})[method] = metrics_from_counts(counts)

    overall = {}
    for method in ("M0", "GNN"):
        cell_metrics = [cell_results[f"{n}_{d}"][method] for n, d in CELLS_IN]
        overall[method] = {
            "micro_f1_macro_cells": statistics.mean(x["micro_f1"] for x in cell_metrics),
            "exact_per_marker_accuracy_macro_cells": statistics.mean(x["exact_per_marker_accuracy"] for x in cell_metrics),
        }
    boot = bootstraps(method_counts, latency)
    rss = json.loads((confirmation / "rss.json").read_text())
    sensitivity = json.loads((confirmation / "sensitivity_5_threads.json").read_text())
    m0_rss = rss["M0"]["peak_rss_kib"]
    gnn_rss = rss["GNN"]["peak_rss_kib"]
    m0_latencies = [v for (m, _, _, cell), v in latency.items() if m == "M0" and cell in CELLS_IN]
    gnn_latencies = [v for (m, _, _, cell), v in latency.items() if m == "GNN" and cell in CELLS_IN]
    speed_ratio_est = statistics.median(m0_latencies) / statistics.median(gnn_latencies)
    throughput = {"M0_requests_per_second": 1e9 / statistics.mean(m0_latencies),
                  "GNN_requests_per_second": 1e9 / statistics.mean(gnn_latencies)}
    parameter_count = sum(int(t.numel()) for t in torch.load(
        models / selected_config["checkpoints"][0]["filename"], map_location="cpu", weights_only=True)["state_dict"].values())
    checkpoint_sizes = {str(row["model_seed"]): (models / row["filename"]).stat().st_size
                        for row in selected_config["checkpoints"]}
    f1_ci = boot["f1_delta"]["ci95"]
    exact_ci = boot["exact_delta"]["ci95"]
    speed_ci = boot["speed_ratio"]["ci95"]
    passes = f1_ci[0] >= -0.01 and exact_ci[0] >= -0.01 and speed_ci[0] >= 2.0 and gnn_rss <= m0_rss
    definite_fail = f1_ci[1] < -0.01 or exact_ci[1] < -0.01 or speed_ci[1] < 2.0 or gnn_rss > m0_rss
    status = "PASS" if passes else ("FAIL" if definite_fail else "UNCERTAIN")
    result = {
        "status": status,
        "H1": "NOT_RUN", "H2": "NOT_RUN", "historical_cause": "NOT_ESTABLISHED",
        "primary_in_distribution": {"cell_metrics": {f"{n}_{d}": cell_results[f"{n}_{d}"] for n, d in CELLS_IN},
                                     "macro_cell_metrics": overall},
        "challenge_cells_descriptive": {f"{n}_{d}": cell_results[f"{n}_{d}"] for n, d in CELLS_OOD},
        "paired_bootstrap": boot,
        "latency": {"m0_over_gnn_p50": speed_ratio_est, "ci95": speed_ci,
                    "aggregation": "median paired per-graph medians over the four in-distribution cells"},
        "peak_rss_kib": {"M0": m0_rss, "GNN": gnn_rss, "GNN_le_M0": gnn_rss <= m0_rss},
        "throughput_requests_per_second": throughput,
        "gnn_parameter_count": parameter_count,
        "checkpoint_bytes": checkpoint_sizes,
        "five_thread_sensitivity": sensitivity,
        "full_route_latency_ns": {"M0_p50": statistics.median(m0_latencies),
                                   "M0_p95": float(np.quantile(m0_latencies, .95)),
                                   "GNN_p50": statistics.median(gnn_latencies),
                                   "GNN_p95": float(np.quantile(gnn_latencies, .95))},
        "descriptor_exact_match_fraction": {m: descriptor_match[m] / descriptor_total[m] for m in descriptor_match},
        "confirmation_graphs": len(input_manifest),
        "prediction_files": len(prediction_manifest),
        "timing_rows": len(timing_rows),
        "bootstrap_draws": BOOTSTRAP_DRAWS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "interpretation": "synthetic supplied-graph H3 only; no text acquisition or historical-cause claim",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--confirmation", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = score(args.data, args.models, args.confirmation, args.out)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
