#!/usr/bin/env python3
"""Hash-only containment audit for examples in the official R89 GitHub issue."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import profile_up_tatoeba_provenance as profile


ISSUE_URL = "https://api.github.com/repos/UniversalPropositions/GOLD_Vietnamese-Tatoeba/issues/2"
REPOSITORY_BLOB = "cec20b3e72b39cc6de186126950a721550cc7ee3"
ID_RE = re.compile(r"^(?:[0-9]+|[0-9]+-[0-9]+|[0-9]+\.[0-9]+)$")


def extract_examples(body: str) -> tuple[list[dict], int]:
    examples: list[dict] = []
    unparsed_blocks = 0
    category = "unspecified"
    lines = body.splitlines()
    cursor = 0
    while cursor < len(lines):
        line = lines[cursor]
        heading = re.match(r"^#{1,6}\s*\d+[.)]\s*(.*)$", line)
        if heading:
            category = re.sub(r"\s+", " ", heading.group(1)).strip()
            cursor += 1
            continue
        paragraph = []
        while cursor < len(lines) and lines[cursor].strip():
            if re.match(r"^#{1,6}\s*\d+[.)]\s*", lines[cursor]):
                break
            paragraph.append(lines[cursor])
            cursor += 1
        explicit = []
        for item in paragraph:
            m = re.match(r"^\s*#\s*text\s*=\s*(.*)$", item)
            if m and m.group(1).strip():
                explicit.append(m.group(1).strip())
        if explicit:
            examples.extend({"category": category, "text": text} for text in explicit)
        else:
            token_rows = []
            for item in paragraph:
                fields = item.split("\t")
                if len(fields) >= 2 and ID_RE.fullmatch(fields[0]):
                    token_rows.append(fields[1])
            if token_rows:
                examples.append({"category": category, "text": " ".join(token_rows)})
            elif any("\t" in item and ID_RE.match(item.split("\t", 1)[0]) for item in paragraph):
                unparsed_blocks += 1
        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1
    return examples, unparsed_blocks


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--components", type=Path, required=True)
    args = p.parse_args()
    source = args.input.read_bytes()
    if profile.git_blob_sha1(source) != REPOSITORY_BLOB:
        raise ValueError("pinned corpus blob mismatch")
    corpus_texts = profile.extract_text_records(source)
    strict = {}
    punct = {}
    for text in corpus_texts:
        strict.setdefault(hashlib.sha256(profile.strict_normalize(text).encode()).hexdigest(), []).append(
            hashlib.sha256(profile.strict_normalize(text).encode()).hexdigest()
        )
        punct.setdefault(hashlib.sha256(profile.punctuation_normalize(text).encode()).hexdigest(), []).append(
            hashlib.sha256(profile.strict_normalize(text).encode()).hexdigest()
        )
    request = urllib.request.Request(ISSUE_URL, headers={
        "User-Agent": "legacy-architecture-revival-research/1.0",
        "Accept": "application/vnd.github+json",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        issue = json.loads(response.read())
    examples, unparsed_blocks = extract_examples(issue.get("body") or "")
    graph = json.loads(args.components.read_text())
    component_map = {row["text_sha256"]: row for row in graph["records"]}
    records = []
    for example in examples:
        normalized = profile.strict_normalize(example["text"])
        strict_hash = hashlib.sha256(normalized.encode()).hexdigest()
        punctuation_hash = hashlib.sha256(profile.punctuation_normalize(example["text"]).encode()).hexdigest()
        if strict_hash in strict:
            matched_hashes = strict[strict_hash]
            mode = "strict_normalized"
        elif punctuation_hash in punct:
            matched_hashes = punct[punctuation_hash]
            mode = "punctuation_normalized"
        else:
            matched_hashes = []
            mode = "no_match"
        records.append({
            "category": example["category"],
            "issue_example_sha256": hashlib.sha256(normalized.encode()).hexdigest(),
            "matched_corpus_text_sha256": matched_hashes,
            "matched_component_keys": sorted({component_map[h]["component_key"] for h in matched_hashes if h in component_map}),
            "match_mode": mode,
        })
    output = {
        "protocol": "R89 post-access containment; exact/punctuation match only; raw issue/corpus text and labels excluded",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "issue_number": issue.get("number"),
        "issue_state": issue.get("state"),
        "issue_created_at": issue.get("created_at"),
        "issue_updated_at": issue.get("updated_at"),
        "issue_comment_count": issue.get("comments"),
        "corpus_git_blob_sha1": REPOSITORY_BLOB,
        "corpus_text_record_count": len(corpus_texts),
        "parsed_issue_example_count": len(examples),
        "unparsed_nonempty_code_block_count": unparsed_blocks,
        "verified_subset_match_count": len({h for row in records for h in row["matched_corpus_text_sha256"] if h in component_map}),
        "verified_subset_quarantine_component_count": len({key for row in records for key in row["matched_component_keys"]}),
        "decision": "QUARANTINE_MATCHED_ROWS_AND_COMPONENTS_FROM_ALL_FUTURE_USE",
        "exact_match_example_count": sum(row["match_mode"] == "strict_normalized" for row in records),
        "punctuation_match_example_count": sum(row["match_mode"] == "punctuation_normalized" for row in records),
        "unmatched_example_count": sum(row["match_mode"] == "no_match" for row in records),
        "raw_text_written": False,
        "examples": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "examples"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
