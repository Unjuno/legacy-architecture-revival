#!/usr/bin/env python3
"""Isolated peak-RSS worker for one R102 attempt-002 serving method."""
from __future__ import annotations

import argparse
import gc
import json
import resource
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--method", choices=("M0", "E", "P"), required=True)
    ap.add_argument("--models", type=Path)
    args = ap.parse_args()
    rows = json.loads((args.data / "inputs_manifest_confirmation.json").read_text())

    outputs = 0
    if args.method == "M0":
        from experiments.faustus_r102.common import load_request, m0_accepted, output_object
        for item in rows:
            _, validated = load_request(args.data / item["path"])
            output = output_object(m0_accepted(validated))
            json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            outputs += len(output["accepted"])
    else:
        if args.models is None:
            raise ValueError("--models is required for E/P memory measurement")
        import torch
        from experiments.faustus_r102.route import load_model, run_gnn_file
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        screen_rows = [json.loads(line) for line in
                       (args.models / "model_results.jsonl").read_text().splitlines()]
        config = json.loads((args.models / "selected_config.json").read_text())
        depth = int(config["selected_depth"])
        model_rows = [row for row in screen_rows if row["mode"] == args.method]
        if len(model_rows) != len(config["model_seeds"]):
            raise RuntimeError(f"incomplete {args.method} model set")
        for item in model_rows:
            checkpoint = args.models / args.method.lower() / item["checkpoint"]
            model = load_model(checkpoint)
            threshold = item["thresholds"][str(depth)]
            for row in rows:
                output, _ = run_gnn_file(args.data / row["path"], model, depth, threshold)
                outputs += len(output["accepted"])
            del model
            gc.collect()

    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"method": args.method, "graphs": len(rows), "accepted_records_total": outputs,
                      "peak_rss_platform_units": usage, "targets_read": False}, sort_keys=True))


if __name__ == "__main__":
    main()
