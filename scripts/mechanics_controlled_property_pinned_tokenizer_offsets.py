#!/usr/bin/env python3
"""Offline pinned-fast-tokenizer span-alignment mechanics check."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/controlled_property_inheritance"))
import runtime  # noqa: E402

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git_blob_hash(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def align(text: str, offsets: list[tuple[int, int]], spans: list[tuple[str, str]]) -> list[str]:
    char_spans = []
    for surface, kind in spans:
        if text.count(surface) != 1:
            raise ValueError(f"fixture symbol occurrence is not unique: {surface}")
        start = text.index(surface)
        char_spans.append((start, start + len(surface), kind))
    labels = ["O"] * len(offsets)
    for token_index, (left, right) in enumerate(offsets):
        if left == right:
            continue
        overlaps = [(start, end, kind) for start, end, kind in char_spans if left < end and right > start]
        if len(overlaps) > 1:
            raise ValueError("token overlaps two typed spans")
        if not overlaps:
            continue
        start, end, kind = overlaps[0]
        if left < start or right > end:
            raise ValueError("tokenizer token crosses a typed-span boundary")
        labels[token_index] = ("B-" if left == start else "I-") + kind
    for start, end, kind in char_spans:
        hits = [i for i, (left, right) in enumerate(offsets) if left < end and right > start]
        if not hits or offsets[hits[0]][0] != start or offsets[hits[-1]][1] != end:
            raise ValueError("tokenizer offsets do not exactly cover typed symbol")
        if labels[hits[0]] != f"B-{kind}" or any(labels[i] != f"I-{kind}" for i in hits[1:]):
            raise ValueError("aligned BIO tags do not cover symbol exactly")
    return labels


def main() -> int:
    from huggingface_hub import hf_hub_download
    from transformers import AutoTokenizer

    meta = json.loads((ROOT / "results/controlled_property_inheritance_preflight_20261208_r1/preflight_manifest.json").read_text())
    tokenizer_json = Path(hf_hub_download(MODEL, "tokenizer.json", revision=REVISION, local_files_only=True))
    config_json = Path(hf_hub_download(MODEL, "config.json", revision=REVISION, local_files_only=True))
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, use_fast=True, local_files_only=True, trust_remote_code=False)
    if not tokenizer.is_fast:
        raise RuntimeError("pinned tokenizer is not fast")
    spec = json.loads((ROOT / "experiments/controlled_property_inheritance/study_spec_001.json").read_text())
    cases = []
    for relation, parts in spec["surface_templates"].items():
        if relation == "query":
            continue
        for partition, forms in parts.items():
            for form_index, template in enumerate(forms):
                symbols = {"ENTITY": "entity_63", "CATEGORY": "category_31", "VALUE": "value_31"}
                text = template.format(**symbols)
                typed = [(symbols["ENTITY"], "ENTITY"), (symbols["CATEGORY"], "CATEGORY")] if relation == "instance_of" else [(symbols["CATEGORY"], "CATEGORY"), (symbols["VALUE"], "VALUE")]
                encoded = tokenizer(text, add_special_tokens=True, truncation=True, max_length=64, return_offsets_mapping=True)
                offsets = [tuple(pair) for pair in encoded["offset_mapping"]]
                full_length = len(tokenizer(text, add_special_tokens=True, truncation=False)["input_ids"])
                if full_length != len(encoded["input_ids"]):
                    raise ValueError("registered fact fixture unexpectedly truncates at 64 tokens")
                labels = align(text, offsets, typed)
                decoded = runtime.decode_bio_fact_offsets(text, offsets, labels)
                expected = ("instance_of", symbols["ENTITY"], symbols["CATEGORY"]) if relation == "instance_of" else ("has_property", symbols["CATEGORY"], symbols["VALUE"])
                if decoded != expected:
                    raise ValueError("offset BIO decoder changed typed relation")
                cases.append({"relation": relation, "partition": partition, "template_index": form_index, "tokens": len(encoded["input_ids"]), "decoded": decoded})

    got_tokenizer_hash = file_hash(tokenizer_json)
    expected_tokenizer_blob = meta["models"][MODEL]["files"]["tokenizer.json"]["git_blob"]
    got_tokenizer_blob = git_blob_hash(tokenizer_json)
    if got_tokenizer_blob != expected_tokenizer_blob:
        raise ValueError("cached pinned tokenizer.json does not match the pinned Hub Git blob")
    got_config_blob = git_blob_hash(config_json)
    expected_config_blob = meta["models"][MODEL]["files"]["config.json"]["git_blob"]
    if got_config_blob != expected_config_blob:
        raise ValueError("cached pinned config.json does not match the pinned Hub Git blob")
    report = {
        "status": "PASS_PINNED_TOKENIZER_OFFLINE_MECHANICS_ONLY",
        "model_id": MODEL,
        "revision": REVISION,
        "tokenizer_class": type(tokenizer).__name__,
        "is_fast": tokenizer.is_fast,
        "tokenizer_json_sha256": got_tokenizer_hash,
        "tokenizer_json_git_blob": got_tokenizer_blob,
        "expected_tokenizer_json_git_blob": expected_tokenizer_blob,
        "config_json_sha256": file_hash(config_json),
        "config_json_git_blob": got_config_blob,
        "expected_config_json_git_blob": expected_config_blob,
        "fixture_cases": len(cases),
        "cases": cases,
        "scope": "pinned fast-tokenizer offsets on rendered synthetic template strings only; no model weights, registered rows, labels, or task accuracy",
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
