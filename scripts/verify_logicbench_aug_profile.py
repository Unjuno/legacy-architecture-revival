#!/usr/bin/env python3
"""Independent audit of the local LogicBench(Aug)-only source archive."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

COMMIT = "c014153303c98de4d5f09d41c3a235cd869be5c8"
PREFIX = "data/LogicBench(Aug)/"


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def norm(value):
    return " ".join(str(value or "").casefold().split())


def audit_one(root, family):
    rel = family["path"].removeprefix(PREFIX)
    path = root / "source" / rel
    raw = path.read_bytes()
    data = json.loads(raw)
    errors = []
    if hashlib.sha256(raw).hexdigest() != family["sha256"]:
        errors.append("sha256")
    if git_blob_sha(raw) != family["git_blob_sha1"]:
        errors.append("git_blob_sha1")
    samples = data.get("data_samples")
    if not isinstance(samples, list):
        return {"path": family["path"], "errors": errors + ["samples_schema"]}
    answers = collections.Counter()
    seen = set()
    dup = 0
    queries = malformed = 0
    for sample in samples:
        if not isinstance(sample, dict):
            malformed += 1
            continue
        context = norm(sample.get("context", ""))
        qa = sample.get("qa_pairs")
        pairs = qa if isinstance(qa, list) else ([sample] if "question" in sample and "answer" in sample else [])
        if not pairs:
            malformed += 1
            continue
        for pair in pairs:
            if not isinstance(pair, dict):
                malformed += 1
                continue
            question = norm(pair.get("question", ""))
            if not question or ("qa_pairs" in sample and not context):
                malformed += 1
            choices = norm(pair.get("choices", ""))
            key = hashlib.sha256((context + "\0" + question + "\0" + choices).encode()).digest()
            dup += key in seen
            seen.add(key)
            answers[norm(pair.get("answer", "<missing>"))] += 1
            queries += 1
    checks = {"path": family["path"], "samples": len(samples), "queries": queries, "distinct_exact_inputs": len(seen), "duplicate_exact_inputs": dup, "malformed_samples_or_queries": malformed, "answer_counts": dict(sorted(answers.items())), "bytes": len(raw), "errors": errors}
    for key in ("samples", "queries", "distinct_exact_inputs", "duplicate_exact_inputs", "malformed_samples_or_queries", "answer_counts", "bytes"):
        if checks[key] != family[key]:
            checks["errors"].append(f"profile_mismatch:{key}")
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = args.output.resolve()
    dest = root / "verification.json"
    if dest.exists():
        raise SystemExit("preserve existing verification output")
    profile = json.loads((root / "profile.json").read_text())
    requests = json.loads((root / "source_requests.json").read_text())
    errors = []
    if profile.get("source_commit") != COMMIT or profile.get("source_prefix") != PREFIX:
        errors.append("source_identity")
    urls = requests.get("requested_payload_urls", [])
    if len(urls) != 25:
        errors.append("payload_file_count")
    for row in urls:
        if not row.get("path", "").startswith(PREFIX) or "LogicBench(Eval)" in row.get("path", ""):
            errors.append("payload_scope")
        if f"/{COMMIT}/" not in row.get("url", ""):
            errors.append("payload_revision")
    if any("LogicBench(Eval)" in x for x in requests.get("explicitly_not_requested", [])) is False:
        errors.append("eval_exclusion_record")
    per = [audit_one(root, f) for f in profile.get("families", [])]
    for row in per:
        errors.extend(f"{row['path']}:{e}" for e in row["errors"])
    if len(per) != 25:
        errors.append("profile_family_count")
    totals = {"samples": sum(x["samples"] for x in per), "queries": sum(x["queries"] for x in per), "malformed": sum(x["malformed_samples_or_queries"] for x in per)}
    if totals["samples"] != profile.get("total_samples") or totals["queries"] != profile.get("total_queries") or totals["malformed"] != profile.get("malformed_samples_or_queries"):
        errors.append("aggregate_totals")
    gate = len(per) == 25 and all(x["samples"] >= 50 and x["queries"] >= 100 and x["malformed_samples_or_queries"] == 0 for x in per)
    if (profile.get("status") == "PASS_TRAIN_PREFLIGHT") != gate:
        errors.append("decision_gate")
    out = {"study_id": "R72a", "status": "PASS" if not errors else "FAIL", "errors": errors, "files_checked": len(per), "totals": totals, "evaluation_payload_opened": False, "models_fit": False}
    dest.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"study_id": "R72a", "status": out["status"], "files_checked": len(per), "errors": len(errors)}, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
