#!/usr/bin/env python3
"""Replay-bound paired accuracy and full-path throughput estimators.

Registered estimates are derived only after exact-hash prediction, extraction,
and timing replay reports pass. Bootstrap samples five seeds, then paired whole
world/KB clusters, retaining all query rows and raw full-path timing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

SEEDS = (11, 22, 33, 44, 55)
REPLICATES = 10_000
BOOTSTRAP_SEEDS = {"H1": 910007, "H2": 910009, "H3": 910007}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(row)
    return rows


def world_answer(world: dict, query_id: str) -> str:
    for query, answer in zip(world["inputs"]["questions"], world["annotations"]["answers"], strict=True):
        if query.get("query_id") == query_id:
            return answer["answer"]
    raise ValueError(f"query_not_found:{query_id}")


def replay_gate(path: Path, status: str, expected: dict[str, str], partition: str, routes: list[str]) -> dict:
    report = read_json(path)
    if report.get("status") != "PASS" or report.get("partition") != partition:
        raise ValueError(f"{status}_replay_not_pass_or_partition_mismatch")
    if report.get("expected_routes") != routes:
        raise ValueError(f"{status}_replay_route_mismatch")
    for key, digest in expected.items():
        if report.get(key) != digest:
            raise ValueError(f"{status}_replay_hash_mismatch:{key}")
    return report


def _bootstrap(left: dict[int, dict[str, tuple[int, int]]],
               right: dict[int, dict[str, tuple[int, int]]], *,
               family: str, endpoint: str) -> tuple[list[float], str, np.ndarray]:
    """Paired seed/world bootstrap. Pairs are (correct, query count) or (answers, ns)."""
    ids_by_seed = {seed: sorted(left[seed]) for seed in SEEDS}
    for seed in SEEDS:
        if not ids_by_seed[seed] or ids_by_seed[seed] != sorted(right[seed]):
            raise ValueError(f"paired_cluster_inventory_mismatch:{seed}:{endpoint}")
    sizes = {len(ids) for ids in ids_by_seed.values()}
    if len(sizes) != 1:
        raise ValueError(f"unequal_cluster_count:{endpoint}")
    cluster_count = next(iter(sizes))
    left_num = np.zeros((5, cluster_count, 1), dtype=np.float64)
    left_den = np.zeros_like(left_num)
    right_num = np.zeros_like(left_num)
    right_den = np.zeros_like(left_num)
    for si, seed in enumerate(SEEDS):
        for ci, world_id in enumerate(ids_by_seed[seed]):
            left_num[si, ci, 0], left_den[si, ci, 0] = left[seed][world_id]
            right_num[si, ci, 0], right_den[si, ci, 0] = right[seed][world_id]
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEEDS[family]))
    draws = np.empty((REPLICATES, 1), dtype=np.float64)
    cursor = 0
    # Match the frozen vectorized PCG64 draw schedule (32-replicate chunks).
    while cursor < REPLICATES:
        size = min(32, REPLICATES - cursor)
        sampled_seeds = rng.integers(0, 5, size=(size, 5))
        sampled_clusters = rng.integers(0, cluster_count, size=(size, 5, cluster_count))
        li = left_num[sampled_seeds[:, :, None], sampled_clusters, :].sum(axis=2)
        ld = left_den[sampled_seeds[:, :, None], sampled_clusters, :].sum(axis=2)
        ri = right_num[sampled_seeds[:, :, None], sampled_clusters, :].sum(axis=2)
        rd = right_den[sampled_seeds[:, :, None], sampled_clusters, :].sum(axis=2)
        if (ld <= 0).any() or (rd <= 0).any():
            raise ValueError(f"bootstrap_zero_denominator:{endpoint}")
        if endpoint == "accuracy_difference":
            seed_values = ri / rd - li / ld
        elif endpoint == "throughput_ratio":
            seed_values = (ri / rd) / (li / ld)
        else:
            raise ValueError(endpoint)
        draws[cursor:cursor + size, 0] = seed_values.mean(axis=1)[:, 0]
        cursor += size
    return np.quantile(draws[:, 0], [0.025, 0.975]).tolist(), hashlib.sha256(draws.tobytes()).hexdigest(), draws


def derive(worlds_path: Path, predictions_path: Path, extractions_path: Path, timing_path: Path,
           prediction_replay_path: Path, extraction_replay_path: Path, timing_replay_path: Path,
           *, partition: str, routes: list[str]) -> dict:
    hashes = {"worlds": sha256(worlds_path), "predictions": sha256(predictions_path),
              "extractions": sha256(extractions_path), "timing_records": sha256(timing_path)}
    pred_replay = replay_gate(prediction_replay_path, "prediction", {
        "worlds_path_sha256": hashes["worlds"], "predictions_path_sha256": hashes["predictions"]}, partition, routes)
    extraction = read_json(extraction_replay_path)
    if (extraction.get("status") != "PASS" or extraction.get("worlds_sha256") != hashes["worlds"]
            or extraction.get("extractions_sha256") != hashes["extractions"] or extraction.get("expected_routes") != routes):
        raise ValueError("extraction_replay_not_pass_or_hash_mismatch")
    timing_replay = replay_gate(timing_replay_path, "timing", {
        "worlds_path_sha256": hashes["worlds"], "timing_records_sha256": hashes["timing_records"]}, partition, routes)

    worlds = read_jsonl(worlds_path)
    predictions = read_jsonl(predictions_path)
    timings = read_jsonl(timing_path)
    world_map = {world["world_id"]: world for world in worlds}
    correct = defaultdict(lambda: [0, 0])
    cluster_correct = defaultdict(lambda: [0, 0])
    elapsed = defaultdict(lambda: [0, 0])
    cluster_elapsed = defaultdict(lambda: [0, 0])
    for row in predictions:
        world = world_map[row["world_id"]]
        route, cell, seed, wid = row["route"], str(row.get("cell", "all")), int(world["seed"]), world["world_id"]
        value = int(row["answer"] == world_answer(world, row["query_id"]))
        correct[(route, cell, seed)][0] += value; correct[(route, cell, seed)][1] += 1
        cluster_correct[(route, cell, seed, wid)][0] += value; cluster_correct[(route, cell, seed, wid)][1] += 1
    for row in timings:
        world = world_map[row["world_id"]]
        route, cell, seed, wid = row["route"], str(row.get("cell", "all")), int(world["seed"]), world["world_id"]
        wall, answers = int(row["elapsed_wall_ns"]), int(row["answer_count"])
        elapsed[(route, cell, seed)][0] += wall; elapsed[(route, cell, seed)][1] += answers
        cluster_elapsed[(route, cell, seed, wid)][0] += wall; cluster_elapsed[(route, cell, seed, wid)][1] += answers

    estimates = {}
    def accuracy_pair(label: str, left_route: str, right_route: str, cells: list[str], family: str) -> None:
        result = {}
        for cell in cells:
            left, right = {s: {} for s in SEEDS}, {s: {} for s in SEEDS}
            per_seed = {left_route: [], right_route: []}
            for seed in SEEDS:
                for route, target in ((left_route, left), (right_route, right)):
                    total = correct.get((route, cell, seed))
                    if not total or total[1] <= 0:
                        raise ValueError(f"accuracy_coverage_missing:{route}:{cell}:{seed}")
                    per_seed[route].append(total[0] / total[1])
                    for world in worlds:
                        if world["seed"] != seed or world["partition"] != partition:
                            continue
                        value = cluster_correct.get((route, cell, seed, world["world_id"]))
                        if value:
                            target[seed][world["world_id"]] = tuple(value)
            ci, draw_hash, _ = _bootstrap(left, right, family=family, endpoint="accuracy_difference")
            differences = [per_seed[right_route][i] - per_seed[left_route][i] for i in range(5)]
            result[cell] = {"seed_accuracy": per_seed,
                            "mean_accuracy": {route: float(np.mean(per_seed[route])) for route in per_seed},
                            "difference_right_minus_left": float(np.mean(differences)),
                            "difference_ci_95": ci, "difference_draw_sha256": draw_hash,
                            "interval_scope": "paired 5-seed then whole-world/KB bootstrap; queries retained"}
        estimates[label] = result

    if {"A", "B"} <= set(routes):
        accuracy_pair("H1_B_minus_A", "A", "B", ["all"], "H1")
    if {"C", "D"} <= set(routes):
        accuracy_pair("H2_C_minus_D", "D", "C", ["1", "4", "16"], "H2")
    if {"E", "G"} <= set(routes):
        for scale, cells in ((16, ["1", "4", "16"]), (64, ["1", "16", "64"])):
            accuracy_pair(f"H3_E_minus_G_scale_{scale}", "G", "E", cells, "H3")

    def speed_pair(label: str, left_route: str, right_route: str, cells: list[str], family: str) -> None:
        result = {}
        for cell in cells:
            left, right = {s: {} for s in SEEDS}, {s: {} for s in SEEDS}
            seed_rates = {left_route: [], right_route: []}
            seed_ratios = []
            for seed in SEEDS:
                for route, target in ((left_route, left), (right_route, right)):
                    total = elapsed.get((route, cell, seed))
                    if not total or total[0] <= 0 or total[1] <= 0:
                        raise ValueError(f"timing_coverage_missing:{route}:{cell}:{seed}")
                    seed_rates[route].append(total[1] * 1e9 / total[0])
                    for world in worlds:
                        if world["seed"] != seed or world["partition"] != partition:
                            continue
                        value = cluster_elapsed.get((route, cell, seed, world["world_id"]))
                        if value:
                            # (expected answers, full-path wall nanoseconds)
                            target[seed][world["world_id"]] = (value[1], value[0])
                seed_ratios.append(seed_rates[right_route][-1] / seed_rates[left_route][-1])
            ci, draw_hash, _ = _bootstrap(left, right, family=family, endpoint="throughput_ratio")
            result[cell] = {"mean_throughput_answers_per_second": {r: float(np.mean(v)) for r, v in seed_rates.items()},
                            "paired_speed_ratio_right_over_left": float(np.mean(seed_ratios)),
                            "paired_speed_ratio_ci_95": ci, "ratio_draw_sha256": draw_hash,
                            "per_seed_ratio": seed_ratios}
        estimates[label] = result

    if {"C", "D"} <= set(routes):
        speed_pair("H2_C_over_D_speed", "D", "C", ["1", "4", "16"], "H2")
    if {"E", "G"} <= set(routes):
        for scale, cells in ((16, ["1", "4", "16"]), (64, ["1", "16", "64"])):
            speed_pair(f"H3_E_over_G_speed_scale_{scale}", "G", "E", cells, "H3")

    return {"status": "PASS", "partition": partition, "routes": routes, "estimands": estimates,
            "prediction_replay_sha256": sha256(prediction_replay_path),
            "extraction_replay_sha256": sha256(extraction_replay_path),
            "timing_replay_sha256": sha256(timing_replay_path), "input_hashes": hashes,
            "bootstrap": {"method": "PCG64; seed then paired whole-world/KB clusters", "replicates": REPLICATES,
                          "seeds_by_family": BOOTSTRAP_SEEDS},
            "prediction_replay_correct_count": pred_replay.get("correct_count"),
            "timing_replay_group_count": timing_replay.get("timing_record_count"),
            "scope": "Replay-bound estimators. A separate slow-reference fixture and independent source audit remain required before registered inference."}


def main() -> int:
    parser = argparse.ArgumentParser()
    for name in ("worlds", "predictions", "extractions", "timing-records", "prediction-replay", "extraction-replay", "timing-replay", "report"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--partition", required=True, choices=("development", "confirmation"))
    parser.add_argument("--routes", required=True, help="Comma-separated exact route inventory")
    args = parser.parse_args()
    routes = [item.strip() for item in args.routes.split(",") if item.strip()]
    if not routes or len(set(routes)) != len(routes):
        parser.error("routes must be nonempty and unique")
    try:
        report = derive(args.worlds, args.predictions, args.extractions, args.timing_records, args.prediction_replay,
                        args.extraction_replay, args.timing_replay, partition=args.partition, routes=routes)
    except Exception as exc:
        report = {"status": "FAIL", "error": f"{type(exc).__name__}:{exc}", "partition": args.partition, "routes": routes}
    if args.report.exists():
        parser.error(f"refusing to overwrite report: {args.report}")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "error": report.get("error"),
                      "estimand_groups": len(report.get("estimands", {}))}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
