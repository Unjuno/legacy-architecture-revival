#!/usr/bin/env python3
"""Independent NumPy/BFS replay and theory-cluster bootstrap for R85 dev."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
import torch

try:
    from .common import sha_file as locked_sha_file, verify_code_lock
except ImportError:
    from common import sha_file as locked_sha_file, verify_code_lock

SEEDS = (8517, 8529, 8543)
STRATA = ("negative", "positive_depth_1", "positive_depth_2", "positive_depth_3", "positive_depth_4")


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def bfs(edges: list[list[int]], facts: list[int]) -> list[int | None]:
    adjacency = [[] for _ in range(16)]
    for source, target in edges:
        adjacency[source].append(target)
    distances: list[int | None] = [None] * 16
    queue: deque[int] = deque()
    for fact in facts:
        if distances[fact] is None:
            distances[fact] = 0
            queue.append(fact)
    while queue:
        source = queue.popleft()
        assert distances[source] is not None
        for target in adjacency[source]:
            if distances[target] is None:
                distances[target] = distances[source] + 1
                queue.append(target)
    return distances


def np_linear(x: np.ndarray, weights: dict[str, np.ndarray], name: str) -> np.ndarray:
    return x @ weights[f"{name}.weight"].T + weights[f"{name}.bias"]


def load_numpy_state(checkpoint: Path, expected_seed: int) -> dict[str, np.ndarray]:
    payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
    if payload.get("seed") != expected_seed or payload.get("width") != 64 or payload.get("rounds") != 8:
        raise ValueError(f"checkpoint metadata mismatch: {checkpoint}")
    return {name: tensor.detach().cpu().numpy().astype(np.float32, copy=True) for name, tensor in payload["state_dict"].items()}


def numpy_logit(edges: list[list[int]], facts: list[int], target: int, state: dict[str, np.ndarray]) -> float:
    adjacency_in = np.zeros((16, 16), dtype=np.float32)
    adjacency_out = np.zeros_like(adjacency_in)
    for source, destination in edges:
        adjacency_in[destination, source] = 1.0
        adjacency_out[source, destination] = 1.0
    h = np.ones((16, 3), dtype=np.float32)
    h[:, 1] = 0.0
    h[facts, 1] = 1.0
    h[:, 2] = 0.0
    h[target, 2] = 1.0
    for layer in range(8):
        hidden = np_linear(h, state, f"self_layers.{layer}")
        hidden += (adjacency_in @ h) @ state[f"in_layers.{layer}.weight"].T
        hidden += (adjacency_out @ h) @ state[f"out_layers.{layer}.weight"].T
        h = np.maximum(hidden, np.float32(0.0))
    pooled = h[facts].sum(axis=0, dtype=np.float32)
    result = np_linear(pooled[None, :], state, "classifier")
    return float(result[0, 0])


def percentile_ci(values: np.ndarray) -> list[float]:
    ordered = np.sort(values)
    lower_index = math.floor(0.025 * (len(ordered) - 1))
    upper_index = math.floor(0.975 * (len(ordered) - 1))
    return [float(ordered[lower_index]), float(ordered[upper_index])]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", type=Path, required=True)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--code-lock", type=Path, required=True)
    parser.add_argument("--data-audit", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        raise SystemExit(f"refusing existing report path: {args.report}")
    lock = verify_code_lock(args.code_lock)
    if "experiments/r85_gnn_adequacy/verify_dev.py" not in lock:
        raise SystemExit("code lock missing independent prediction verifier")
    training_manifest = json.loads((args.models / "training_manifest.json").read_text(encoding="utf-8"))
    dev_report = json.loads((args.predictions / "dev_report.json").read_text(encoding="utf-8"))
    data_audit = json.loads(args.data_audit.read_text(encoding="utf-8"))
    if training_manifest.get("code_lock_sha256") != locked_sha_file(args.code_lock) or dev_report.get("code_lock_sha256") != locked_sha_file(args.code_lock):
        raise ValueError("data/model/evaluator code lock mismatch")
    if (data_audit.get("status") != "PASS_DATA_AUDIT" or
            data_audit.get("input_hashes", {}).get("dev.jsonl") != locked_sha_file(args.dev) or
            data_audit.get("code_lock_sha256") != locked_sha_file(args.code_lock) or
            training_manifest.get("data_audit_sha256") != locked_sha_file(args.data_audit) or
            dev_report.get("data_audit_sha256") != locked_sha_file(args.data_audit)):
        raise ValueError("data-audit integrity mismatch")
    manifest_runs = {item.get("seed"): item for item in training_manifest.get("runs", [])}
    if set(manifest_runs) != set(SEEDS):
        raise ValueError("training manifest does not contain exactly the registered seeds")
    for folder in (args.models, args.predictions):
        sum_path = folder / "SHA256SUMS"
        if not sum_path.is_file():
            raise ValueError(f"missing artifact checksum file: {sum_path}")
        seen = set()
        for line in sum_path.read_text(encoding="utf-8").splitlines():
            expected, name = line.split("  ", 1)
            if name in seen or name == "SHA256SUMS":
                raise ValueError(f"duplicate/recursive checksum entry in {sum_path}")
            seen.add(name)
            target = folder / name
            if not target.is_file() or sha_file(target) != expected:
                raise ValueError(f"artifact checksum mismatch: {target}")
        actual = {path.name for path in folder.iterdir() if path.is_file() and path.name != "SHA256SUMS"}
        if seen != actual:
            raise ValueError(f"artifact checksum coverage mismatch: {folder}")
    theories = [json.loads(line) for line in args.dev.read_text(encoding="utf-8").splitlines()]
    if len(theories) != 1000:
        raise ValueError("expected exactly 1000 development theories")
    errors = []
    per_seed_theory_accuracy: dict[int, np.ndarray] = {}
    per_seed_strata: dict[int, dict[str, dict[str, int]]] = {}
    prediction_hashes = {}
    for seed in SEEDS:
        path = args.predictions / f"dev_predictions_seed_{seed}.jsonl"
        checkpoint = args.models / f"seed_{seed}.pt"
        if manifest_runs[seed].get("checkpoint") != checkpoint.name or manifest_runs[seed].get("checkpoint_sha256") != sha_file(checkpoint):
            raise ValueError(f"checkpoint checksum mismatch against training manifest for seed {seed}")
        saved = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if len(saved) != 32_000:
            raise ValueError(f"wrong prediction row count for seed {seed}: {len(saved)}")
        prediction_hashes[str(seed)] = sha_file(path)
        state = load_numpy_state(checkpoint, seed)
        theory_values = []
        strata: dict[str, dict[str, int]] = {name: {"correct": 0, "total": 0} for name in STRATA}
        cursor = 0
        for theory in theories:
            graph_correct = graph_total = 0
            for stratum in sorted(theory["queries_by_stratum"]):
                for query in theory["queries_by_stratum"][stratum]:
                    row = saved[cursor]
                    cursor += 1
                    if row.get("seed") != seed or row.get("theory_id") != theory["theory_id"] or row.get("query_id") != query["query_id"] or row.get("stratum") != stratum:
                        raise ValueError(f"prediction identity/order mismatch seed={seed} row={cursor-1}")
                    distances = bfs(theory["edges"], query["facts"])
                    distance = distances[query["target"]]
                    oracle_label = int(distance is not None)
                    if query.get("label") != oracle_label or query.get("shortest_depth") != distance:
                        raise ValueError(f"independent BFS mismatch {theory['theory_id']}/{query['query_id']}")
                    expected_stratum = "negative" if distance is None else f"positive_depth_{distance}"
                    if stratum != expected_stratum or query.get("stratum") != expected_stratum:
                        raise ValueError(f"BFS stratum mismatch {theory['theory_id']}/{query['query_id']}")
                    logit = numpy_logit(theory["edges"], query["facts"], query["target"], state)
                    prediction = int(logit >= 0.0)
                    if prediction != row.get("prediction"):
                        errors.append({"seed": seed, "theory_id": theory["theory_id"], "query_id": query["query_id"], "runner": row.get("prediction"), "numpy": prediction, "runner_logit": row.get("logit"), "numpy_logit": logit})
                    elif not np.isclose(logit, row.get("logit"), rtol=1e-5, atol=2e-5):
                        errors.append({"seed": seed, "theory_id": theory["theory_id"], "query_id": query["query_id"], "logit_error": abs(logit-row.get("logit", 0.0))})
                    cell = strata[stratum]
                    cell["correct"] += int(prediction == oracle_label)
                    cell["total"] += 1
                    graph_correct += int(prediction == oracle_label)
                    graph_total += 1
            theory_values.append(graph_correct / graph_total)
        per_seed_theory_accuracy[seed] = np.asarray(theory_values, dtype=np.float64)
        per_seed_strata[seed] = strata
    if errors:
        raise ValueError(f"prediction replay failed on {len(errors)} rows; first={errors[0]}")

    rng = np.random.default_rng(85001)
    draws = rng.integers(0, 1000, size=(10_000, 1000), endpoint=False)
    bootstrap: dict[str, list[float]] = {}
    accuracy: dict[str, float] = {}
    for seed in SEEDS:
        values = per_seed_theory_accuracy[seed]
        accuracy[str(seed)] = float(values.mean())
        bootstrap[str(seed)] = percentile_ci(values[draws].mean(axis=1))
    seed_mean_per_theory = np.mean(np.stack([per_seed_theory_accuracy[seed] for seed in SEEDS]), axis=0)
    bootstrap["seed_macro_mean"] = percentile_ci(seed_mean_per_theory[draws].mean(axis=1))
    seed_stratum_summary = {
        str(seed): {name: {**cell, "accuracy": cell["correct"] / cell["total"]} for name, cell in per_seed_strata[seed].items()}
        for seed in SEEDS
    }
    gate_pass = all(accuracy[str(seed)] >= 0.95 and all(seed_stratum_summary[str(seed)][name]["accuracy"] >= 0.90 for name in STRATA) for seed in SEEDS)
    report = {
        "status": "PASS_INDEPENDENT_NUMPY_BFS_REPLAY",
        "adequacy_decision": "COMPARATOR_ADEQUACY_PASS" if gate_pass else "FAIL_COMPARATOR_ADEQUACY",
        "H3_confirmation": "NOT_RUN",
        "dev_sha256": sha_file(args.dev),
        "prediction_sha256": prediction_hashes,
        "prediction_replay_mismatches": 0,
        "data_label_mismatches": 0,
        "accuracy_by_seed": accuracy,
        "accuracy_cluster_bootstrap_95_ci": bootstrap,
        "stratum_accuracy_by_seed": seed_stratum_summary,
        "bootstrap": {"replicates": 10_000, "seed": 85001, "unit": "theory; all its 32 queries stay together", "quantiles": "sorted percentile index floor(p*(R-1))"},
        "gate": {"overall_per_seed": 0.95, "stratum_per_seed": 0.90, "candidate_pass": gate_pass},
        "note": "Adequacy only. No marker-vs-GNN confirmation, efficiency result, or R84 failure-cause inference.",
    }
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
