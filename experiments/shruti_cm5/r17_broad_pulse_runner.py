#!/usr/bin/env python3
"""Finite project operationalization for the frozen R17 SHRUTI cases."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def run_case(case: dict, parameters: dict) -> dict:
    source = case["input"]
    period = parameters["pi_ticks"]
    if case["id"] == "R17-short":
        return {"emit": source["continuous_active_duration"] >= period}
    if case["id"] == "R17-full":
        active = source["continuous_active_duration"]
        return {"emit": active >= period, "first_emission_tick": period if active >= period else None}
    if case["id"] in {"R17-width-pi", "R17-width-comparable"}:
        return {
            "output_period": source["input_period"],
            "output_width": source["input_width"],
            "n_periods": source["n_periods"],
        }
    raise ValueError(f"unregistered case: {case['id']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    rows = [
        {"case_id": case["id"], "observed": run_case(case, manifest["parameters"])}
        for case in manifest["cases"]
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    print(json.dumps({"cases": len(rows), "output": str(args.output)}))


if __name__ == "__main__":
    main()
