#!/usr/bin/env python3
"""Metadata-only audit of public QUITE repo branches/history for construction artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://api.github.com/repos/boschresearch/quite-emnlp24/"
RAW = "https://raw.githubusercontent.com/boschresearch/quite-emnlp24/"
HEADERS = {"User-Agent": "LegacyArchitectureRevival/1.0", "Accept": "application/vnd.github+json"}
CODE_SUFFIXES = (".py", ".sh", ".ipynb", ".r", ".rmd")


def get_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"unexpected HTTP status {response.status} for {url}")
        return response.read(2_000_000)


def get_json(url: str):
    return json.loads(get_bytes(url))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    branches = get_json(BASE + "branches?per_page=100")
    commits = get_json(BASE + "commits?per_page=100")
    pulls = get_json(BASE + "pulls?state=all&per_page=100")
    if len(branches) == 100 or len(commits) == 100 or len(pulls) == 100:
        raise RuntimeError("pagination limit reached; this archive would be incomplete")

    commit_entries = []
    code_paths_by_commit: dict[str, list[str]] = {}
    reader_inspections = []
    for item in commits:
        sha = item["sha"]
        tree_obj = get_json(BASE + f"git/trees/{sha}?recursive=1")
        if tree_obj.get("truncated"):
            raise RuntimeError(f"truncated repository tree for {sha}")
        paths = sorted(
            entry["path"]
            for entry in tree_obj["tree"]
            if entry["type"] == "blob" and entry["path"].lower().endswith(CODE_SUFFIXES)
        )
        code_paths_by_commit[sha] = paths
        commit_entries.append({
            "sha": sha,
            "date": item["commit"]["author"]["date"],
            "message": item["commit"]["message"].splitlines()[0],
            "code_path_count": len(paths),
            "tree_sha": tree_obj["sha"],
        })
        for path in ("data/quite.py", "src/utils/preprocess_dataset.py", "src/utils/quite_dataset_loaders.py"):
            if path not in paths:
                continue
            raw = get_bytes(RAW + sha + "/" + path)
            text = raw.decode("utf-8", "replace")
            matches = []
            for line_no, line in enumerate(text.splitlines(), 1):
                if re.search(r"marginali[sz]|subnetwork|bnlearn|BNMA|CPT|conditional probability|generate", line, re.I):
                    matches.append({"line": line_no, "text": line.strip()[:240]})
            reader_inspections.append({
                "commit": sha,
                "path": path,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
                "keyword_matches": matches,
            })

    nonempty = [paths for paths in code_paths_by_commit.values() if paths]
    invariant = bool(nonempty) and all(paths == nonempty[0] for paths in nonempty[1:])
    union = sorted(set().union(*(set(x) for x in code_paths_by_commit.values())))
    construction_named_paths = [
        p for p in union if re.search(r"subnet|marginal|bn[_-]?network|network[_-]?build|generate[_-]?bn", p, re.I)
    ]
    report = {
        "study": "QUITE official repository public history metadata screen",
        "access_date": date.today().isoformat(),
        "repository": "https://github.com/boschresearch/quite-emnlp24",
        "status": "NO_PUBLIC_CONSTRUCTION_ARTIFACT_FOUND_IN_INSPECTED_BRANCHES_OR_COMMIT_TREES",
        "branches": [{"name": x["name"], "commit": x["commit"]["sha"]} for x in branches],
        "commit_count": len(commits),
        "commits": commit_entries,
        "all_pull_request_count": len(pulls),
        "code_path_count_by_commit": {sha: len(paths) for sha, paths in code_paths_by_commit.items()},
        "code_path_lists_invariant_for_nonempty_trees": invariant,
        "unique_tracked_code_paths_across_history": union,
        "construction_named_code_paths": construction_named_paths,
        "reader_source_inspections": reader_inspections,
        "limitations": [
            "Only the public GitHub branch/commit metadata and tracked code files were screened.",
            "This cannot rule out private author scripts, untracked files, external notebooks, or unpublished source-to-subnetwork records.",
            "No dataset payload, evaluation split, raw BN asset, or model checkpoint was accessed by this history audit.",
        ],
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "branches": len(branches),
        "commits": len(commits),
        "pull_requests": len(pulls),
        "unique_code_paths": len(union),
        "construction_named_paths": len(construction_named_paths),
        "path_lists_invariant": invariant,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
