#!/usr/bin/env python3
"""Metadata-only FrameNet licensing/split source audit; never fetch corpus payloads."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

UA = "LegacyArchitectureRevivalResearch/1.0 (metadata-only source audit)"


def get(url: str) -> tuple[bytes, dict[str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read(), {k.lower(): v for k, v in resp.headers.items()}


def json_url(url: str):
    raw, headers = get(url)
    return json.loads(raw), headers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    site = "https://framenet.icsi.berkeley.edu"
    shell, shell_headers = get(site + "/data-request")
    html = shell.decode("utf-8", errors="replace")
    match = re.search(r'<script[^>]+src="([^"]+\.js)"', html)
    if not match:
        raise RuntimeError("could not locate the FrameNet app bundle; no data request was made")
    bundle_url = match.group(1)
    if bundle_url.startswith("/"):
        bundle_url = site + bundle_url
    bundle, bundle_headers = get(bundle_url)
    js = bundle.decode("utf-8", errors="replace")
    phrases = [
        "FrameNet Data Licensing Request",
        "The FrameNet data can currently be requested ",
        "The full name of your institution",
        "Please provide a URL to a website that shows the nature of your research",
        "TODO: Info on FrameNet terms will go here",
        "validate-token",
        "download-data?token=",
        '"framenet_v17.zip"',
    ]
    source_form = {
        "url": site + "/data-request",
        "status": 200,
        "content_type": shell_headers.get("content-type"),
        "sha256_shell": hashlib.sha256(shell).hexdigest(),
        "bundle_url": bundle_url,
        "bundle_etag": bundle_headers.get("etag"),
        "bundle_sha256": hashlib.sha256(bundle).hexdigest(),
        "observed_strings": {phrase: phrase in js for phrase in phrases},
        "scope": "official app code/UI only; did not submit form, request a token, call protected download route, or fetch corpus data",
    }

    nltk_index_url = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/index.xml"
    nltk_index, _ = get(nltk_index_url)
    index_text = nltk_index.decode("utf-8")
    pkg_match = re.search(r'<package\b[^>]*\bid="framenet_v17"[^>]*/>', index_text)
    if not pkg_match:
        raise RuntimeError("FrameNet package entry missing from NLTK index")
    commit, _ = json_url("https://api.github.com/repos/nltk/nltk_data/commits/gh-pages")
    license_summary, _ = get("https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/DATASET-LICENSES.md")
    nltk = {
        "index_url": nltk_index_url,
        "branch_commit": commit.get("sha"),
        "branch_commit_date": (commit.get("commit", {}).get("committer", {}) or {}).get("date"),
        "package_entry_xml": pkg_match.group(0),
        "index_sha256": hashlib.sha256(nltk_index).hexdigest(),
        "license_summary_url": "https://github.com/nltk/nltk_data/blob/gh-pages/DATASET-LICENSES.md",
        "license_summary_sha256": hashlib.sha256(license_summary).hexdigest(),
        "summary_scope_note": "convenience summary; not legal advice; verify sensitive/reuse cases with original source",
        "warning": "third-party declaration; not an upstream FrameNet permission grant",
    }

    repos = {}
    for name in [
        "liyucheng/FrameNet_v17",
        "FrameNetBrasil/FM30K",
        "FrameNetBrasil/FramedNews",
        "FrameNetBrasil/Frame2",
        "FrameNetBrasil/Audition",
    ]:
        meta, headers = json_url("https://huggingface.co/api/datasets/" + name)
        if name == "liyucheng/FrameNet_v17":
            tree_url = "https://huggingface.co/api/datasets/" + name + "/tree/" + meta["sha"] + "?recursive=true"
            tree, _ = json_url(tree_url)
        else:
            tree = []
        repo_paths = [x.get("rfilename", "") for x in meta.get("siblings", [])]
        top_level_counts = Counter(path.split("/", 1)[0] for path in repo_paths)
        repos[name] = {
            "revision": meta.get("sha"),
            "gated": meta.get("gated"),
            "card_license": (meta.get("cardData") or {}).get("license"),
            "modified": meta.get("lastModified"),
            "api_etag": headers.get("etag"),
            "configs": (meta.get("cardData") or {}).get("configs"),
            "repository_path_count": len(repo_paths),
            "top_level_path_counts": dict(sorted(top_level_counts.items())),
            "repository_path_examples": repo_paths[:20],
            "file_metadata": [
                {k: item.get(k) for k in ("path", "size", "oid") if item.get(k) is not None}
                for item in tree if item.get("type") == "file"
            ],
            "scope": "repository/card/tree metadata only; no file resolve, download, or content inspection",
        }

    result = {
        "audit": "FrameNet current access/terms and candidate split metadata",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "metadata and public site application code only; no corpora, examples, annotations, or protected download requests",
        "official_site": source_form,
        "nltk_third_party_metadata": nltk,
        "huggingface_candidates": repos,
        "decision": {
            "upstream_terms": "UNRESOLVED; official app requires request/token flow and current Terms view contains TODO text",
            "frameNet_mirror_reuse": "NOT_CLEARED; third-party cc-by-2.0 declaration conflicts with NLTK's third-party CC BY 3.0 statement and neither grants upstream rights",
            "named_splits": "MIRROR_METADATA_ONLY; train/dev/test filenames are visible but source-document disjointness and upstream identity are unverified",
            "framenetbrasil": "PARKED; NC terms and/or gated access and multimodal task mismatch",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
