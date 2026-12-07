#!/usr/bin/env python3
"""Data-free mechanics check for R75 confirmation audit-report binding."""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

import generate_faustus_r75_data as generator


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="r75_gate_smoke_") as tmp:
        root = Path(tmp)
        archive = root / "development"
        archive.mkdir()
        manifest = archive / "manifest.json"
        manifest.write_text('{"stage":"development","smoke":true}\n')
        audit_path = root / "development_audit.json"
        audit = {
            "status": "INDEPENDENT_CORPUS_AUDIT_PASS",
            "stage": "development",
            "archive_manifest_sha256": digest(manifest),
        }
        audit_path.write_text(json.dumps(audit, sort_keys=True) + "\n")

        # Bind the smoke fixture to tiny temporary artifacts; no repository model/data is read.
        generator.RUNNER = root / "runner.py"
        generator.VERIFIER = root / "verifier.py"
        generator.LOCK = root / "requirements-lock.txt"
        generator.MODEL_MANIFEST = root / "model-manifest.json"
        generator.BOUND_DOCS = {"smoke_protocol": root / "protocol.md"}
        for path in [generator.RUNNER, generator.VERIFIER, generator.LOCK,
                     generator.MODEL_MANIFEST, *generator.BOUND_DOCS.values()]:
            path.write_text("smoke artifact\n")

        gate_path = root / "gate.json"
        gate = {
            "schema": "lar-r75-development-gate-v1",
            "status": "PASS",
            "development_manifest_sha256": digest(manifest),
            "template_registry_sha256": "a" * 64,
            "generator_sha256": digest(Path(generator.__file__)),
            "runner_sha256": digest(generator.RUNNER),
            "verifier_sha256": digest(generator.VERIFIER),
            "dependency_lock_sha256": digest(generator.LOCK),
            "model_assets_sha256": digest(generator.MODEL_MANIFEST),
            "thresholds_sha256": hashlib.sha256(
                json.dumps(generator.protocol_hashes(), sort_keys=True).encode()
            ).hexdigest(),
            "independent_audit_sha256": digest(audit_path),
        }

        def write_gate() -> None:
            gate_path.write_text(json.dumps(gate, sort_keys=True) + "\n")

        write_gate()
        generator.check_gate(gate_path, archive, gate["template_registry_sha256"], audit_path)

        rejected = []
        for name, mutate, restore in [
            ("digest mismatch", lambda: gate.update(independent_audit_sha256="b" * 64),
             lambda: gate.update(independent_audit_sha256=digest(audit_path))),
            ("failed audit", lambda: audit.update(status="INDEPENDENT_CORPUS_AUDIT_FAIL"),
             lambda: audit.update(status="INDEPENDENT_CORPUS_AUDIT_PASS")),
            ("wrong stage", lambda: audit.update(stage="confirmation"),
             lambda: audit.update(stage="development")),
            ("stale manifest", lambda: audit.update(archive_manifest_sha256="c" * 64),
             lambda: audit.update(archive_manifest_sha256=digest(manifest))),
        ]:
            mutate()
            audit_path.write_text(json.dumps(audit, sort_keys=True) + "\n")
            if name != "digest mismatch":
                gate["independent_audit_sha256"] = digest(audit_path)
            write_gate()
            try:
                generator.check_gate(gate_path, archive, gate["template_registry_sha256"], audit_path)
            except ValueError:
                rejected.append(name)
            else:
                raise AssertionError(f"invalid audit accepted: {name}")
            restore()

        print(json.dumps({
            "status": "PASS",
            "valid_gate_accepted": True,
            "invalid_cases_rejected": rejected,
            "corpus_rows_written": 0,
            "data_free": True,
        }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
