#!/usr/bin/env python3
"""Independent semantic audit for a generated R10 train/validation archive."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

VECTORS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
EXPECTED = {v: k for k, v in VECTORS.items()}


def independent_path(coords: dict[str, tuple[int, int]], start: str, goal: str) -> list[str]:
    queue = [start]
    paths = {start: []}
    for u in queue:
        if u == goal:
            return paths[u]
        x, y = coords[u]
        for name, (nx, ny) in coords.items():
            dx, dy = nx - x, ny - y
            d = EXPECTED.get((dx, dy))
            if d is not None and name not in paths:
                paths[name] = paths[u] + [d]
                queue.append(name)
    raise ValueError("disconnected graph")


def audit(path: Path, expected_split: str) -> dict:
    errors = []
    records = [json.loads(line) for line in path.read_text().splitlines() if line]
    ids = set()
    all_worlds = set()
    for r in records:
        sid = int(r["story_id"])
        if r["split"] != expected_split:
            errors.append(f"split:{sid}")
        key = (r["split"], int(r["seed"]), sid)
        if key in ids:
            errors.append(f"duplicate_story:{sid}")
        ids.add(key)
        coords = {k: tuple(v) for k, v in r["audit_only"]["coordinates"].items()}
        if len(coords) not in (5, 6) or len(set(coords.values())) != len(coords):
            errors.append(f"coordinates:{sid}")
        nodes = set(coords)
        edge_set = set()
        for f in r["facts"]:
            a, b, d = f["subject"], f["object"], f["direction"]
            if a not in nodes or b not in nodes or a == b or d not in VECTORS:
                errors.append(f"fact_schema:{sid}")
                continue
            delta = coords[a][0] - coords[b][0], coords[a][1] - coords[b][1]
            if VECTORS[d] != delta:
                errors.append(f"fact_semantics:{sid}")
            pair = frozenset((a, b))
            if pair in edge_set:
                errors.append(f"duplicate_edge:{sid}")
            edge_set.add(pair)
        if len(edge_set) != len(nodes) - 1:
            errors.append(f"tree_edge_count:{sid}")
        qs = r["queries"]
        expected_pairs = {(a, b) for a in nodes for b in nodes if a != b}
        got_pairs = {(q["source"], q["target"]) for q in qs}
        if got_pairs != expected_pairs or len(qs) != len(expected_pairs):
            errors.append(f"query_coverage:{sid}")
        for q in qs:
            gold = independent_path(coords, q["source"], q["target"])
            if gold != q["gold"]:
                errors.append(f"gold_path:{sid}:{q['source']}:{q['target']}")
            if len(gold) == 0 or len(gold) > len(nodes) - 1:
                errors.append(f"path_length:{sid}")
        # Test fresh-world uniqueness by story payload digest, without using
        # any official bAbI split or example text.
        digest = hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()
        if digest in all_worlds:
            errors.append(f"duplicate_payload:{sid}")
        all_worlds.add(digest)
    return {"status": "PASS" if not errors else "FAIL", "split": expected_split,
            "stories": len(records), "facts": sum(len(r["facts"]) for r in records),
            "queries": sum(len(r["queries"]) for r in records),
            "error_count": len(errors), "errors": errors[:50],
            "archive_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--split", required=True, choices=("train", "validation"))
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    result = audit(args.input, args.split)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
