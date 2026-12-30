#!/usr/bin/env python3
"""Fresh-process five-thread paired full-route sensitivity measurement."""
from __future__ import annotations
import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import torch
from experiments.faustus_r102.route import load_model, run_gnn_file, run_m0_file

MODEL_SEEDS = (94001, 94003, 94007, 94009, 94011)
CELLS_IN = {(256, 2), (256, 8), (800, 2), (800, 8)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--models", required=True)
    args = parser.parse_args()
    torch.set_num_threads(5)
    torch.set_num_interop_threads(5)
    data, models = Path(args.data), Path(args.models)
    config = json.loads((models / "selected_config.json").read_text())
    if tuple(row["model_seed"] for row in config["checkpoints"]) != MODEL_SEEDS:
        raise RuntimeError("registered model seed mismatch")
    rows = [x for x in json.loads((data / "inputs_manifest.json").read_text())
            if x["split"] == "confirmation" and (x["nodes"], x["degree"]) in CELLS_IN]
    samples = {"M0": [], "GNN": []}
    for ckpt in config["checkpoints"]:
        model = load_model(models / ckpt["filename"])
        for item in rows:
            path = data / item["path"]
            run_m0_file(path)
            run_gnn_file(path, model, int(config["selected_depth"]), ckpt["thresholds"])
            for rep in range(5):
                order = ("M0", "GNN") if (rep + item["seed"] + ckpt["model_seed"]) % 2 == 0 else ("GNN", "M0")
                for method in order:
                    if method == "M0":
                        _, timing = run_m0_file(path)
                    else:
                        _, timing = run_gnn_file(path, model, int(config["selected_depth"]), ckpt["thresholds"])
                    samples[method].append(timing["full_ns"])
        del model
    m0, gnn = statistics.median(samples["M0"]), statistics.median(samples["GNN"])
    print(json.dumps({"threads_intra": torch.get_num_threads(),
                      "threads_inter": torch.get_num_interop_threads(),
                      "graphs_per_model": len(rows), "repetitions_per_graph_model": 5,
                      "m0_p50_ns": m0, "gnn_p50_ns": gnn,
                      "m0_over_gnn_p50": m0 / gnn,
                      "scope": "descriptive five-thread sensitivity; excluded from primary gates"}))

if __name__ == "__main__":
    main()
