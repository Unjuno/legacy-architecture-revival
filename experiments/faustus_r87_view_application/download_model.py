"""Download the pinned R87 BGE checkpoint and verify every archived asset."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from huggingface_hub import snapshot_download


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name("model_manifest.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", required=True, type=Path,
                        help="External directory for the pinned checkpoint")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    snapshot_download(
        repo_id=manifest["model_id"],
        revision=manifest["immutable_revision"],
        local_dir=args.model_dir,
        allow_patterns=[item["path"] for item in manifest["files"]],
    )
    failures = []
    for item in manifest["files"]:
        path = args.model_dir / item["path"]
        if not path.is_file():
            failures.append(f"missing: {item['path']}")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        size = path.stat().st_size
        if digest != item["sha256"] or size != item["size_bytes"]:
            failures.append(f"integrity mismatch: {item['path']} size={size} sha256={digest}")
    if failures:
        raise SystemExit("Pinned model integrity check failed:\n" + "\n".join(failures))
    print(json.dumps({"status": "PASS", "model_id": manifest["model_id"],
                      "revision": manifest["immutable_revision"],
                      "verified_files": len(manifest["files"]),
                      "model_dir": str(args.model_dir)}, indent=2))


if __name__ == "__main__":
    main()
