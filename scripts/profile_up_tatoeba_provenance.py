#!/usr/bin/env python3
"""Label-blind Tatoeba source/license preflight for the UP Vietnamese Gold file."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import unicodedata
import urllib.parse
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

REPO_COMMIT = "0b3cb751f272a09d585fcd32eaac146af89d8575"
REPO_BLOB = "cec20b3e72b39cc6de186126950a721550cc7ee3"
DATA_URL = (
    "https://raw.githubusercontent.com/UniversalPropositions/GOLD_Vietnamese-Tatoeba/"
    + REPO_COMMIT + "/vi_tatoeba-gold.conllup"
)
API_URL = "https://api.tatoeba.org/unstable/sentences"
UA = "LegacyArchitectureRevivalResearch/1.0 (licensed provenance preflight)"


def fetch(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def strict_normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def punctuation_normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold()
    return "".join(c for c in text if unicodedata.category(c)[0] in {"L", "M", "N"})


def extract_text_records(data: bytes) -> list[str]:
    text = data.decode("utf-8")
    records = [line[len("# text = "):] for line in text.splitlines() if line.startswith("# text = ")]
    if not records:
        raise ValueError("no # text records found")
    return records


def query_batch(items: list[tuple[str, str]], delay: float) -> dict[str, dict]:
    """Search a small OR-batch and return metadata only, never the sentence text."""
    strict_to_norms: dict[str, list[str]] = {}
    punct_to_norms: dict[str, list[str]] = {}
    out: dict[str, dict] = {}
    for norm, text in items:
        strict_to_norms.setdefault(strict_normalize(text), []).append(norm)
        punct_to_norms.setdefault(punctuation_normalize(text), []).append(norm)
        out[norm] = {"matches": {}, "api_candidate_count": 0, "search_saturated": False}
    escaped = [text.replace("\\", "\\\\").replace('"', '\\"') for _, text in items]
    query = " | ".join(f'"{text}"' for text in escaped)
    params = urllib.parse.urlencode({"lang": "vie", "q": query, "sort": "words", "limit": 100})
    time.sleep(delay)
    payload = None
    err_code = None
    for attempt in range(5):
        try:
            payload = json.loads(fetch(API_URL + "?" + params))
            break
        except urllib.error.HTTPError as exc:
            err_code = exc.code
            if exc.code == 414 and len(items) > 1:
                mid = len(items) // 2
                left = query_batch(items[:mid], delay)
                right = query_batch(items[mid:], delay)
                left.update(right)
                return left
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 4:
                break
            time.sleep(min(20, 2 ** attempt))
    if payload is None:
        for norm, text in items:
            out[norm].update({
                "text_sha256": hashlib.sha256(strict_normalize(text).encode("utf-8")).hexdigest(),
                "punctuation_insensitive_sha256": hashlib.sha256(punctuation_normalize(text).encode("utf-8")).hexdigest(),
                "matched_source_count": 0,
                "matches": [],
                "query_error_http_status": err_code,
            })
        return out

    candidates = payload.get("data", [])
    saturated = len(candidates) >= 100 or bool((payload.get("paging") or {}).get("next"))
    if saturated and len(items) > 1:
        mid = len(items) // 2
        left = query_batch(items[:mid], delay)
        right = query_batch(items[mid:], delay)
        left.update(right)
        return left
    for norm, _ in items:
        out[norm]["api_candidate_count"] = len(candidates)
        out[norm]["search_saturated"] = saturated
    for item in candidates:
        returned = item.get("text", "")
        strict_key = strict_normalize(returned)
        punct_key = punctuation_normalize(returned)
        if strict_key in strict_to_norms:
            target_norms = strict_to_norms[strict_key]
            match_mode = "strict_normalized"
        elif punct_key in punct_to_norms:
            target_norms = punct_to_norms[punct_key]
            match_mode = "punctuation_normalized"
        else:
            continue
        meta = {
            "id": item.get("id"), "lang": item.get("lang"),
            "license": item.get("license"), "owner": item.get("owner"),
            "is_unapproved": item.get("is_unapproved"), "match_mode": match_mode,
        }
        for norm in target_norms:
            out[norm]["matches"][str(meta["id"])] = meta
    for norm, text in items:
        matches = list(out[norm]["matches"].values())
        out[norm].update({
            "text_sha256": hashlib.sha256(strict_normalize(text).encode("utf-8")).hexdigest(),
            "punctuation_insensitive_sha256": hashlib.sha256(punctuation_normalize(text).encode("utf-8")).hexdigest(),
            "matches": matches,
            "matched_source_count": len(matches),
        })
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="licensed local copy; if omitted fetch pinned public file")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resume", action="store_true", help="resume from an INCOMPLETE_CHECKPOINT at --output")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--delay", type=float, default=0.2, help="per-worker delay between requests")
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 4:
        parser.error("workers must be between 1 and 4")
    data = args.input.read_bytes() if args.input else fetch(DATA_URL)
    actual_blob = git_blob_sha1(data)
    if actual_blob != REPO_BLOB:
        raise ValueError(f"pinned Git blob mismatch: expected {REPO_BLOB}, got {actual_blob}")
    records = extract_text_records(data)
    openapi_url = "https://downloads.tatoeba.org/api/openapi-unstable.json"
    openapi_raw = fetch(openapi_url)
    openapi_sha256 = hashlib.sha256(openapi_raw).hexdigest()
    by_norm: dict[str, str] = {}
    for text in records:
        by_norm.setdefault(strict_normalize(text), text)
    tasks = list(by_norm.items())
    results: dict[str, dict] = {}
    if args.resume and args.output.exists():
        prior = json.loads(args.output.read_text())
        if prior.get("status") != "INCOMPLETE_CHECKPOINT":
            raise ValueError("--resume requires an INCOMPLETE_CHECKPOINT")
        prior_by_hash = {r.get("text_sha256"): r for r in prior.get("sentence_metadata", [])}
        for norm, _ in tasks:
            digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
            if digest in prior_by_hash:
                results[norm] = prior_by_hash[digest]
    pending = [(norm, text) for norm, text in tasks if norm not in results]
    batches = [pending[i:i + 12] for i in range(0, len(pending), 12)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(query_batch, batch, args.delay): batch for batch in batches}
        for i, future in enumerate(as_completed(futures), 1):
            batch = futures[future]
            try:
                results.update(future.result())
            except urllib.error.URLError as exc:
                for norm, text in batch:
                    results[norm] = {
                        "text_sha256": hashlib.sha256(norm.encode("utf-8")).hexdigest(),
                        "punctuation_insensitive_sha256": hashlib.sha256(punctuation_normalize(text).encode("utf-8")).hexdigest(),
                        "api_candidate_count": 0,
                        "matched_source_count": 0,
                        "matches": [],
                        "search_saturated": False,
                        "query_error": "network error: " + type(exc).__name__,
                    }
            if i % 5 == 0 or i == len(futures):
                print(f"searched {len(results)}/{len(tasks)} unique normalized sentences", flush=True)
                args.output.parent.mkdir(parents=True, exist_ok=True)
                checkpoint = {
                    "protocol": "R89 amendment 001; labels/tokens ignored; no training or scoring",
                    "status": "INCOMPLETE_CHECKPOINT",
                    "observed_at_utc": datetime.now(timezone.utc).isoformat(),
                    "queries_completed": len(results),
                    "queries_total": len(tasks),
                    "api_batches_completed": i,
                    "api_batches_total": len(batches),
                    "sentence_metadata": list(results.values()),
                }
                args.output.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\n")

    license_counts = Counter()
    match_count = Counter()
    unique_rows = []
    for norm, result in sorted(results.items()):
        matches = result["matches"]
        match_count[str(result["matched_source_count"])] += 1
        for m in matches:
            license_counts[str(m["license"])] += 1
        unique_rows.append(result)
    eligible_license_set = {"CC BY 2.0 FR", "CC0 1.0"}
    all_resolved = len(results) > 0 and all(r["matched_source_count"] >= 1 for r in results.values())
    all_license_and_owner = all(
        r["matched_source_count"] >= 1
        and all(m.get("license") in eligible_license_set and bool(m.get("owner")) for m in r["matches"])
        for r in results.values()
    )
    all_sources_approved = all(
        r["matched_source_count"] >= 1
        and all(m.get("is_unapproved") is False for m in r["matches"])
        for r in results.values()
    )
    consistent_attribution = all(
        len({(m.get("license"), m.get("owner")) for m in r["matches"]}) == 1
        for r in results.values() if r["matches"]
    )
    not_truncated = all(not r["search_saturated"] for r in results.values())
    output = {
        "protocol": "R89 amendment 001; labels/tokens ignored; no training or scoring",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "pinned publicly licensed UP file #text comments only plus public Tatoeba API sentence metadata; raw text and role columns excluded from output",
        "repository_commit": REPO_COMMIT,
        "repository_file_url": DATA_URL,
        "expected_git_blob_sha1": REPO_BLOB,
        "observed_git_blob_sha1": actual_blob,
        "file_bytes": len(data),
        "file_sha256": hashlib.sha256(data).hexdigest(),
        "sentence_text_record_count": len(records),
        "unique_strict_normalized_text_count": len(tasks),
        "tatoeba_search_endpoint": API_URL,
        "tatoeba_openapi_url": openapi_url,
        "tatoeba_openapi_sha256": openapi_sha256,
        "tatoeba_unique_sentence_lookup_count": len(tasks),
        "tatoeba_search_batch_count": len(batches),
        "tatoeba_match_count_distribution": dict(sorted(match_count.items(), key=lambda kv: int(kv[0]))),
        "tatoeba_license_count_across_matching_candidates": dict(sorted(license_counts.items())),
        "all_source_resolved": all_resolved,
        "all_matches_have_CC_BY_2_0_FR_or_CC0_and_owner": all_license_and_owner,
        "all_matches_approved": all_sources_approved,
        "duplicate_match_attribution_consistent": consistent_attribution,
        "all_search_results_untruncated": not_truncated,
        "api_query_errors": sum(bool(r.get("query_error_http_status") or r.get("query_error")) for r in results.values()),
        "decision": "PASS_PREFLIGHT" if all_resolved and all_license_and_owner and all_sources_approved and consistent_attribution and not_truncated else "UNCERTAIN_OR_FAIL",
        "sentence_metadata": unique_rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k != "sentence_metadata"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
