#!/usr/bin/env python3
"""Pre-label audit for fresh R102 attempt-002 graph inputs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from experiments.faustus_r102.generate_attempt002 import (
    CONFIRM_CELLS, CONFIRM_SEEDS, DEV_SEEDS, FIT_DEV_CELLS, FIT_SEEDS,
)
from experiments.faustus_r102.generate import verify_freeze
from scripts.verify_faustus_r102 import normalized_input, path_matches_table2


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root: Path, freeze_path: Path):
    freeze = verify_freeze(str(freeze_path))
    if json.loads((root / "code_freeze.json").read_text()) != freeze:
        raise AssertionError("dataset and verifier freeze manifests differ")
    gen = json.loads((root / "generation_manifest.json").read_text())
    if gen.get("frozen_code_commit") != freeze["git_commit"]:
        raise AssertionError("generation manifest commit differs from freeze")
    if gen.get("attempt") != "R102_PREREGISTRATION_002":
        raise AssertionError("wrong preregistered attempt")
    if (root / "targets").exists() or (root / "prefix_targets").exists():
        raise AssertionError("target files exist before the pre-label audit")

    expected = {}
    for split, seeds, cells in (("fit", FIT_SEEDS, FIT_DEV_CELLS),
                                ("development", DEV_SEEDS, FIT_DEV_CELLS),
                                ("confirmation", CONFIRM_SEEDS, CONFIRM_CELLS)):
        for seed in seeds:
            for n_nodes, degree in cells:
                rel = f"inputs/{split}/s{seed}_n{n_nodes}_d{degree}.json"
                expected[rel] = (split, seed, n_nodes, degree)
    manifest = json.loads((root / "inputs_manifest.json").read_text())
    by_path = {row["path"]: row for row in manifest}
    if set(by_path) != set(expected) or len(manifest) != len(expected):
        raise AssertionError("input manifest coverage differs from preregistered seed/cell grid")
    actual_inputs = {path.relative_to(root).as_posix()
                     for path in (root / "inputs").rglob("*.json")}
    if actual_inputs != set(expected):
        raise AssertionError("unmanifested or missing serving input files")
    for split in ("fit", "development", "confirmation"):
        split_rows = json.loads((root / f"inputs_manifest_{split}.json").read_text())
        expected_rows = [row for row in manifest if row["split"] == split]
        if split_rows != expected_rows:
            raise AssertionError(f"split-specific input manifest mismatch: {split}")

    audit_manifest = json.loads((root / "audit_metadata_manifest.json").read_text())
    audit_by_path = {row["path"]: row for row in audit_manifest}
    expected_audit = {rel.replace("inputs/", "audit_metadata/"): key
                      for rel, key in expected.items()}
    if set(audit_by_path) != set(expected_audit) or len(audit_manifest) != len(expected_audit):
        raise AssertionError("audit metadata manifest coverage mismatch")
    actual_audit = {path.relative_to(root).as_posix()
                    for path in (root / "audit_metadata").rglob("*.json")}
    if actual_audit != set(expected_audit):
        raise AssertionError("unmanifested or missing audit metadata files")

    checked = 0
    for rel, values in expected.items():
        split, seed, n_nodes, degree = values
        row = by_path[rel]
        if (row.get("split"), row.get("seed"), row.get("nodes"), row.get("degree")) != values:
            raise AssertionError(f"input manifest metadata mismatch: {rel}")
        path = root / rel
        if sha(path) != row["sha256"]:
            raise AssertionError(f"input content digest mismatch: {rel}")
        raw = json.loads(path.read_text())
        normalized = normalized_input(raw)
        if normalized[0] != n_nodes or len(normalized[2]) != 40:
            raise AssertionError(f"input graph shape mismatch: {rel}")

        audit_rel = rel.replace("inputs/", "audit_metadata/")
        audit_row = audit_by_path[audit_rel]
        if sha(root / audit_rel) != audit_row["sha256"]:
            raise AssertionError(f"audit sidecar digest mismatch: {audit_rel}")
        audit = json.loads((root / audit_rel).read_text())
        if (audit.get("base_seed"), audit.get("nodes"), audit.get("background_out_degree")) != (seed, n_nodes, degree):
            raise AssertionError(f"audit sidecar metadata mismatch: {audit_rel}")
        if set(audit.get("property_by_marker", {})) != set(normalized[2]):
            raise AssertionError(f"audit sidecar marker coverage mismatch: {audit_rel}")
        property_counts = {name: 0 for name in
                           ("Elaboration", "Ref", "Filler", "View", "Constraint")}
        graph_edges = set(normalized[1])
        for marker, prop in audit["property_by_marker"].items():
            property_counts[prop] += 1
            witness = [tuple(edge) for edge in audit["witness_edges"][marker]]
            if not witness or any(edge not in graph_edges for edge in witness):
                raise AssertionError(f"planted witness missing from serving graph: {audit_rel}:{marker}")
            if not path_matches_table2(prop, witness):
                raise AssertionError(f"planted witness violates its Table-2 pattern: {audit_rel}:{marker}")
        if set(property_counts.values()) != {8}:
            raise AssertionError(f"unbalanced marker property allocation: {audit_rel}")
        checked += 1

    report = {
        "status": "PASS",
        "attempt": "R102_PREREGISTRATION_002",
        "input_graphs": checked,
        "fit": len(FIT_SEEDS) * len(FIT_DEV_CELLS),
        "development": len(DEV_SEEDS) * len(FIT_DEV_CELLS),
        "confirmation": len(CONFIRM_SEEDS) * len(CONFIRM_CELLS),
        "input_labels_created": False,
        "prefix_labels_created": False,
        "input_schema_audit": "independent normalizer; node range, duplicate canonicalization, exact origin count",
        "witness_audit": "each planted witness is an edge subset and matches its registered Table-2 pattern",
        "code_commit": freeze["git_commit"],
        "inputs_manifest_sha256": sha(root / "inputs_manifest.json"),
        "audit_manifest_sha256": sha(root / "audit_metadata_manifest.json"),
        "split_input_manifest_sha256": {
            split: sha(root / f"inputs_manifest_{split}.json")
            for split in ("fit", "development", "confirmation")
        },
    }
    (root / "input_verification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--freeze", required=True, type=Path)
    args = ap.parse_args()
    print(json.dumps(verify(args.data, args.freeze), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
