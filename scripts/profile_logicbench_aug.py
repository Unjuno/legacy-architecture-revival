#!/usr/bin/env python3
"""Fetch and aggregate only the pinned LogicBench(Aug) training files."""
import argparse
import collections
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

OWNER = "Mihir3009"
REPO = "LogicBench"
COMMIT = "c014153303c98de4d5f09d41c3a235cd869be5c8"
PREFIX = "data/LogicBench(Aug)/"
DEFAULT_OUT = Path("results/r72_logicbench_aug_preflight_20261206_r1")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "legacy-architecture-revival-research"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def git_blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def type_name(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    return type(value).__name__


def object_schema(value, path="$", out=None, depth=0):
    out = out if out is not None else collections.Counter()
    out[(path, type_name(value))] += 1
    if depth >= 5:
        return out
    if isinstance(value, dict):
        for key, child in sorted(value.items(), key=lambda item: str(item[0])):
            object_schema(child, f"{path}.{key}", out, depth + 1)
    elif isinstance(value, list):
        for child in value[:1]:
            object_schema(child, f"{path}[]", out, depth + 1)
    return out


def normalize_text(value):
    return " ".join(str(value or "").casefold().split())


def summarize_family(path, raw, obj):
    if not isinstance(obj, dict):
        raise ValueError("top-level JSON value is not an object")
    # The author release uses `data_samples`; the README's example spells the
    # conceptual field `samples`. Keep the implementation tied to the artifact.
    samples = obj.get("data_samples")
    if not isinstance(samples, list):
        raise ValueError("top-level samples field is not an array")
    schema = collections.Counter()
    object_schema(obj, out=schema)
    answer_counts = collections.Counter()
    duplicate_inputs = 0
    seen_inputs = set()
    query_count = 0
    malformed = 0
    for sample in samples:
        if not isinstance(sample, dict):
            malformed += 1
            continue
        object_schema(sample, "$.samples[]", schema)
        context = normalize_text(sample.get("context", ""))
        qa = sample.get("qa_pairs")
        if isinstance(qa, list):
            for pair in qa:
                if not isinstance(pair, dict):
                    malformed += 1
                    continue
                object_schema(pair, "$.samples[].qa_pairs[]", schema)
                question = normalize_text(pair.get("question", ""))
                choices = normalize_text(pair.get("choices", ""))
                if not context or not question:
                    malformed += 1
                key = hashlib.sha256((context + "\0" + question + "\0" + choices).encode()).digest()
                if key in seen_inputs:
                    duplicate_inputs += 1
                seen_inputs.add(key)
                answer_counts[normalize_text(pair.get("answer", "<missing>"))] += 1
                query_count += 1
        elif "question" in sample and "answer" in sample:
            object_schema(sample, "$.samples[]", schema)
            question = normalize_text(sample.get("question", ""))
            if not question:
                malformed += 1
            key = hashlib.sha256((context + "\0" + question).encode()).digest()
            if key in seen_inputs:
                duplicate_inputs += 1
            seen_inputs.add(key)
            answer_counts[normalize_text(sample.get("answer", "<missing>"))] += 1
            query_count += 1
        else:
            malformed += 1
    return {
        "path": path,
        "bytes": len(raw),
        "git_blob_sha1": git_blob_sha(raw),
        "sha256": sha256(raw),
        "top_level_keys": sorted(obj),
        "type": obj.get("type"),
        "samples": len(samples),
        "queries": query_count,
        "distinct_exact_inputs": len(seen_inputs),
        "duplicate_exact_inputs": duplicate_inputs,
        "malformed_samples_or_queries": malformed,
        "answer_counts": dict(sorted(answer_counts.items())),
        "schema_counts": {f"{p}|{t}": n for (p, t), n in sorted(schema.items())},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise SystemExit(f"preserve existing attempt; output already exists: {out}")
    tree_url = f"https://api.github.com/repos/{OWNER}/{REPO}/git/trees/{COMMIT}?recursive=1"
    tree_raw = fetch(tree_url)
    tree = json.loads(tree_raw)
    if tree.get("truncated"):
        raise SystemExit("pinned author tree is truncated")
    blobs = [x for x in tree.get("tree", []) if x.get("type") == "blob" and x.get("path", "").startswith(PREFIX) and x.get("path", "").endswith("/data_instances.json")]
    if len(blobs) != 25:
        raise SystemExit(f"expected 25 Aug data files from pinned metadata, found {len(blobs)}")
    sources = out / "source"
    sources.mkdir(parents=True)
    families = []
    requested = []
    for item in sorted(blobs, key=lambda x: x["path"]):
        path = item["path"]
        if not path.startswith(PREFIX):
            raise SystemExit("source path escaped the registered Aug prefix")
        url = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{COMMIT}/{path}"
        raw = fetch(url)
        if git_blob_sha(raw) != item["sha"] or len(raw) != item["size"]:
            raise SystemExit(f"source blob identity mismatch: {path}")
        dst = sources / path.removeprefix(PREFIX)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(raw)
        try:
            obj = json.loads(raw)
        except Exception as exc:
            raise SystemExit(f"JSON parse failed for {path}: {type(exc).__name__}")
        families.append(summarize_family(path, raw, obj))
        requested.append({"url": url, "path": path, "git_blob_sha1": item["sha"], "bytes": item["size"]})
    license_url = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{COMMIT}/LICENSE"
    readme_url = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{COMMIT}/README.md"
    license_raw, readme_raw = fetch(license_url), fetch(readme_url)
    (out / "LICENSE").write_bytes(license_raw)
    (out / "UPSTREAM_README.md").write_bytes(readme_raw)
    (out / "source_requests.json").write_text(json.dumps({"tree_url": tree_url, "tree_git_sha": tree.get("sha"), "tree_response_sha256": sha256(tree_raw), "requested_payload_urls": requested, "explicitly_not_requested": ["data/LogicBench(Eval)/", "Hugging Face payload files"], "license_url": license_url, "license_sha256": sha256(license_raw), "readme_url": readme_url, "readme_sha256": sha256(readme_raw)}, indent=2, sort_keys=True) + "\n")
    total_samples = sum(f["samples"] for f in families)
    total_queries = sum(f["queries"] for f in families)
    gate = all(f["samples"] >= 50 and f["queries"] >= 100 and f["malformed_samples_or_queries"] == 0 for f in families)
    report = {"study_id": "R72a", "status": "PASS_TRAIN_PREFLIGHT" if gate else "FAIL_TRAIN_PREFLIGHT", "source_commit": COMMIT, "source_prefix": PREFIX, "payload_files": len(families), "total_samples": total_samples, "total_queries": total_queries, "malformed_samples_or_queries": sum(f["malformed_samples_or_queries"] for f in families), "families": families, "evaluation_payload_accessed": False, "models_fit": False, "predictions_generated": False, "notes": "Aug-only schema and volume preflight; no H1/H2/H3 or benchmark claim."}
    (out / "profile.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    subprocess.run([sys.executable, str(root / "scripts/verify_logicbench_aug_profile.py"), "--output", str(out)], check=True)
    print(json.dumps({k: report[k] for k in ("study_id", "status", "payload_files", "total_samples", "total_queries", "evaluation_payload_accessed")}, sort_keys=True))


if __name__ == "__main__":
    main()
