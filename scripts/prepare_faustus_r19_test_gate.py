#!/usr/bin/env python3
"""Create an immutable envelope for a passing, independently audited R19 validation."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPER = Path(__file__).resolve()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    audit = json.loads(args.audit.read_text())
    if audit.get("split") != "validation" or audit.get("decision") != "PASS_R19_VALIDATION_ADEQUACY" or audit.get("independent_audit") != "PASS":
        raise SystemExit("refusing R19 test gate: independent validation audit did not pass")
    provenance = audit.get("provenance", {})
    gate = {
        "protocol": "R19 independently audited validation test gate",
        "gate_helper_sha256": sha(HELPER),
        "decision": audit["decision"],
        "independent_audit": audit["independent_audit"],
        "source_audit_path": str(args.audit),
        "source_audit_sha256": sha(args.audit),
        "generator_sha256": provenance.get("code_sha256", {}).get("generator"),
        "runner_sha256": provenance.get("code_sha256", {}).get("runner"),
        "verifier_sha256": provenance.get("code_sha256", {}).get("verifier"),
        "task_source_sha256": provenance.get("code_sha256", {}).get("task_source"),
        "engine_source_sha256": provenance.get("code_sha256", {}).get("engine_source"),
        "template_manifest_sha256": provenance.get("template_manifest_sha256"),
        "model_manifest_sha256": provenance.get("model_manifest_sha256"),
        "train_validation_sha256": provenance.get("train_validation_sha256"),
        "data_manifest_sha256": provenance.get("data_manifest_sha256"),
        "validation_metrics_sha256": provenance.get("metrics_sha256"),
        "validation_predictions_sha256": provenance.get("predictions_sha256"),
        "validation_features_sha256": provenance.get("features_sha256"),
    }
    if any(value is None for key, value in gate.items() if key.endswith("sha256")):
        raise SystemExit("refusing R19 test gate: validation audit provenance is incomplete")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(gate, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"decision": gate["decision"], "source_audit_sha256": gate["source_audit_sha256"]}))


if __name__ == "__main__":
    main()
