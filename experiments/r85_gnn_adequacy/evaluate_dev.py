#!/usr/bin/env python3
"""One-shot R85 dev scoring for frozen checkpoints; no tuning or selection."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import time
import traceback
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

import torch

try:
    from .model import QueryReachabilityGNN
    from .common import sha_file, verify_code_lock
except ImportError:
    from model import QueryReachabilityGNN
    from common import sha_file, verify_code_lock


SEEDS = (8517, 8529, 8543)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def tensors(theory: dict):
    adjacency_in = torch.zeros((16, 16), dtype=torch.float32)
    adjacency_out = torch.zeros_like(adjacency_in)
    if theory["edges"]:
        sources = torch.tensor([edge[0] for edge in theory["edges"]], dtype=torch.long)
        targets = torch.tensor([edge[1] for edge in theory["edges"]], dtype=torch.long)
        adjacency_in[targets, sources] = 1.0
        adjacency_out[sources, targets] = 1.0
    records = []
    groups = theory["queries_by_stratum"]
    for stratum in sorted(groups):
        for query in groups[stratum]:
            facts = torch.zeros(16, dtype=torch.float32)
            facts[query["facts"]] = 1.0
            target = torch.zeros(16, dtype=torch.float32)
            target[query["target"]] = 1.0
            records.append((query, adjacency_in, adjacency_out, facts, target))
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", type=Path, required=True)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--code-lock", type=Path, required=True)
    parser.add_argument("--data-audit", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing existing output path: {args.out}")
    lock = verify_code_lock(args.code_lock)
    if "experiments/r85_gnn_adequacy/evaluate_dev.py" not in lock:
        raise SystemExit("code lock missing development evaluator")
    training_manifest = json.loads((args.models / "training_manifest.json").read_text(encoding="utf-8"))
    data_audit = json.loads(args.data_audit.read_text(encoding="utf-8"))
    if training_manifest.get("code_lock_sha256") != sha_file(args.code_lock):
        raise ValueError("model training lock differs from evaluator lock")
    if (data_audit.get("status") != "PASS_DATA_AUDIT" or
            data_audit.get("input_hashes", {}).get("dev.jsonl") != sha_file(args.dev) or
            data_audit.get("code_lock_sha256") != sha_file(args.code_lock) or
            training_manifest.get("data_audit_sha256") != sha_file(args.data_audit)):
        raise ValueError("independent data audit absent, failed, or for different dev/model inputs")
    manifest_runs = {item.get("seed"): item for item in training_manifest.get("runs", [])}
    if set(manifest_runs) != set(SEEDS):
        raise ValueError("training manifest does not contain exactly the registered seeds")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    rows = read_jsonl(args.dev)
    if len(rows) != 1000 or any(row.get("split") != "dev" for row in rows):
        raise ValueError("dev scorer requires exactly the registered development split")
    args.out.mkdir(parents=True)
    progress_path = args.out / "evaluation_progress.json"
    progress = {
        "status": "DEV_SCORING_IN_PROGRESS",
        "dev_sha256": sha_file(args.dev),
        "code_lock_sha256": sha_file(args.code_lock),
        "data_audit_sha256": sha_file(args.data_audit),
        "completed_seeds": [],
        "pending_seeds": list(SEEDS),
        "warning": "Partial dev scores are preserved but must not be interpreted as an adjudicated result.",
    }
    progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summaries = []
    started = time.perf_counter()
    for seed in SEEDS:
        try:
            summary = score_seed(seed, rows, args.models, args.out, manifest_runs, args.code_lock, args.data_audit)
            summaries.append(summary)
            progress["completed_seeds"].append({"seed": seed, "prediction_sha256": summary["prediction_sha256"], "accuracy": summary["accuracy"]})
            progress["pending_seeds"].remove(seed)
            progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        except Exception as exc:
            progress.update({"status": "DEV_SCORING_FAILED_PARTIAL_DO_NOT_USE", "failed_seed": seed,
                             "error_type": type(exc).__name__, "error": str(exc), "traceback": traceback.format_exc()})
            progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            raise
    elapsed = time.perf_counter() - started
    report = {
        "status": "DEV_PREDICTIONS_UNADJUDICATED",
        "dev_sha256": sha_file(args.dev),
        "dev_theories": len(rows),
        "code_lock_sha256": sha_file(args.code_lock),
        "data_audit_sha256": sha_file(args.data_audit),
        "dev_wall_seconds_all_seeds": elapsed,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "seeds": summaries,
        "adequacy_gate": {"overall_per_seed_minimum": 0.95, "stratum_per_seed_minimum": 0.90,
                          "candidate_pass": all(item["accuracy"] >= 0.95 and all(cell["accuracy"] >= 0.90 for cell in item["strata"].values()) for item in summaries)},
        "note": "Independent audit/bootstrap required before interpreting gate; this scorer does not tune or select a model.",
    }
    progress.update({"status": "DEV_PREDICTIONS_UNADJUDICATED", "pending_seeds": []})
    progress_path.write_text(json.dumps(progress, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.out / "dev_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sums = []
    for path in sorted(args.out.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS":
            sums.append(f"{sha_file(path)}  {path.name}")
    (args.out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "dev_theories": len(rows), "seed_accuracy": {str(row["seed"]): row["accuracy"] for row in summaries}, "candidate_pass": report["adequacy_gate"]["candidate_pass"]}, indent=2))


def score_seed(seed: int, rows: list[dict], models_dir: Path, out_dir: Path,
               manifest_runs: dict, code_lock: Path, data_audit: Path) -> dict:
    checkpoint = models_dir / f"seed_{seed}.pt"
    if manifest_runs[seed].get("checkpoint") != checkpoint.name or manifest_runs[seed].get("checkpoint_sha256") != sha_file(checkpoint):
        raise ValueError(f"checkpoint checksum mismatch against training manifest for seed {seed}")
    payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
    if payload.get("seed") != seed or payload.get("width") != 64 or payload.get("rounds") != 8:
        raise ValueError(f"checkpoint metadata mismatch for seed {seed}")
    model = QueryReachabilityGNN()
    model.load_state_dict(payload["state_dict"], strict=True)
    model.eval()
    prediction_lines = []
    theory_metrics = []
    totals: dict[str, list[int]] = {}
    overall_correct = overall_total = 0
    with torch.inference_mode():
        for theory in rows:
            theory_correct = theory_total = 0
            strata: dict[str, list[int]] = {}
            for query, adjacency_in, adjacency_out, facts, target in tensors(theory):
                logit = model(adjacency_in.unsqueeze(0), adjacency_out.unsqueeze(0), facts.unsqueeze(0), target.unsqueeze(0)).item()
                prediction = int(logit >= 0.0)
                correct = int(prediction == query["label"])
                prediction_lines.append({"seed": seed, "theory_id": theory["theory_id"], "query_id": query["query_id"],
                                         "stratum": query["stratum"], "gold": query["label"], "prediction": prediction, "logit": logit})
                cell = strata.setdefault(query["stratum"], [0, 0])
                cell[0] += correct
                cell[1] += 1
                theory_correct += correct
                theory_total += 1
                overall_correct += correct
                overall_total += 1
            for name, values in strata.items():
                total = totals.setdefault(name, [0, 0])
                total[0] += values[0]
                total[1] += values[1]
            theory_metrics.append({"theory_id": theory["theory_id"], "correct": theory_correct, "total": theory_total, "accuracy": theory_correct / theory_total})
    prediction_path = out_dir / f"dev_predictions_seed_{seed}.jsonl"
    prediction_path.write_text("".join(json.dumps(line, sort_keys=True, separators=(",", ":")) + "\n" for line in prediction_lines), encoding="utf-8")
    return {"seed": seed, "checkpoint_sha256": sha_file(checkpoint), "prediction_path": prediction_path.name,
            "prediction_sha256": sha_file(prediction_path), "correct": overall_correct, "total": overall_total,
            "accuracy": overall_correct / overall_total,
            "strata": {name: {"correct": value[0], "total": value[1], "accuracy": value[0] / value[1]} for name, value in sorted(totals.items())},
            "theory_metrics": theory_metrics}


if __name__ == "__main__":
    main()
