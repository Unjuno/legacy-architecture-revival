"""Metadata-only audit of RAMS 1.0c JSONL records.

The scanner reads only top-level doc_key, split, source_url, and sentences
(to count tokens). All annotation and other fields are skipped as raw JSON
subtrees. It prints aggregate counts only and never writes document keys,
URLs, tokens, or annotation fields.
"""

import argparse
import json
import tarfile
from collections import Counter, defaultdict


DECODER = json.JSONDecoder()
ALLOWED = {"doc_key", "split", "source_url", "sentences"}


def skip_space(line, pos):
    while pos < len(line) and line[pos] in " \t\r\n":
        pos += 1
    return pos


def skip_json_value(line, pos):
    pos = skip_space(line, pos)
    if pos >= len(line):
        raise ValueError("missing JSON value")
    if line[pos] == '"':
        _, end = DECODER.raw_decode(line, pos)
        return end
    if line[pos] in "[{":
        stack = ["]" if line[pos] == "[" else "}"]
        pos += 1
        in_string = False
        escaped = False
        while pos < len(line) and stack:
            char = line[pos]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
            elif char == '"':
                in_string = True
            elif char == "[":
                stack.append("]")
            elif char == "{":
                stack.append("}")
            elif char in "]}":
                if not stack or char != stack[-1]:
                    raise ValueError("malformed nested JSON structure")
                stack.pop()
            pos += 1
        if stack or in_string:
            raise ValueError("truncated nested JSON value")
        return pos
    while pos < len(line) and line[pos] not in ",]} \t\r\n":
        pos += 1
    return pos


def read_top_level_metadata(line, include_sentences=False):
    pos = skip_space(line, 0)
    if pos >= len(line) or line[pos] != "{":
        raise ValueError("record must be a JSON object")
    pos += 1
    result = {}
    while True:
        pos = skip_space(line, pos)
        if pos >= len(line):
            raise ValueError("truncated JSON object")
        if line[pos] == "}":
            pos += 1
            break
        key, pos = DECODER.raw_decode(line, pos)
        if not isinstance(key, str):
            raise ValueError("object key must be a string")
        pos = skip_space(line, pos)
        if pos >= len(line) or line[pos] != ":":
            raise ValueError("missing object key separator")
        pos += 1
        pos = skip_space(line, pos)
        if key in ALLOWED:
            if key in result:
                raise ValueError("duplicate allowed metadata key")
            result[key], pos = DECODER.raw_decode(line, pos)
        else:
            pos = skip_json_value(line, pos)
        pos = skip_space(line, pos)
        if pos < len(line) and line[pos] == ",":
            pos += 1
            continue
        if pos < len(line) and line[pos] == "}":
            pos += 1
            break
        raise ValueError("expected object separator")
    if line[skip_space(line, pos):].strip():
        raise ValueError("trailing data after JSON object")
    missing = ALLOWED.difference(result)
    if missing:
        raise ValueError("missing required metadata fields")
    sentences = result["sentences"]
    if not isinstance(sentences, list) or any(not isinstance(s, list) for s in sentences):
        raise ValueError("sentences must be a list of token lists")
    if any(not isinstance(token, str) for sentence in sentences for token in sentence):
        raise ValueError("sentence tokens must be strings")
    metadata = {
        "doc_key": result["doc_key"],
        "split": result["split"],
        "source_url": result["source_url"],
        "sentence_count": len(sentences),
        "token_count": sum(map(len, sentences)),
        "max_sentence_tokens": max(map(len, sentences), default=0),
    }
    if include_sentences:
        metadata["sentences"] = sentences
    return metadata


def audit(archive_path):
    totals = Counter()
    doc_keys = set()
    url_splits = defaultdict(set)
    url_counts = Counter()
    split_counts = Counter()
    missing_urls = 0
    mismatched_split_field = 0
    duplicate_doc_keys = 0
    token_count_bins = Counter()
    max_tokens = 0
    with tarfile.open(archive_path, "r:gz") as archive:
        for split in ("train", "dev", "test"):
            member_name = f"RAMS_1.0c/data/{split}.jsonlines"
            member = archive.getmember(member_name)
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError("JSONL member is not a regular readable file")
            for line_number, raw in enumerate(stream, start=1):
                try:
                    metadata = read_top_level_metadata(raw.decode("utf-8"))
                except Exception as exc:
                    raise ValueError(f"metadata parse failure in {split}, line {line_number}: {type(exc).__name__}") from None
                if metadata["split"] != split:
                    mismatched_split_field += 1
                if metadata["doc_key"] in doc_keys:
                    duplicate_doc_keys += 1
                doc_keys.add(metadata["doc_key"])
                url = metadata["source_url"]
                if not isinstance(url, str) or not url.strip():
                    missing_urls += 1
                else:
                    url_splits[url].add(split)
                    url_counts[(split, url)] += 1
                split_counts[split] += 1
                totals[f"sentences_{split}"] += metadata["sentence_count"]
                totals[f"tokens_{split}"] += metadata["token_count"]
                max_tokens = max(max_tokens, metadata["token_count"])
                token_count_bins["gt_512" if metadata["token_count"] > 512 else "le_512"] += 1
    overlapping_urls = sum(1 for split_set in url_splits.values() if len(split_set) > 1)
    duplicate_url_rows = sum(count - 1 for count in url_counts.values() if count > 1)
    repeated_url_groups = sum(1 for count in url_counts.values() if count > 1)
    return {
        "split_records": dict(split_counts),
        "unique_exact_source_url_groups_by_split": {
            split: sum(1 for (group_split, _url) in url_counts if group_split == split)
            for split in ("train", "dev", "test")
        },
        "unique_doc_keys": len(doc_keys),
        "duplicate_doc_keys": duplicate_doc_keys,
        "missing_source_urls": missing_urls,
        "exact_source_urls_repeated_within_split_groups": repeated_url_groups,
        "rows_beyond_first_in_exact_source_url_groups": duplicate_url_rows,
        "source_urls_spanning_multiple_splits": overlapping_urls,
        "split_field_mismatches": mismatched_split_field,
        "sentence_counts": {split: totals[f"sentences_{split}"] for split in ("train", "dev", "test")},
        "token_counts": {split: totals[f"tokens_{split}"] for split in ("train", "dev", "test")},
        "records_with_gt_512_word_tokens": token_count_bins["gt_512"],
        "max_record_word_tokens": max_tokens,
    }


def self_test():
    row = json.dumps({
        "doc_key": "fixture", "split": "train", "source_url": "https://invalid.example/fixture",
        "sentences": [["text", "only"]], "gold_evt_links": [["do not inspect"]],
        "nested": {"quoted": "brace } and quote \\\" safely skipped", "array": [1, 2]},
    })
    parsed = read_top_level_metadata(row)
    assert parsed["token_count"] == 2
    assert parsed["doc_key"] == "fixture"
    assert set(parsed) == {"doc_key", "split", "source_url", "sentence_count", "token_count", "max_sentence_tokens"}
    print("PASS: metadata scanner reads allowed keys and skips annotation subtrees")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.archive:
        parser.error("archive path required unless --self-test is set")
    print(json.dumps(audit(args.archive), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
