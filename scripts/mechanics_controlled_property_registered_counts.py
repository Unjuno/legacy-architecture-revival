#!/usr/bin/env python3
"""Verify that the executable config matches frozen sample-count amendments."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())
EXPECTED = {"train": 2000, "development": 200, "confirmation": 500}


def run() -> dict:
    counts = SPEC.get("world_counts_per_seed")
    seeds = SPEC.get("partition_seeds")
    scales = SPEC.get("scales", [])
    pass_counts = counts == EXPECTED
    pass_scales = len(scales) == 2 and all(type(row.get("entities")) is int for row in scales)
    pass_even = pass_scales and all(count % len(scales) == 0 for count in EXPECTED.values())
    pass_seeds = seeds == [11, 22, 33, 44, 55]
    return {
        "status": "PASS_MECHANICS_ONLY" if all((pass_counts, pass_scales, pass_even, pass_seeds)) else "FAIL_MECHANICS",
        "operative_worlds_per_seed": counts,
        "per_scale_world_counts": {key: value // len(scales) for key, value in EXPECTED.items()} if pass_scales else {},
        "cases": {"counts_match_amendments_003_005": pass_counts, "two_registered_scales": pass_scales,
                  "even_scale_allocation": pass_even, "five_registered_seeds": pass_seeds},
        "scope": "machine configuration inspection only; no worlds generated or data labels accessed",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
