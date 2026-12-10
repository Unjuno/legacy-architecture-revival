#!/usr/bin/env python3
"""Data-free mechanics check for the fit/dev candidate distribution reporter."""
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r107 import auditor, label_distribution

spec = importlib.util.spec_from_file_location(
    "check_r107_independent_auditor", ROOT / "scripts/check_r107_independent_auditor.py"
)
mechanics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mechanics)


def run() -> dict:
    record, manifest = mechanics.hand_authored_manifest_fixture()
    summary = label_distribution.summarize_fit_dev_records([(record, manifest)], allow_nonregistered_fixture=True)
    assert summary["query_tuples"] == 1056
    assert all(summary["witness_only_candidate_bit_counts"][name] >= 1 for name in auditor.CLASS_ORDER)
    assert sum(summary["witness_only_candidate_bit_counts"].values()) == 6
    assert sum(summary["full_candidate_bit_counts"].values()) >= sum(
        summary["witness_only_candidate_bit_counts"].values()
    )
    # Confirmation must be rejected before any candidate labels/counts are computed.
    confirm = dict(record)
    confirm["split"] = "confirm"
    confirm["cluster_root_seed"] = 107201
    confirm["graph_uid"] = "confirm/107201/0"
    try:
        label_distribution.summarize_fit_dev_records([(confirm, manifest)])
    except ValueError as error:
        assert "confirmation is sealed" in str(error)
    else:
        raise AssertionError("confirmation record was accepted by fit/dev reporter")
    return {
        "status": "PASS_MECHANICS_ONLY",
        "fixture": "hand_authored_nonregistered_sparse_record_manifest",
        "full_query_count": summary["query_tuples"],
        "full_candidate_bit_counts": summary["full_candidate_bit_counts"],
        "witness_only_candidate_bit_counts": summary["witness_only_candidate_bit_counts"],
        "new_full_vs_witness_only_bits": summary["new_bits_in_full_graph_vs_witness_only"],
        "confirmation_rejected": True,
        "registered_records_or_labels_created": 0,
        "semantic_gold_claim": False,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
