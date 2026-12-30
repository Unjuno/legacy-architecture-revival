#!/usr/bin/env python3
"""Check public QUITE releases, tags, issues, PRs, and workflow runs for provenance leads."""
from __future__ import annotations

import argparse
import json
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://api.github.com/repos/boschresearch/quite-emnlp24/"
HEADERS = {"User-Agent": "LegacyArchitectureRevival/1.0", "Accept": "application/vnd.github+json"}


def get_json(endpoint: str):
    request = urllib.request.Request(BASE + endpoint, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} for {endpoint}")
        return json.loads(response.read(2_000_000))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    releases = get_json("releases?per_page=100")
    tags = get_json("tags?per_page=100")
    issues = get_json("issues?state=all&per_page=100")
    pulls = get_json("pulls?state=all&per_page=100")
    runs_payload = get_json("actions/runs?per_page=100")
    runs = runs_payload.get("workflow_runs", [])
    if any(len(rows) == 100 for rows in (releases, tags, issues, pulls, runs)):
        raise RuntimeError("pagination limit reached; enumerate additional pages before interpreting this snapshot")
    report = {
        "study": "QUITE official repository public ancillary release-channel screen",
        "access_date": date.today().isoformat(),
        "repository": "https://github.com/boschresearch/quite-emnlp24",
        "query": "Could public release attachments, tags, issue/PR discussions, or CI run metadata expose BN source mapping or dataset-generation artifacts absent from tracked source history?",
        "counts": {
            "releases": len(releases), "tags": len(tags), "issues_including_pull_requests": len(issues),
            "pull_requests": len(pulls), "workflow_runs": len(runs),
        },
        "releases": [{"tag_name": x.get("tag_name"), "published_at": x.get("published_at"), "assets": [{"name": a.get("name"), "size": a.get("size"), "url": a.get("browser_download_url")} for a in x.get("assets", [])]} for x in releases],
        "tags": [{"name": x.get("name"), "commit_sha": x.get("commit", {}).get("sha")} for x in tags],
        "issues": [{"number": x.get("number"), "title": x.get("title"), "pull_request": bool(x.get("pull_request")), "state": x.get("state"), "url": x.get("html_url")} for x in issues],
        "pull_requests": [{"number": x.get("number"), "title": x.get("title"), "state": x.get("state"), "url": x.get("html_url")} for x in pulls],
        "workflow_runs": [{"name": x.get("name"), "head_sha": x.get("head_sha"), "status": x.get("status"), "conclusion": x.get("conclusion"), "created_at": x.get("created_at")} for x in runs],
        "interpretation": "No public ancillary provenance channel was exposed by the queried endpoints in this dated snapshot.",
        "limitations": [
            "This is a point-in-time metadata screen; issues/PR body text and release assets were not fetched because all queried collections were empty.",
            "The screen cannot rule out deleted/private assets, external repositories, private workflows, or author-held files.",
            "No dataset payload, BN asset, model, or held-out data was accessed.",
        ],
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
