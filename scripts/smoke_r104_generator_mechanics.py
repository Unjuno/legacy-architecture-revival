#!/usr/bin/env python3
"""In-memory generator/oracle mechanics fixture; writes no corpus rows."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for candidate in (ROOT, ROOT / "scripts"):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from experiments.r104_role_aware_pooling.generate_fit import build_cluster
from verify_r104_fit_generation import verify_cluster


def main() -> None:
    manifest = json.loads((ROOT / "experiments/r104_role_aware_pooling/template_manifest_v3.json").read_text())
    indices = (0, 1, 23, 24, 47, 48, 11999)
    verified = 0
    for index in indices:
        first = build_cluster(index, manifest)
        second = build_cluster(index, manifest)
        if json.dumps(first, sort_keys=True) != json.dumps(second, sort_keys=True):
            raise AssertionError(f"non-deterministic cluster {index}")
        errors = verify_cluster(first, manifest)
        if errors:
            raise AssertionError(f"independent audit failed cluster {index}: {errors}")
        verified += 1
    print(json.dumps({
        "status": "PASS_DATA_FREE_GENERATOR_ORACLE_MECHANICS",
        "fixture_cluster_indices": list(indices),
        "independently_verified_clusters": verified,
        "repeat_constructions_byte_equivalent": True,
        "dataset_rows_written": 0,
        "model_or_tokenizer_inference": False,
        "scope": "in-memory synthetic clusters only; independent nested-loop oracle",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
