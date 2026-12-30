"""Shared frozen-code-lock helpers; kept small and deterministic."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_LOCKED_FILES = frozenset({
    "research/R85_GRAPH_EQUIVARIANT_ADEQUACY_PLAN.md",
    "experiments/r85_gnn_adequacy/README.md",
    "experiments/r85_gnn_adequacy/common.py",
    "experiments/r85_gnn_adequacy/model.py",
    "experiments/r85_gnn_adequacy/generate_fit_dev.py",
    "experiments/r85_gnn_adequacy/generator_fixture.py",
    "experiments/r85_gnn_adequacy/audit_data.py",
    "experiments/r85_gnn_adequacy/train.py",
    "experiments/r85_gnn_adequacy/evaluate_dev.py",
    "experiments/r85_gnn_adequacy/verify_dev.py",
    "experiments/r85_gnn_adequacy/mechanics_fixture.py",
    "experiments/r85_gnn_adequacy/environment.json",
})


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_code_lock(path: Path) -> dict[str, str]:
    lock = json.loads(path.read_text(encoding="utf-8"))
    if not lock or not all(isinstance(key, str) and isinstance(value, str) and len(value) == 64 for key, value in lock.items()):
        raise ValueError("code lock must map repository-relative paths to SHA-256 hashes")
    if set(lock) != REQUIRED_LOCKED_FILES:
        raise ValueError(f"code lock file set mismatch: missing={sorted(REQUIRED_LOCKED_FILES-set(lock))}, extra={sorted(set(lock)-REQUIRED_LOCKED_FILES)}")
    for relative, expected in lock.items():
        target = ROOT / relative
        if not target.is_file() or sha_file(target) != expected:
            raise ValueError(f"code-lock hash mismatch: {relative}")
    return lock
