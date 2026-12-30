#!/usr/bin/env python3
"""Process-isolated M0 peak-RSS worker for R102; reads no targets."""
from __future__ import annotations

import argparse
import json
import resource
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r102.common import load_request, m0_accepted, output_object


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    args = parser.parse_args()
    root = Path(args.data)
    rows = [x for x in json.loads((root / "inputs_manifest.json").read_text()) if x["split"] == "confirmation"]
    outputs = 0
    for row in rows:
        _, validated = load_request(root / row["path"])
        output = output_object(m0_accepted(validated))
        json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        outputs += len(output["accepted"])
    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({"method": "M0", "graphs": len(rows), "accepted_records_total": outputs,
                      "peak_rss_kib": usage, "targets_read": False}))


if __name__ == "__main__":
    main()
