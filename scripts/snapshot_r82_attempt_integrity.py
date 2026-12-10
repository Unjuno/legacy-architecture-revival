#!/usr/bin/env python3
"""Create a read-only SHA-256 inventory of the archived R82 attempt002 tree."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def snapshot(source: Path) -> dict:
    paths = sorted(p for p in source.rglob("*") if p.is_file())
    files = [{
        "path": p.relative_to(ROOT).as_posix(),
        "bytes": p.stat().st_size,
        "sha256": sha(p),
    } for p in paths]
    return {
        "status": "READ_ONLY_ARCHIVE_INTEGRITY_SNAPSHOT",
        "source_directory": source.relative_to(ROOT).as_posix(),
        "snapshot_script_sha256": sha(Path(__file__)),
        "file_count": len(files),
        "total_bytes": sum(item["bytes"] for item in files),
        "files": files,
        "scope_limit": "Fingerprints current archived files only; does not independently validate contents, code execution, metrics, predictions, or prior H1 adjudication.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = args.source if args.source.is_absolute() else ROOT / args.source
    if not source.is_dir():
        raise SystemExit(f"not a directory: {source}")
    print(json.dumps(snapshot(source), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
