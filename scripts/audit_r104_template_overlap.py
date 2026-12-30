#!/usr/bin/env python3
"""Source-only template overlap audit for the R104 pre-generation gate."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "R18": ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json",
    "R19": ROOT / "experiments/faustus_r19/template_manifest_v1.json",
    "R63": ROOT / "experiments/r63_text_to_graph/template_manifest_v1.json",
}
R104 = ROOT / "experiments/r104_role_aware_pooling/template_manifest_v1.json"
THRESHOLD = 0.85


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub(r"\{(p1|p2|p3|p)\}", " PREDICATE ", text)
    text = re.sub(r"\{[^{}]+\}", " ENTITY ", text)
    return " ".join(text.split())


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", normalize(text)))


def collect(node, prefix="") -> list[tuple[str, str]]:
    out = []
    if isinstance(node, str):
        if "{" in node and "}" in node:
            out.append((prefix or "template", node))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            out.extend(collect(value, f"{prefix}[{i}]"))
    elif isinstance(node, dict):
        for key, value in node.items():
            out.extend(collect(value, f"{prefix}.{key}" if prefix else key))
    return out


def load_templates(path: Path, key: str | None = None) -> list[tuple[str, str]]:
    data = json.loads(path.read_text())
    node = data if key is None else data[key]
    return collect(node, key or "")


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 1.0


def compare(left: list[tuple[str, str]], right: list[tuple[str, str]]) -> dict:
    right_norm = {normalize(text): (item_id, text) for item_id, text in right}
    exact = []
    scores = []
    for left_id, left_text in left:
        norm = normalize(left_text)
        if norm in right_norm and not (left is right and left_id == right_norm[norm][0]):
            exact.append({"left_id": left_id, "right_id": right_norm[norm][0], "normalized": norm})
        left_tokens = tokens(left_text)
        for right_id, right_text in right:
            if left is right and left_id == right_id:
                continue
            scores.append((jaccard(left_tokens, tokens(right_text)), left_id, right_id))
    high = [
        {"jaccard": score, "left_id": left_id, "right_id": right_id}
        for score, left_id, right_id in scores if score >= THRESHOLD
    ]
    return {
        "left_count": len(left), "right_count": len(right),
        "exact_normalized_duplicates": exact,
        "pairwise_comparisons": len(scores),
        "max_token_set_jaccard": max((s[0] for s in scores), default=0.0),
        "pairs_at_or_above_0_85": high,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=R104)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest_path = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    current = load_templates(manifest_path)
    sources = {name: load_templates(path, "templates" if name in {"R18", "R19"} else None) for name, path in SOURCES.items()}
    results = {name: compare(current, old) for name, old in sources.items()}
    results["R104_within"] = compare(current, current)
    report = {
        "status": "PASS_NO_EXACT_OR_NEAR_DUPLICATES" if all(
            not item["exact_normalized_duplicates"] and not item["pairs_at_or_above_0_85"]
            for item in results.values()
        ) else "HOLD_REVIEW_REQUIRED",
        "threshold": THRESHOLD,
        "normalization": "NFC, lowercase, entity placeholders => ENTITY, relation placeholders => PREDICATE, whitespace collapse; token set Jaccard",
        "r104_template_count": len(current),
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in [manifest_path, *SOURCES.values()]},
        "comparisons": results,
        "limits": ["This is lexical overlap screening only; it cannot assess truth conditions, naturalness, or semantic equivalence."],
    }
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        out = args.output if args.output.is_absolute() else ROOT / args.output
        if out.exists():
            raise FileExistsError(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(serialized + "\n")
    print(serialized)


if __name__ == "__main__":
    main()
