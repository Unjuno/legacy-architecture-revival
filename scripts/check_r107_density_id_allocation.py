#!/usr/bin/env python3
"""Data-free check for balanced per-split density slots and unique graph IDs."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r107 import auditor, generator


def run() -> dict:
    assert generator.REGISTERED_GENERATION_ENABLED is False
    starts = {"fit": 307011, "dev": 307101, "confirm": 307201}
    counts, ids = {}, set()
    checked = 0
    for split, first_seed in starts.items():
        counts[split] = {"sparse": 0, "dense": 0}
        for ordinal in range(20):
            seed = first_seed + ordinal
            for index in range(25):
                generator_density = generator.density_for_id(split, seed, index)
                audit_density = "sparse" if (index + ordinal) % 2 == 0 else "dense"
                assert generator_density == audit_density
                counts[split][generator_density] += 1
                uid = f"{split}/{seed}/{index}"
                assert uid not in ids
                ids.add(uid)
                checked += 1
        assert counts[split] == {"sparse": 250, "dense": 250}

    # The independent protocol-shape audit must reject a density/ID mismatch.
    record = {
        "schema": "r107-graph-v1", "node_count": 80,
        "primitive_facts": [list(auditor._fact_from_noise_index(i)) for i in range(160)],
        "marker_origins": [[f"m{i:02d}", i] for i in range(12)],
        "candidate_targets": list(range(12, 28)), "density": "dense", "split": "fit",
        "cluster_root_seed": 307011, "graph_index": 0, "graph_uid": "fit/307011/0",
    }
    try:
        auditor.audit_protocol_shape(record, allow_prototype_identity=True)
    except ValueError as error:
        assert "density" in str(error)
    else:
        raise AssertionError("density/ID mismatch was accepted")
    valid_prototype = dict(record)
    valid_prototype["density"] = "sparse"
    valid_prototype["primitive_facts"] = [list(auditor._fact_from_noise_index(i)) for i in range(160)]
    try:
        auditor.audit_protocol_shape(valid_prototype)
    except ValueError as error:
        assert "no registered R107 seed namespace is active" in str(error)
    else:
        raise AssertionError("prototype record passed normal auditor validation without opt-in")
    return {
        "status": "PASS_MECHANICS_ONLY",
        "rule": "sparse iff (graph_index + cluster_ordinal) % 2 == 0",
        "records_checked_arithmetically": checked,
        "unique_graph_ids": len(ids),
        "per_split_density_counts": counts,
        "mismatched_density_rejected": True,
        "prototype_rejected_without_explicit_audit_flag": True,
        "registered_generation_enabled": generator.REGISTERED_GENERATION_ENABLED,
        "records_or_labels_generated": 0,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
