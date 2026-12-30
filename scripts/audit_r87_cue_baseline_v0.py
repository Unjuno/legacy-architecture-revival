#!/usr/bin/env python3
"""Pre-data design audit of symbolic A on authored templates only.

This is not benchmark evaluation: no rendered rows, entity IDs, model outputs,
training, or data split is involved. It asks whether the proposed H1 task is
already solved by the frozen lexical cue baseline at template level.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from results.faustus_r87_cue_template_design_20261207_r1.baseline_a_v0 import predict

MANIFEST = json.loads((ROOT / "experiments/faustus_r87_view_application/templates.json").read_text())

def main():
    rows = []
    correct_relation = correct_direction = exact = 0
    relation_counts = {}
    for relation, templates in MANIFEST["relations"].items():
        relation_counts[relation] = {"n": len(templates), "relation_correct": 0,
                                     "direction_correct": 0, "exact_correct": 0}
        for item in templates:
            predicted_relation, source_first = predict(item["text"])
            rel_ok = predicted_relation == relation
            dir_ok = source_first == item["source_first"]
            exact_ok = rel_ok and dir_ok
            correct_relation += rel_ok
            correct_direction += dir_ok
            exact += exact_ok
            row = relation_counts[relation]
            row["relation_correct"] += rel_ok
            row["direction_correct"] += dir_ok
            row["exact_correct"] += exact_ok
            rows.append({"relation": relation, "family": item["family"],
                         "predicted_relation": predicted_relation,
                         "gold_source_first": item["source_first"],
                         "predicted_source_first": source_first,
                         "exact_correct": exact_ok})
    result = {"status": "DESIGN_AUDIT_ONLY", "template_count": len(rows),
              "relation_accuracy": correct_relation / len(rows),
              "direction_accuracy": correct_direction / len(rows),
              "exact_edge_accuracy": exact / len(rows),
              "per_relation": relation_counts,
              "interpretation": "authored-template diagnostic only; not sampled data or H1 result",
              "rows": rows}
    print(json.dumps(result, indent=2))

if __name__ == "__main__": main()
