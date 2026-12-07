#!/usr/bin/env python3
"""Generate M0 target sidecars only after independent pre-label input audit PASS."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_r102.common import load_request, m0_accepted, output_object
from experiments.faustus_r102.generate import verify_freeze, write_blob


def run(data_dir: str, freeze_path: str):
    root = Path(data_dir)
    started = time.perf_counter()
    started_utc = datetime.now(timezone.utc).isoformat()
    freeze = verify_freeze(freeze_path)
    if json.loads((root / "code_freeze.json").read_text()) != freeze:
        raise RuntimeError("dataset freeze does not match labeler freeze")
    audit = json.loads((root / "input_verification.json").read_text())
    if audit.get("phase") != "prelabel_input_audit" or audit.get("status") != "PASS":
        raise RuntimeError("independent pre-label input audit must PASS before target creation")
    if audit.get("input_manifest_sha256") != hashlib.sha256((root / "inputs_manifest.json").read_bytes()).hexdigest():
        raise RuntimeError("input manifest changed after independent pre-label audit")
    if audit.get("audit_manifest_sha256") != hashlib.sha256((root / "audit_metadata_manifest.json").read_bytes()).hexdigest():
        raise RuntimeError("audit metadata manifest changed after independent pre-label audit")
    if audit.get("error_count") != 0:
        raise RuntimeError("pre-label audit has errors despite PASS status")
    target_manifest_path = root / "targets_manifest.json"
    if target_manifest_path.exists() or (root / "targets").exists() or (root / "label_generation_report.json").exists():
        raise FileExistsError("target sidecars or a partial labeling attempt already exist; preserve and use a new attempt directory")
    rows = json.loads((root / "inputs_manifest.json").read_text())
    target_manifest = []
    for item in rows:
        input_path = root / item["path"]
        if hashlib.sha256(input_path.read_bytes()).hexdigest() != item["sha256"]:
            raise RuntimeError(f"input changed after pre-label audit: {item['path']}")
        _, validated = load_request(input_path)
        target = output_object(m0_accepted(validated))
        stem = input_path.name
        path = root / "targets" / item["split"] / stem
        record = write_blob(path, target)
        target_manifest.append({key: item[key] for key in ("split", "seed", "nodes", "degree")})
        target_manifest[-1].update({**record, "path": path.relative_to(root).as_posix()})
    manifest_blob = (json.dumps(target_manifest, indent=2) + "\n").encode()
    target_manifest_path.write_bytes(manifest_blob)
    report = {"status": "TARGETS_GENERATED", "targets": len(target_manifest),
                      "input_verification_sha256": hashlib.sha256((root / "input_verification.json").read_bytes()).hexdigest(),
                      "target_manifest_sha256": hashlib.sha256(manifest_blob).hexdigest(),
                      "started_utc": started_utc,
                      "completed_utc": datetime.now(timezone.utc).isoformat(),
                      "label_generation_seconds": time.perf_counter() - started}
    (root / "label_generation_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    run(args.data, args.freeze)

if __name__ == "__main__":
    main()
