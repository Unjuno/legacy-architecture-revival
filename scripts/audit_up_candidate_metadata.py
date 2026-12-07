#!/usr/bin/env python3
"""Metadata/documentation-only audit of UP semantic-role corpus candidates."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

UA = "LegacyArchitectureRevivalResearch/1.0 (metadata-only source audit)"


def get(url: str) -> tuple[bytes, dict[str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read(), {k.lower(): v for k, v in resp.headers.items()}


def get_json(url: str):
    raw, headers = get(url)
    return json.loads(raw), headers


def github_repo(repo: str) -> dict:
    meta, headers = get_json(f"https://api.github.com/repos/{repo}")
    branch = meta["default_branch"]
    commit, _ = get_json(f"https://api.github.com/repos/{repo}/commits/{branch}")
    commit_sha = commit["sha"]
    tree, _ = get_json(f"https://api.github.com/repos/{repo}/git/trees/{commit_sha}?recursive=1")
    docs = {}
    for name in ("README.md", "LICENSE"):
        item = next((x for x in tree.get("tree", []) if x.get("path") == name), None)
        if item:
            raw, _ = get(f"https://raw.githubusercontent.com/{repo}/{branch}/{name}")
            docs[name] = {
                "sha": item.get("sha"),
                "size": item.get("size"),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "text": raw.decode("utf-8", errors="replace"),
            }
    return {
        "url": meta.get("html_url"),
        "default_branch": branch,
        "commit_sha": commit_sha,
        "revision": meta.get("pushed_at"),
        "license_spdx": (meta.get("license") or {}).get("spdx_id"),
        "api_etag": headers.get("etag"),
        "tree_sha": tree.get("sha"),
        "paths": [
            {k: x.get(k) for k in ("path", "size", "sha") if x.get(k) is not None}
            for x in tree.get("tree", [])
        ],
        "reviewed_documents": docs,
        "scope": "repository metadata/tree and README/LICENSE documentation only; dataset payload not requested",
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()

    page_url = "https://universalpropositions.github.io/"
    page, headers = get(page_url)
    html = page.decode("utf-8", errors="replace")
    gold_pos = html.find('id="gold-data"')
    gold_section = html[gold_pos:gold_pos + 2500] if gold_pos >= 0 else ""
    text = " ".join(unescape(re.sub(r"<[^>]+>", " ", gold_section)).split())

    tatoeba_url = "https://tatoeba.org/en/terms_of_use"
    terms_raw, terms_headers = get(tatoeba_url)
    terms_html = terms_raw.decode("utf-8", errors="replace")
    terms_start = terms_html.find("6.2. Creative Commons licenses applicable to sentences")
    terms_end = terms_html.find("7. Good behavior between users", terms_start)
    excerpt_html = terms_html[terms_start:terms_end] if terms_start >= 0 and terms_end > terms_start else ""
    tatoeba_excerpt = " ".join(unescape(re.sub(r"<[^>]+>", " ", excerpt_html)).split())

    downloads_url = "https://tatoeba.org/en/downloads"
    downloads_raw, downloads_headers = get(downloads_url)
    downloads_html = downloads_raw.decode("utf-8", errors="replace")
    downloads_text = " ".join(unescape(re.sub(r"<[^>]+>", " ", downloads_html)).split())
    cc_start = downloads_text.find("These files are released under CC BY 2.0 FR")
    downloads_excerpt = downloads_text[cc_start:cc_start + 500] if cc_start >= 0 else ""

    cdla_url = "https://cdla.dev/sharing-1-0/"
    cdla_raw, cdla_headers = get(cdla_url)
    cdla_html = cdla_raw.decode("utf-8", errors="replace")
    cdla_text = " ".join(unescape(re.sub(r"<[^>]+>", " ", cdla_html)).split())
    cdla_start = cdla_text.find("3.1 If You Publish Data You Receive")
    cdla_end = cdla_text.find("5. Termination", cdla_start)
    cdla_excerpt = cdla_text[cdla_start:cdla_end] if cdla_start >= 0 and cdla_end > cdla_start else ""

    repos = {
        "GOLD_Vietnamese-Tatoeba": github_repo("UniversalPropositions/GOLD_Vietnamese-Tatoeba"),
        "GOLD_Polish-TrOntonotes": github_repo("UniversalPropositions/GOLD_Polish-TrOntonotes"),
        "UP_German-GSD": github_repo("UniversalPropositions/UP_German-GSD"),
    }
    result = {
        "audit": "Universal Proposition Bank candidate/source metadata",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "official project page, public GitHub API/tree/README/LICENSE, and official Tatoeba terms only; no corpus rows or data files fetched",
        "up_official_page": {
            "url": page_url,
            "etag": headers.get("etag"),
            "sha256": hashlib.sha256(page).hexdigest(),
            "gold_data_section_text": text,
            "description": "public project page distinguishes automatic UP 2.0 annotations from available gold datasets; its 2026-02-13 generated page lists Vietnamese Tatoeba as available and Portuguese Bosque as not yet public",
        },
        "tatoeba_terms": {
            "url": tatoeba_url,
            "etag": terms_headers.get("etag"),
            "sha256": hashlib.sha256(terms_raw).hexdigest(),
            "sections_6_2_to_6_6_text": tatoeba_excerpt,
            "implication": "default textual sentence license is CC BY 2.0 FR, but authors may set other compatible per-sentence licenses; each sentence's applicable license must be checked before use or redistribution",
        },
        "tatoeba_downloads": {
            "url": downloads_url,
            "etag": downloads_headers.get("etag"),
            "sha256": hashlib.sha256(downloads_raw).hexdigest(),
            "license_excerpt": downloads_excerpt,
            "sentence_metadata_description": "official page describes detailed sentences as ID, language, text, username, date added, and date modified; it does not list per-sentence license in that export format. Individual sentence pages expose the selected license and contributor in their history.",
            "implication": "Tatoeba states the exports are CC BY 2.0 FR, but the per-sentence license verification/attribution path for this subset still needs to be established",
        },
        "cdla_sharing_terms": {
            "url": cdla_url,
            "etag": cdla_headers.get("etag"),
            "sha256": hashlib.sha256(cdla_raw).hexdigest(),
            "sections_3_1_to_4_text": cdla_excerpt,
            "implication": "if data received are republished, preserve provider credit and publish under the unmodified agreement; section 3.5 says no restriction is imposed on results; section 4.1 says provider represents reasonable care for its right to publish",
        },
        "repositories": repos,
        "decision": {
            "vietnamese_gold": "ADVANCE_TO_PAYLOAD_LICENSE_AND_SPLIT_PREFLIGHT_ONLY; repo declares CDLA Sharing 1.0, but Tatoeba per-sentence license/provenance and absence of official train/dev/test remain unresolved",
            "polish_gold": "PARKED; source README says machine-translated subset of OntoNotes, repo license points to CDLA Sharing 1.0, but original sentence rights/provenance need resolution",
            "german_up": "CONDITIONAL COMPARISON ONLY; repo declares CC BY-SA 4.0 and has train/dev/test files, but the project describes these multilingual UP annotations as automatically generated, not human gold",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
