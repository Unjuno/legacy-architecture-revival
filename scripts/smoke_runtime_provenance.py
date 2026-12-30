#!/usr/bin/env python3
"""Synthetic and installed-artifact smoke for metadata-only provenance checks."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.runtime_provenance import distribution_tree_hash


def synthetic_tree_smoke() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "toy_pkg"
        root.mkdir()
        (root / "__init__.py").write_text("VALUE = 7\n")
        (root / "data.bin").write_bytes(b"synthetic fixture\x00")
        expected = hashlib.sha256()
        for path in sorted(x for x in root.rglob("*") if x.is_file()):
            expected.update(path.relative_to(root).as_posix().encode())
            expected.update(b"\0")
            expected.update(path.read_bytes())
        expected_hex = expected.hexdigest()
        original_distribution = __import__("importlib.metadata", fromlist=["distribution"]).distribution
        fake_dist = SimpleNamespace(
            files=[Path("toy_pkg/__init__.py"), Path("toy_pkg/data.bin")],
            locate_file=lambda item: Path(tmp) / item,
        )
        import importlib.metadata
        importlib.metadata.distribution = lambda name: fake_dist
        try:
            actual = distribution_tree_hash("toy-distribution", "toy_pkg")
        finally:
            importlib.metadata.distribution = original_distribution
        assert actual == expected_hex, (actual, expected_hex)


def installed_model_smoke() -> dict[str, object]:
    code = """import json,sys
from experiments.runtime_provenance import distribution_tree_hash
before = set(sys.modules)
h = distribution_tree_hash('en-core-web-sm', 'en_core_web_sm')
after = set(sys.modules)
print(json.dumps({'hash':h,'spacy_loaded':'spacy' in after,'spacy_added':'spacy' in (after-before)}))
"""
    proc = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, check=True, capture_output=True, text=True
    )
    result = json.loads(proc.stdout)
    manifest = json.loads((ROOT / "experiments/babi_task03_h1_h2_h3/freeze_manifest.json").read_text())
    assert result["hash"] == manifest["model_tree_sha256"], result
    assert result["spacy_loaded"] is False, result
    assert result["spacy_added"] is False, result
    return result


def main() -> None:
    synthetic_tree_smoke()
    installed = installed_model_smoke()
    print(json.dumps({"status": "PASS", "synthetic_tree": "PASS", "installed_model": installed}, indent=2))


if __name__ == "__main__":
    main()
