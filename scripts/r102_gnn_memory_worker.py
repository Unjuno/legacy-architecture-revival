#!/usr/bin/env python3
"""Process-isolated GNN peak-RSS worker for R102; reads no targets."""
from __future__ import annotations

import argparse
import gc
import json
import resource
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import torch
from experiments.faustus_r102.route import load_model, run_gnn_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--models", required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    data = Path(args.data)
    models = Path(args.models)
    config = json.loads((models / "selected_config.json").read_text())
    rows = [x for x in json.loads((data / "inputs_manifest.json").read_text()) if x["split"] == "confirmation"]
    accepted = 0
    for item in config["checkpoints"]:
        model = load_model(models / item["filename"])
        for row in rows:
            output, _ = run_gnn_file(data / row["path"], model, int(config["selected_depth"]), item["thresholds"])
            accepted += len(output["accepted"])
        del model
        gc.collect()
    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"method": "GNN", "graphs": len(rows),
                      "model_seeds": len(config["checkpoints"]),
                      "accepted_records_total": accepted,
                      "peak_rss_kib": usage, "targets_read": False}))


if __name__ == "__main__":
    main()
