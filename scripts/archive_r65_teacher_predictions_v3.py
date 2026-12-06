#!/usr/bin/env python3
"""Archive v3 development logits from the already-fitted R65 teachers."""
import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/r65_neural_to_rule"))
from model_v3 import QueryMarkedRGCN, collate_queries


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--development", required=True)
    p.add_argument("--teacher-dir", required=True)
    p.add_argument("--config", default="experiments/r65_neural_to_rule/configuration_v3.json")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    dev = read(a.development)
    config = json.loads(Path(a.config).read_text())
    teacher_dir, output = Path(a.teacher_dir), Path(a.output)
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    predictions = []
    metrics = {}
    for seed in config["teacher"]["seeds"]:
        model = QueryMarkedRGCN(hidden=config["teacher"]["width"])
        state = torch.load(teacher_dir / "models" / f"rgcn_seed{seed}.pt", map_location="cpu", weights_only=True)
        model.load_state_dict(state)
        model.eval()
        correct, total, bce_sum = 0, 0, 0.0
        clusters = []
        for row in dev:
            logits = model(*collate_queries([row])[:-1]).detach().cpu().numpy()
            per_query = []
            for query, logit in zip(row["queries"], logits):
                gold = query["answer"] == "TRUE"
                pred = bool(float(logit) >= 0.0)
                prob = float(1.0 / (1.0 + np.exp(-float(logit))))
                right = pred == gold
                correct += int(right);total += 1
                # Stable scalar BCE evaluated from the saved logit.
                bce_sum += float(np.logaddexp(0.0, float(logit)) - float(logit) * int(gold))
                per_query.append({"query_id": query["query_id"], "gold": query["answer"], "logit": float(logit), "probability_true": prob, "prediction": "TRUE" if pred else "FALSE"})
            cluster_accuracy = float(np.mean([q["prediction"] == q["gold"] for q in per_query]))
            clusters.append(cluster_accuracy)
            predictions.append({"cluster_id": row["cluster_id"], "seed": seed, "queries": per_query, "cluster_accuracy": cluster_accuracy})
        metrics[str(seed)] = {"query_accuracy": correct / total, "cluster_accuracy": clusters, "bce": bce_sum / total, "queries": total}
    (output / "predictions.jsonl").write_text("".join(json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n" for x in predictions))
    report = {
        "status": "DEVELOPMENT_TEACHER_ADEQUACY_REPLAY",
        "config_sha256": sha(a.config),
        "development_sha256": sha(a.development),
        "teacher_training_sha256": sha(teacher_dir / "teacher_training.json"),
        "archive_script_sha256": sha(Path(__file__)),
        "model_source_sha256": sha(ROOT / "experiments/r65_neural_to_rule/model_v3.py"),
        "platform": platform.platform(),
        "python": sys.version,
        "torch": torch.__version__,
        "thread_count": torch.get_num_threads(),
        "peak_rss": "NOT_MEASURED",
        "energy": "NOT_MEASURED",
        "per_seed": metrics,
    }
    (output / "metrics.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "accuracy": {s: v["query_accuracy"] for s, v in metrics.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
