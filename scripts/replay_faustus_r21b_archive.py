#!/usr/bin/env python3
"""Verify the immutable R21b archive in a temporary copy and fingerprint it."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = ROOT / "results/faustus_r21b_search_comparison_20261205_r1"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def tree_inventory(directory: Path) -> list[dict]:
    return [{
        "path": item.relative_to(directory).as_posix(),
        "bytes": item.stat().st_size,
        "sha256": sha(item),
    } for item in sorted(p for p in directory.rglob("*") if p.is_file())]


def verify_manifest(directory: Path) -> dict:
    manifest_path = directory / "sha256sums.txt"
    checked = []
    errors = []
    for line in manifest_path.read_text().splitlines():
        if not line.strip():
            continue
        expected, relative = line.split("  ", 1)
        path = directory / relative
        actual = sha(path) if path.is_file() else None
        checked.append(relative)
        if actual != expected:
            errors.append({"path": relative, "expected": expected, "actual": actual})
    return {"listed_files": len(checked), "errors": errors}


def replay(archive: Path = DEFAULT_ARCHIVE) -> dict:
    archive = archive.resolve()
    before = tree_inventory(archive)
    integrity = verify_manifest(archive)
    with tempfile.TemporaryDirectory(prefix="faustus-r21b-replay-") as temp:
        copied = Path(temp) / "archive"
        shutil.copytree(archive, copied)
        result = subprocess.run(
            ["python", str(ROOT / "scripts/verify_faustus_r21b.py"), str(copied)],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        verification_path = copied / "verification.json"
        verification = json.loads(verification_path.read_text()) if verification_path.exists() else None
        original_verification = json.loads((archive / "verification.json").read_text())
    after = tree_inventory(archive)
    unchanged = before == after
    passed = (
        not integrity["errors"] and result.returncode == 0 and unchanged
        and isinstance(verification, dict)
        and verification.get("independent_audit") == "PASS"
        and verification == original_verification
    )
    return {
        "status": "INDEPENDENT_ARCHIVE_REPLAY_PASS" if passed else "INDEPENDENT_ARCHIVE_REPLAY_FAIL",
        "source_archive": archive.relative_to(ROOT).as_posix(),
        "archive_sha256sums_file_sha256": sha(archive / "sha256sums.txt"),
        "archive_integrity": integrity,
        "source_file_count": len(before),
        "source_tree_unchanged_after_replay": unchanged,
        "verifier_script_sha256": sha(ROOT / "scripts/verify_faustus_r21b.py"),
        "replay_wrapper_sha256": sha(Path(__file__)),
        "verifier_exit_code": result.returncode,
        "verifier_stderr": result.stderr,
        "verification_result": verification,
        "matches_archived_verification": verification == original_verification,
        "scope_limit": "Replays only the archived exact-output audit in a temporary copy. It does not rerun timings or graph generation, re-adjudicate the preregistered latency bootstrap, establish semantic fidelity, or demonstrate general architectural superiority.",
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
