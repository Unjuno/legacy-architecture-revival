"""Independent confirmation scoring for R102 attempt 002 (targets opened here)."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.faustus_r102.common import PROPERTIES, load_request
from experiments.faustus_r102.generate import verify_freeze
from experiments.faustus_r102.metrics import confusion, metrics_from_counts, target_array
from scripts.verify_faustus_r102 import regex_descriptors

MODEL_SEEDS = (104001, 104003, 104007, 104009, 104011)
GRAPH_SEEDS = tuple(range(103001, 103040, 2))
PRIMARY_CELLS = ((256, 2), (256, 8), (800, 2), (800, 8))
OOD_CELLS = ((800, 32), (1600, 8))
BOOT_DRAWS = 10_000
BOOT_SEED = 75002


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze_value(value):
    if isinstance(value, list):
        return tuple(freeze_value(x) for x in value)
    if isinstance(value, dict):
        return tuple(sorted((k, freeze_value(v)) for k, v in value.items()))
    return value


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
    result = blank_counts()
    for row in rows:
        result = add_counts(result, row)
    return result


def prediction_array(output, origins, n_nodes):
    if not isinstance(output, dict) or set(output) != {"accepted", "descriptors"}:
        raise ValueError("prediction schema mismatch")
    accepted = [tuple(row) for row in output["accepted"]]
    if len(accepted) != len(set(accepted)):
        raise ValueError("prediction contains duplicate accepted rows")
    marker_rows = {name: i for i, name in enumerate(sorted(origins))}
    property_cols = {name: i for i, name in enumerate(PROPERTIES)}
    pred = np.zeros((len(marker_rows), n_nodes, len(PROPERTIES)), dtype=np.bool_)
    records = set()
    for marker, node, prop in accepted:
        if marker not in marker_rows or isinstance(node, bool) or not isinstance(node, int) or not 0 <= node < n_nodes or prop not in property_cols:
            raise ValueError("prediction row outside accepted-record schema")
        pred[marker_rows[marker], node, property_cols[prop]] = True
        records.add((marker, node, prop))
    expected_descriptors = regex_descriptors(records)
    actual_descriptors = {freeze_value(row) for row in output["descriptors"]}
    if actual_descriptors != expected_descriptors:
        raise ValueError("predicted Table-3 descriptor projection is inconsistent")
    return pred, records


def method_summary(counts_by_key, method, model_seeds, graph_seeds, cell):
    counts = []
    for graph_seed in graph_seeds:
        for model_seed in model_seeds:
            key = (method, None if method == "M0" else model_seed, graph_seed, cell)
            counts.append(counts_by_key[key])
    return metrics_from_counts(sum_counts(counts))


def macro_metrics(counts_by_key, method, model_seeds, graph_seeds, cells):
    rows = [method_summary(counts_by_key, method, model_seeds, graph_seeds, cell)
            for cell in cells]
    return {key: statistics.mean(row[key] for row in rows)
            for key in ("micro_f1", "exact_per_marker_accuracy")}


def bootstrap(counts_by_key, latency_by_key, graph_seeds, model_seeds):
    rng = random.Random(BOOT_SEED)
    draws = {"p_minus_m0_micro": [], "p_minus_m0_exact": [],
             "e_minus_m0_micro": [], "e_minus_m0_exact": [],
             "p_minus_e_micro": [], "p_minus_e_exact": [],
             "m0_over_p_speed": [], "m0_over_e_speed": []}
    cell_aux_draws = {cell: {"micro": [], "exact": []}
                      for cell in PRIMARY_CELLS + OOD_CELLS}
    for _ in range(BOOT_DRAWS):
        graph_sample = [rng.choice(graph_seeds) for _ in graph_seeds]
        model_sample = [rng.choice(model_seeds) for _ in model_seeds]
        metrics = {method: macro_metrics(counts_by_key, method, model_sample,
                                         graph_sample, PRIMARY_CELLS)
                   for method in ("M0", "E", "P")}
        draws["p_minus_m0_micro"].append(metrics["P"]["micro_f1"] - metrics["M0"]["micro_f1"])
        draws["p_minus_m0_exact"].append(metrics["P"]["exact_per_marker_accuracy"] - metrics["M0"]["exact_per_marker_accuracy"])
        draws["e_minus_m0_micro"].append(metrics["E"]["micro_f1"] - metrics["M0"]["micro_f1"])
        draws["e_minus_m0_exact"].append(metrics["E"]["exact_per_marker_accuracy"] - metrics["M0"]["exact_per_marker_accuracy"])
        draws["p_minus_e_micro"].append(metrics["P"]["micro_f1"] - metrics["E"]["micro_f1"])
        draws["p_minus_e_exact"].append(metrics["P"]["exact_per_marker_accuracy"] - metrics["E"]["exact_per_marker_accuracy"])
        for cell in cell_aux_draws:
            e = method_summary(counts_by_key, "E", model_sample, graph_sample, cell)
            p = method_summary(counts_by_key, "P", model_sample, graph_sample, cell)
            cell_aux_draws[cell]["micro"].append(p["micro_f1"] - e["micro_f1"])
            cell_aux_draws[cell]["exact"].append(p["exact_per_marker_accuracy"] - e["exact_per_marker_accuracy"])

        lat = {method: [] for method in ("M0", "E", "P")}
        for graph_seed in graph_sample:
            for model_seed in model_sample:
                for cell in PRIMARY_CELLS:
                    for method in ("M0", "E", "P"):
                        lat[method].append(latency_by_key[(method, model_seed, graph_seed, cell)])
        draws["m0_over_p_speed"].append(float(np.median(lat["M0"]) / np.median(lat["P"])))
        draws["m0_over_e_speed"].append(float(np.median(lat["M0"]) / np.median(lat["E"])))
    result = {key: {"ci95": [float(np.quantile(values, 0.025)),
                            float(np.quantile(values, 0.975))],
                  "mean": float(np.mean(values))}
            for key, values in draws.items()}
    result["p_minus_e_by_cell"] = {
        f"{cell[0]}_{cell[1]}": {
            name: {"ci95": [float(np.quantile(values, 0.025)),
                            float(np.quantile(values, 0.975))],
                   "mean": float(np.mean(values))}
            for name, values in axes.items()
        } for cell, axes in cell_aux_draws.items()
    }
    return result


def score(data_dir: str, models_dir: str, confirmation_dir: str, out_path: str):
    data, models, confirmation, out = map(Path, (data_dir, models_dir, confirmation_dir, out_path))
    if out.exists():
        raise FileExistsError(out)
    freeze = verify_freeze(str(data / "code_freeze.json"))
    if json.loads((confirmation / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("confirmation and data code freezes differ")
    env = json.loads((confirmation / "environment.json").read_text())
    if env.get("targets_read") is not False:
        raise RuntimeError("target-free confirmation runner reports target access")
    data_audit = json.loads((data / "data_verification.json").read_text())
    if data_audit.get("status") != "PASS":
        raise RuntimeError("full independent data/target audit did not PASS")
    if env.get("input_manifest_sha256") != sha(data / "inputs_manifest_confirmation.json"):
        raise RuntimeError("confirmation input manifest hash mismatch")
    if env.get("development_screen_sha256") != sha(models / "development_screen.json"):
        raise RuntimeError("confirmation is not bound to the development screen")
    if env.get("selected_config_sha256") != sha(models / "selected_config.json"):
        raise RuntimeError("confirmation is not bound to the selected config")
    if env.get("model_results_sha256") != sha(models / "model_results.jsonl"):
        raise RuntimeError("confirmation is not bound to paired model results")
    checksum_rows = {}
    for line in (confirmation / "SHA256SUMS").read_text().splitlines():
        expected_hash, rel = line.split("  ", 1)
        if rel in checksum_rows or sha(confirmation / rel) != expected_hash:
            raise ValueError(f"confirmation checksum failure: {rel}")
        checksum_rows[rel] = expected_hash
    actual_archive_files = {path.relative_to(confirmation).as_posix()
                            for path in confirmation.rglob("*")
                            if path.is_file() and path.name != "SHA256SUMS"}
    if set(checksum_rows) != actual_archive_files:
        raise ValueError("confirmation archive checksum manifest has missing/extra entries")
    screen = json.loads((models / "development_screen.json").read_text())
    config = json.loads((models / "selected_config.json").read_text())
    if screen.get("status") != "DEV_QUALIFIED" or config.get("mode") != "P":
        raise RuntimeError("attempt-002 P did not pass the registered dev gate")
    model_rows = [json.loads(line) for line in (models / "model_results.jsonl").read_text().splitlines()]
    model_meta = {(row["mode"], row["model_seed"]): row for row in model_rows}
    if set(model_meta) != {(mode, seed) for mode in ("E", "P") for seed in MODEL_SEEDS}:
        raise ValueError("paired model result manifest is incomplete or duplicated")
    configured_p = {row["model_seed"]: row for row in config["checkpoints"]}
    if set(configured_p) != set(MODEL_SEEDS):
        raise ValueError("selected P config model seed coverage mismatch")
    for seed in MODEL_SEEDS:
        row = model_meta[("P", seed)]
        selected = configured_p[seed]
        if (selected.get("filename") != f"prefix/{row['checkpoint']}"
                or selected.get("sha256") != row["checkpoint_sha256"]
                or selected.get("thresholds") != row["thresholds"][str(config["selected_depth"])]):
            raise ValueError(f"selected P config does not match model results for seed={seed}")
    for (mode, seed), row in model_meta.items():
        checkpoint = models / mode.lower() / row["checkpoint"]
        digest = sha(checkpoint)
        if digest != row["checkpoint_sha256"]:
            raise ValueError(f"model checkpoint changed after confirmation: {checkpoint}")
        if env.get("checkpoint_hashes", {}).get(f"{mode}_{seed}") != digest:
            raise ValueError(f"confirmation checkpoint hash mismatch: {mode}/{seed}")

    input_manifest = json.loads((data / "inputs_manifest_confirmation.json").read_text())
    target_manifest = json.loads((data / "targets_manifest_confirmation.json").read_text())
    target_by_path = {row["path"]: row for row in target_manifest}
    if len(target_by_path) != len(target_manifest) or len(target_manifest) != len(input_manifest):
        raise ValueError("confirmation target manifest cardinality mismatch")
    input_by_key = {}
    target_by_key = {}
    for item in input_manifest:
        key = (item["seed"], item["nodes"], item["degree"])
        if key in input_by_key:
            raise ValueError(f"duplicate confirmation graph key {key}")
        input_by_key[key] = item
        target_path_rel = item["path"].replace("inputs/", "targets/")
        target_item = target_by_path.get(target_path_rel)
        if target_item is None:
            raise ValueError(f"missing confirmation target manifest row: {target_path_rel}")
        target_by_key[key] = target_item
    if set(input_by_key) != {(seed, n, d) for seed in GRAPH_SEEDS
                             for n, d in PRIMARY_CELLS + OOD_CELLS}:
        raise ValueError("confirmation input grid differs from frozen seeds/cells")

    prediction_manifest = [json.loads(line) for line in
                           (confirmation / "predictions_manifest.jsonl").read_text().splitlines()]
    expected_pred_keys = set()
    for seed, nodes, degree in input_by_key:
        expected_pred_keys.add(("M0", None, seed, nodes, degree))
        for method in ("E", "P"):
            for model_seed in MODEL_SEEDS:
                expected_pred_keys.add((method, model_seed, seed, nodes, degree))
    pred_by_key = {}
    for row in prediction_manifest:
        key = (row["method"], row.get("model_seed"), row["seed"], row["nodes"], row["degree"])
        if key in pred_by_key:
            raise ValueError(f"duplicate confirmation prediction row {key}")
        pred_by_key[key] = row
    if set(pred_by_key) != expected_pred_keys:
        raise ValueError("prediction manifest does not exactly cover methods/seeds/cells")
    expected_pred_files = {row["path"] for row in prediction_manifest}
    actual_pred_files = {path.relative_to(confirmation).as_posix()
                         for path in (confirmation / "predictions").rglob("*.json")}
    if actual_pred_files != expected_pred_files:
        raise ValueError("prediction output files do not match manifest coverage")

    counts_by_key = {}
    audit = {"prediction_files_checked": 0, "m0_exact_target_matches": 0,
             "descriptor_projection_mismatches": 0}
    for input_key, item in input_by_key.items():
        input_path = data / item["path"]
        if sha(input_path) != item["sha256"]:
            raise ValueError(f"confirmation input digest mismatch: {item['path']}")
        _, validated = load_request(input_path)
        target_item = target_by_key[input_key]
        target_path = data / target_item["path"]
        if sha(target_path) != target_item["sha256"]:
            raise ValueError(f"confirmation target digest mismatch: {target_item['path']}")
        target_obj = json.loads(target_path.read_text())
        gold = target_array(target_obj, validated[2], validated[0])
        full_target = {tuple(row) for row in target_obj["accepted"]}
        expected_gold_descriptors = regex_descriptors(full_target)
        if {freeze_value(row) for row in target_obj.get("descriptors", [])} != expected_gold_descriptors:
            raise ValueError(f"gold descriptor projection mismatch: {target_item['path']}")
        cell = (item["nodes"], item["degree"])
        seed = item["seed"]

        methods = [("M0", None)] + [(method, model_seed)
                                     for method in ("E", "P") for model_seed in MODEL_SEEDS]
        for method, model_seed in methods:
            pred_key = (method, model_seed, seed, *cell)
            pred_item = pred_by_key[pred_key]
            pred_path = confirmation / pred_item["path"]
            if sha(pred_path) != pred_item["sha256"]:
                raise ValueError(f"prediction file digest mismatch: {pred_item['path']}")
            output = json.loads(pred_path.read_text())
            pred, accepted = prediction_array(output, validated[2], validated[0])
            c = confusion(pred, gold)
            if method == "M0":
                if accepted != full_target:
                    raise ValueError(f"M0 and independent gold target differ: {pred_item['path']}")
                audit["m0_exact_target_matches"] += 1
            counts_by_key[(method, model_seed, seed, cell)] = c
            audit["prediction_files_checked"] += 1

    timing_rows = [json.loads(line) for line in
                   (confirmation / "timings.jsonl").read_text().splitlines()]
    expected_timing_keys = {(method, model_seed, seed, nodes, degree, rep)
                            for seed, nodes, degree in input_by_key
                            for model_seed in MODEL_SEEDS for rep in range(10)
                            for method in ("M0", "E", "P")}
    timing_by_key = {}
    raw_latency_components = defaultdict(lambda: defaultdict(list))
    for row in timing_rows:
        key = (row["method"], row["model_seed"], row["seed"], row["nodes"], row["degree"], row["rep"])
        if key in timing_by_key:
            raise ValueError(f"duplicate timing row {key}")
        if row.get("full_ns", 0) <= 0:
            raise ValueError(f"invalid full route timing {key}")
        if set(row.get("paired_order", ())) != {"M0", "E", "P"} or row["method"] not in row["paired_order"]:
            raise ValueError(f"invalid paired timing order {key}")
        timing_by_key[key] = row
        route_key = (row["method"], row["model_seed"], row["seed"],
                     (row["nodes"], row["degree"]))
        raw_latency_components[route_key]["full_ns"].append(row["full_ns"])
    if set(timing_by_key) != expected_timing_keys:
        raise ValueError("timing manifest does not exactly cover registered repetitions")
    latency_by_key = {}
    for method, model_seed, seed, nodes, degree, rep in expected_timing_keys:
        key = (method, model_seed, seed, (nodes, degree))
        latency_by_key[key] = float(np.median(raw_latency_components[key]["full_ns"]))

    observed_graph_seeds = sorted({key[0] for key in input_by_key})
    primary_point = {method: macro_metrics(counts_by_key, method, MODEL_SEEDS,
                                           observed_graph_seeds, PRIMARY_CELLS)
                     for method in ("M0", "E", "P")}
    intervals = bootstrap(counts_by_key, latency_by_key,
                          observed_graph_seeds, MODEL_SEEDS)

    per_cell = {method: {} for method in ("M0", "E", "P")}
    for method in ("M0", "E", "P"):
        for cell in PRIMARY_CELLS + OOD_CELLS:
            per_cell[method][f"{cell[0]}_{cell[1]}"] = method_summary(
                counts_by_key, method, MODEL_SEEDS, observed_graph_seeds, cell)

    timings_by_method = defaultdict(list)
    components_by_method = defaultdict(lambda: defaultdict(list))
    for row in timing_rows:
        timings_by_method[row["method"]].append(row["full_ns"])
        for component in ("read_validate_ns", "execution_ns", "tensorize_ns",
                          "model_threshold_ns", "projection_serialize_ns"):
            if component in row:
                components_by_method[row["method"]][component].append(row[component])
    timing_summary = {
        method: {
            "full_route_p50_ns": float(np.median(values)),
            "full_route_p95_ns": float(np.quantile(values, 0.95)),
            "throughput_from_p50_per_second": float(1e9 / np.median(values)),
            "component_medians_ns": {key: float(np.median(rows))
                                     for key, rows in components_by_method[method].items()},
        } for method, values in timings_by_method.items()
    }
    primary_timing = {}
    for method in ("M0", "E", "P"):
        values = [row["full_ns"] for row in timing_rows
                  if row["method"] == method and (row["nodes"], row["degree"]) in PRIMARY_CELLS]
        primary_timing[method] = float(np.median(values))
    speed = {method: primary_timing["M0"] / primary_timing[method]
             for method in ("E", "P")}

    rss = env["process_isolated_peak_rss"]
    p_quality = intervals["p_minus_m0_micro"]["ci95"][0] >= -0.01 and intervals["p_minus_m0_exact"]["ci95"][0] >= -0.01
    p_quality_fail = intervals["p_minus_m0_micro"]["ci95"][1] < -0.01 or intervals["p_minus_m0_exact"]["ci95"][1] < -0.01
    p_speed_pass = intervals["m0_over_p_speed"]["ci95"][0] >= 2.0
    p_speed_fail = intervals["m0_over_p_speed"]["ci95"][1] < 2.0
    p_rss_pass = rss["P"]["peak_rss_platform_units"] <= rss["M0"]["peak_rss_platform_units"]
    if p_quality and p_speed_pass and p_rss_pass:
        h3 = "PASS"
    elif p_quality_fail or p_speed_fail or not p_rss_pass:
        h3 = "FAIL"
    else:
        h3 = "UNCERTAIN"

    aux_exact_ci = intervals["p_minus_e_exact"]["ci95"]
    aux_micro_ci = intervals["p_minus_e_micro"]["ci95"]
    if aux_exact_ci[0] > 0 and aux_micro_ci[0] >= -0.01:
        h_aux = "PASS"
    elif aux_exact_ci[1] <= 0 or aux_micro_ci[1] < -0.01:
        h_aux = "FAIL"
    else:
        h_aux = "UNCERTAIN"
    h_aux_by_cell = {}
    for cell_key, axes in intervals["p_minus_e_by_cell"].items():
        exact_ci, micro_ci = axes["exact"]["ci95"], axes["micro"]["ci95"]
        if exact_ci[0] > 0 and micro_ci[0] >= -0.01:
            status = "PASS"
        elif exact_ci[1] <= 0 or micro_ci[1] < -0.01:
            status = "FAIL"
        else:
            status = "UNCERTAIN"
        h_aux_by_cell[cell_key] = {"status": status,
                                   "exact_difference_ci95": exact_ci,
                                   "micro_f1_difference_ci95": micro_ci}

    import torch
    parameter_counts = {}
    checkpoint_bytes = {}
    for mode in ("E", "P"):
        row = model_meta[(mode, MODEL_SEEDS[0])]
        path = models / mode.lower() / row["checkpoint"]
        checkpoint_bytes[mode] = path.stat().st_size
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        parameter_counts[mode] = sum(int(tensor.numel()) for tensor in checkpoint["state_dict"].values())
    if parameter_counts["E"] != parameter_counts["P"]:
        raise ValueError("endpoint and prefix models have different parameter counts")

    result = {
        "status": "SCORED",
        "H3": h3,
        "H_aux": h_aux,
        "H_aux_by_cell": h_aux_by_cell,
        "H1": "NOT_RUN",
        "H2": "NOT_RUN",
        "historical_failure_cause": "NOT_ESTABLISHED",
        "primary_metrics_macro_cells": primary_point,
        "per_cell_metrics": per_cell,
        "paired_bootstrap_95ci": intervals,
        "timing": timing_summary,
        "median_speed_ratios_m0_over_method": speed,
        "primary_cells_full_route_p50_ns": primary_timing,
        "process_isolated_peak_rss": rss,
        "peak_rss_unit": "KiB (Linux resource.ru_maxrss; platform units otherwise)",
        "checkpoint_bytes_first_seed": checkpoint_bytes,
        "model_parameter_count": parameter_counts,
        "audit": audit,
        "bootstrap": {"draws": BOOT_DRAWS, "seed": BOOT_SEED,
                      "graph_seed_clusters": len(observed_graph_seeds),
                      "model_seed_clusters": len(MODEL_SEEDS)},
        "scope": "synthetic supplied-graph Table-2 path recognition only; not text acquisition or full FAUSTUS agenda semantics",
        "data_and_confirmation_hashes": {
            "data_verification_sha256": sha(data / "data_verification.json"),
            "confirmation_environment_sha256": sha(confirmation / "environment.json"),
            "prediction_manifest_sha256": sha(confirmation / "predictions_manifest.jsonl"),
            "timings_sha256": sha(confirmation / "timings.jsonl"),
        },
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "H3": h3, "H_aux": h_aux,
                      "out": str(out)}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    score(args.data, args.models, args.confirmation, args.out)


if __name__ == "__main__":
    main()
