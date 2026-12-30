#!/usr/bin/env python3
"""Audit FOLLIE release/split metadata without requesting dataset row payloads."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import platform
import sys
import urllib.parse
import urllib.request
from pathlib import Path

GH = "https://api.github.com/repos/mskandalis/follie-dataset"
GH_COMMIT = "ff57bb25eb063bcb97e505608c85e66e89cd690b"
HF_DATASET = "maximoss/follie"
HF_REVISION = "7fdca9873c0e988b08a4f426c70209cc9aef018b"
UA = "Legacy-Architecture-Revival-source-metadata-audit/1.0"


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"GET {url} returned HTTP {response.status}")
        return response.read()


def get_json(url: str):
    return json.loads(get(url))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    repo = get_json(GH)
    commit = get_json(f"{GH}/commits/{GH_COMMIT}")
    tree = get_json(f"{GH}/git/trees/{GH_COMMIT}?recursive=1")
    entries = sorted(
        ({"path": x["path"], "blob_sha": x["sha"], "size_bytes": x.get("size")}
         for x in tree.get("tree", [])
         if x.get("type") == "blob" and (
             x["path"] in {"README.md", "LICENSE"} or x["path"].endswith(".tsv")
         )),
        key=lambda x: x["path"],
    )
    hf = get_json(f"https://huggingface.co/api/datasets/{HF_DATASET}?revision={HF_REVISION}")
    query = urllib.parse.urlencode({"dataset": HF_DATASET, "revision": HF_REVISION})
    splits = get_json(f"https://datasets-server.huggingface.co/splits?{query}")
    size_query = urllib.parse.urlencode({"dataset": HF_DATASET, "revision": HF_REVISION})
    sizes = get_json(f"https://datasets-server.huggingface.co/size?{size_query}")

    split_rows = {x["split"]: x["num_rows"] for x in sizes["size"]["splits"]}
    total = sizes["size"]["configs"][0]["num_rows"]
    source_counts = {
        "train_sick_fr": 4423,
        "validation_rte3_dev_sick_dev_xnli_dev": 790 + 492 + 2312,
        "test_daccord_fracas_gqnli_rte3_sick_xnli": 952 + 346 + 300 + 790 + 4884 + 4694,
    }
    checks = {
        "hf_total_equals_paper_table4": total == 19983,
        "hf_train_equals_paper_sick_train": split_rows.get("train") == source_counts["train_sick_fr"],
        "hf_validation_equals_paper_dev_source_sum": split_rows.get("validation") == source_counts["validation_rte3_dev_sick_dev_xnli_dev"],
        "hf_test_equals_paper_test_source_sum": split_rows.get("test") == source_counts["test_daccord_fracas_gqnli_rte3_sick_xnli"],
        "split_rows_sum_to_total": sum(split_rows.values()) == total,
        "no_dataset_row_payload_requested": True,
    }
    checker_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report = {
        "checker_sha256": checker_sha,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "github": {
            "repository": repo["full_name"],
            "html_url": repo["html_url"],
            "default_branch": repo["default_branch"],
            "repository_license": (repo.get("license") or {}).get("spdx_id"),
            "pinned_commit": commit["sha"],
            "commit_date": commit["commit"]["committer"]["date"],
            "tree_truncated": tree.get("truncated"),
            "metadata_paths_only": entries,
            "dataset_files_requested": False,
        },
        "huggingface": {
            "dataset": hf["id"],
            "revision": HF_REVISION,
            "revision_matches_api": hf["sha"] == HF_REVISION,
            "license": hf.get("cardData", {}).get("license"),
            "private": hf.get("private"),
            "gated": hf.get("gated"),
            "splits": splits.get("splits"),
            "split_rows": split_rows,
            "total_rows": total,
            "columns": sizes["size"]["configs"][0]["num_columns"],
            "parquet_urls_requested": False,
            "row_payload_requested": False,
        },
        "paper_table4_source_counts": source_counts,
        "checks": checks,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
    }
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing report: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    if not all(checks.values()):
        raise SystemExit("one or more metadata checks did not pass")


if __name__ == "__main__":
    main()
