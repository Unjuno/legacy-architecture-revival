#!/usr/bin/env python3
"""Promote an independently passing R18 validation audit to a test-run gate."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text())
    if audit.get("split") != "validation" or audit.get("decision") != "PASS_CANDIDATE_ADEQUACY":
        raise SystemExit("refusing to open the test gate: independent validation gate is not PASS")
    if audit.get("independent_audit") != "PASS":
        raise SystemExit("refusing to open the test gate: independent audit status is not PASS")
    provenance = audit.get("provenance", {})
    required = ("model_manifest_sha256", "template_manifest_sha256", "train_sha256",
                "metrics_sha256", "predictions_sha256", "code_sha256")
    if any(key not in provenance for key in required):
        raise SystemExit("refusing to open the test gate: audit provenance is incomplete")
    gate = {
        "protocol": "R18 validation test-gate envelope",
        "decision": audit["decision"],
        "independent_audit": audit["independent_audit"],
        "split": audit["split"],
        "model_manifest_sha256": provenance["model_manifest_sha256"],
        "template_manifest_sha256": provenance["template_manifest_sha256"],
        "train_sha256": provenance["train_sha256"],
        "metrics_sha256": provenance["metrics_sha256"],
        "predictions_sha256": provenance["predictions_sha256"],
        "features_sha256": provenance["features_sha256"],
        "code_sha256": provenance["code_sha256"],
        "source_audit_sha256": sha256(args.audit),
        "source_audit_path": str(args.audit),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(gate, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"decision": gate["decision"], "source_audit_sha256": gate["source_audit_sha256"]}))


if __name__ == "__main__":
    main()
