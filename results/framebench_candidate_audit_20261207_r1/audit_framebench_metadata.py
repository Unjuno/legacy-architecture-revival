#!/usr/bin/env python3
"""Fetch metadata only for public FrameBench repositories; never fetch data files."""
from __future__ import annotations
import argparse, json, urllib.request
from pathlib import Path

UA = "LegacyArchitectureRevivalResearch/1.0 (metadata-only source audit)"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repos = {}
    for name in ("cl-nagoya/FrameBench", "cl-nagoya/jFrameBench"):
        data = get_json(f"https://huggingface.co/api/datasets/{name}")
        card = data.get("cardData") or {}
        info = card.get("dataset_info") or {}
        repos[name] = {
            "id": data.get("id"), "private": data.get("private"),
            "gated": data.get("gated"), "license": card.get("license"),
            "last_modified": data.get("lastModified"),
            "features": [item.get("name") for item in info.get("features", [])],
            "splits": info.get("splits", []),
            "siblings": [item.get("rfilename") for item in data.get("siblings", [])],
        }
    repo = get_json("https://api.github.com/repos/SasanoLab/FrameBench")
    result = {
        "scope": "public metadata only; no Hugging Face parquet/JSONL or FrameNet source files requested",
        "paper": {"arxiv": "2609.03370v1", "acl_anthology": "2026.findings-emnlp.2012",
                  "doi": "10.18653/2026.findings-emnlp.2012",
                  "title": "FrameBench: A Language Understanding Benchmark Based on Frame Semantics"},
        "github": {"repository": repo.get("full_name"), "url": repo.get("html_url"),
                   "license_spdx": (repo.get("license") or {}).get("spdx_id"),
                   "default_branch": repo.get("default_branch")},
        "huggingface": repos,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__": main()
