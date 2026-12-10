#!/usr/bin/env python3
"""Data-free structural audit for the R87 project-authored template manifest."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "experiments/faustus_r87_view_application/templates.json"
RELATIONS = ("I", "D", "S", "C", "F", "V")
EXPECTED_SPLITS = {"train": list(range(8)), "development": [8, 9],
                   "confirmation": [10, 11]}


def main():
    data = json.loads(MANIFEST.read_text())
    if data["split_families"] != EXPECTED_SPLITS:
        raise AssertionError("template family split changed")
    if set(data["relations"]) != set(RELATIONS):
        raise AssertionError("relation classes differ from frozen six-link target")
    seen = set()
    rows = 0
    direction_checks = 0
    for relation in RELATIONS:
        templates = data["relations"][relation]
        if [item["family"] for item in templates] != list(range(12)):
            raise AssertionError(f"{relation}: families must be exactly 0..11")
        for item in templates:
            text = item["text"]
            if text.count("{a}") != 1 or text.count("{b}") != 1:
                raise AssertionError(f"{relation}/{item['family']}: placeholders must occur once")
            norm = re.sub(r"\s+", " ", text.lower()).strip()
            if norm in seen:
                raise AssertionError(f"duplicate normalized template: {relation}/{item['family']}")
            seen.add(norm)
            if item["source_first"] is not isinstance_placeholder_first(text):
                raise AssertionError(f"{relation}/{item['family']}: source_first mismatch")
            direction_checks += 1
            rows += 1
    result = {"status": "PASS", "template_count": rows,
              "relation_count": len(RELATIONS),
              "split_family_counts": {k: len(v) for k, v in EXPECTED_SPLITS.items()},
              "placeholder_direction_checks": direction_checks,
              "scope": "manifest structure only; no benchmark text rows generated"}
    print(json.dumps(result, indent=2))


def isinstance_placeholder_first(text):
    return text.index("{a}") < text.index("{b}")


if __name__ == "__main__":
    main()
