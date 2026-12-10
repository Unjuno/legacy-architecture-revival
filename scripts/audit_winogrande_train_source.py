#!/usr/bin/env python3
"""Range-fetch only WinoGrande v1.1 debiased train members and summarize schema."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import urllib.request
import zlib
from collections import Counter
from pathlib import Path

URL = "https://storage.googleapis.com/ai2-mosaic/public/winogrande/winogrande_1.1.zip"
SIZE = 3_395_492
ETAG = '"0b094021c14b2141eacfdc8e7bf96f03"'
EOCD_RANGE = (3_395_470, 3_395_491)
CENTRAL_RANGE = (3_393_309, 3_395_469)
TARGETS = {
    "winogrande_1.1/train_debiased.jsonl",
    "winogrande_1.1/train_debiased-labels.lst",
}


def fetch(start: int, end: int, log: list[dict[str, object]]) -> bytes:
    req = urllib.request.Request(URL, headers={"User-Agent": "legacy-architecture-revival-r42", "Range": f"bytes={start}-{end}"})
    with urllib.request.urlopen(req, timeout=30) as response:
        content_range = response.headers.get("Content-Range")
        etag = response.headers.get("ETag")
        expected_range = f"bytes {start}-{end}/{SIZE}"
        if response.status != 206 or content_range != expected_range or etag != ETAG:
            raise RuntimeError(f"unexpected response for bytes={start}-{end}: status={response.status}, range={content_range}, etag={etag}")
        body = response.read()
    if len(body) != end - start + 1:
        raise RuntimeError(f"range length mismatch for bytes={start}-{end}: {len(body)}")
    log.append({"range": [start, end], "bytes": len(body), "etag": etag, "content_range": content_range})
    return body


def central_directory(raw: bytes) -> dict[str, dict[str, int]]:
    entries: dict[str, dict[str, int]] = {}
    offset = 0
    while offset < len(raw):
        values = struct.unpack_from("<4s6H3L5H2L", raw, offset)
        if values[0] != b"PK\x01\x02":
            raise RuntimeError(f"bad central directory signature at {offset}")
        name_len, extra_len, comment_len = values[10:13]
        name = raw[offset + 46:offset + 46 + name_len].decode("utf-8")
        entries[name] = {
            "method": values[4], "crc32": values[7], "compressed_size": values[8],
            "uncompressed_size": values[9], "local_offset": values[16],
        }
        offset += 46 + name_len + extra_len + comment_len
    if offset != len(raw):
        raise RuntimeError("central directory length mismatch")
    return entries


def extract_target(name: str, entry: dict[str, int], log: list[dict[str, object]]) -> bytes:
    local = fetch(entry["local_offset"], entry["local_offset"] + 29, log)
    values = struct.unpack("<4s5H3L2H", local)
    if values[0] != b"PK\x03\x04":
        raise RuntimeError(f"bad local file header for {name}")
    filename_len, extra_len = values[-2:]
    payload_start = entry["local_offset"] + 30 + filename_len + extra_len
    payload_end = payload_start + entry["compressed_size"] - 1
    compressed = fetch(payload_start, payload_end, log)
    if entry["method"] == 8:
        payload = zlib.decompress(compressed, -15)
    elif entry["method"] == 0:
        payload = compressed
    else:
        raise RuntimeError(f"unsupported ZIP compression method {entry['method']} for {name}")
    if len(payload) != entry["uncompressed_size"]:
        raise RuntimeError(f"uncompressed size mismatch for {name}")
    if zlib.crc32(payload) & 0xFFFFFFFF != entry["crc32"]:
        raise RuntimeError(f"ZIP CRC mismatch for {name}")
    return payload


def summarize(jsonl: bytes, labels_raw: bytes) -> dict[str, object]:
    lines = jsonl.decode("utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    labels = [line.strip() for line in labels_raw.decode("utf-8").splitlines() if line.strip()]
    if not rows or len(rows) != len(labels):
        raise RuntimeError(f"row/label count mismatch: {len(rows)} rows vs {len(labels)} labels")
    key_sets = {tuple(sorted(row)) for row in rows}
    if len(key_sets) != 1:
        raise RuntimeError(f"inconsistent JSON keys across rows: {len(key_sets)} schemas")
    schema = list(next(iter(key_sets)))
    id_field = next((key for key in ("qID", "qid", "id") if key in rows[0]), None)
    if id_field is None:
        raise RuntimeError(f"no recognized identifier field in schema: {schema}")
    ids = [str(row[id_field]) for row in rows]
    if len(set(ids)) != len(ids):
        raise RuntimeError("duplicate question IDs")
    if set(labels) != {"1", "2"}:
        raise RuntimeError(f"unexpected label inventory: {sorted(set(labels))}")
    inline_answer = next((key for key in ("answer", "label") if key in rows[0]), None)
    inline_match = None
    if inline_answer:
        inline = [str(row[inline_answer]) for row in rows]
        inline_match = inline == labels
        if not inline_match:
            raise RuntimeError("inline answers disagree with separate label member")
    sent_key = next((key for key in ("sentence", "text") if key in rows[0]), None)
    option_keys = ("option1", "option2")
    if sent_key is None or not all(key in rows[0] for key in option_keys):
        raise RuntimeError(f"required sentence/options missing from schema: {schema}")
    empty_fields = Counter()
    one_blank = 0
    normalized_questions = []
    for row in rows:
        for key in (sent_key, *option_keys):
            if not isinstance(row[key], str) or not row[key].strip():
                empty_fields[key] += 1
        sentence = row[sent_key]
        one_blank += sentence.count("_") == 1
        normalized_questions.append(" ".join(" ".join((sentence, row["option1"], row["option2"])).casefold().split()))
    label_counts = Counter(labels)
    return {
        "rows": len(rows), "labels": len(labels), "schema": schema, "identifier_field": id_field,
        "unique_ids": len(set(ids)), "label_counts": dict(sorted(label_counts.items())),
        "inline_answer_field": inline_answer, "inline_answer_matches_separate_labels": inline_match,
        "sentences_with_exactly_one_blank": one_blank, "duplicate_normalized_question_option_sets": len(normalized_questions) - len(set(normalized_questions)),
        "empty_required_fields": dict(empty_fields),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("results/winogrande_train_source_preflight_20261205_r1/profile.json"))
    args = ap.parse_args()
    request_log: list[dict[str, object]] = []
    eocd = fetch(*EOCD_RANGE, request_log)
    e = struct.unpack("<4s4H2LH", eocd)
    if e[0] != b"PK\x05\x06" or e[4] != 20:
        raise RuntimeError("unexpected WinoGrande ZIP end record/entry count")
    if e[5] != CENTRAL_RANGE[1] - CENTRAL_RANGE[0] + 1 or e[6] != CENTRAL_RANGE[0]:
        raise RuntimeError("official archive central directory offsets changed")
    cd = fetch(*CENTRAL_RANGE, request_log)
    entries = central_directory(cd)
    if not TARGETS.issubset(entries):
        raise RuntimeError(f"required debiased train members absent: {sorted(TARGETS-set(entries))}")
    members: dict[str, bytes] = {}
    for name in sorted(TARGETS):
        members[name] = extract_target(name, entries[name], request_log)
    json_name = "winogrande_1.1/train_debiased.jsonl"
    label_name = "winogrande_1.1/train_debiased-labels.lst"
    summary = summarize(members[json_name], members[label_name])
    source_hashes = {name: hashlib.sha256(data).hexdigest() for name, data in members.items()}
    audit = {
        "status": "PASS" if summary["rows"] == 9248 and summary["rows"] == summary["labels"] else "FAIL",
        "archive_url": URL, "archive_size": SIZE, "archive_etag": ETAG,
        "archive_members_in_directory": len(entries), "requested_train_members": sorted(TARGETS),
        "requested_ranges": request_log, "train_member_sha256_uncompressed": source_hashes,
        "train_schema_summary": summary, "dev_or_test_payload_requested": False,
        "source_rows_saved": False, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(audit, indent=2, ensure_ascii=False))
    if audit["status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
