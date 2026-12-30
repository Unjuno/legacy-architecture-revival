#!/usr/bin/env python3
"""Post-hoc sensitivity audit: all registered cue phrases as deterministic rules."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "faustus_minimal"))
import surface_extraction_h1 as exp
from marker_states import propagate, propose_collisions


def full_cue_rule(text):
    hits = [link for link in exp.LINKS if any(cue in text.lower() for cue in exp.CUES[link])]
    return hits[0] if len(hits) == 1 else None


def main():
    data = ROOT / "results/faustus_surface_h1/locked_inputs_20261204/locked_queries.jsonl"
    queries = [json.loads(line) for line in data.read_text().splitlines()]
    summary = {"status": "POST_HOC_BASELINE_SENSITIVITY_ONLY", "n_queries": len(queries), "recognized_link_statements": 0, "all_link_statements": 0, "accuracy": 0, "per_class": {}}
    records = []
    correct = 0
    for query in queries:
        predicted = {}
        for row in query["statements"]:
            link = full_cue_rule(row["text"])
            summary["all_link_statements"] += 1
            if link is not None:
                summary["recognized_link_statements"] += 1
                src, dst = row["source"], row["destination"]
                predicted.setdefault(src, []).append((link, False, dst))
                predicted.setdefault(dst, []).append((link, True, src))
        accepted = propose_collisions(propagate(predicted, query["origins"]))
        answer = any(r["suggestion_class"] == "Double Elaboration" and r["concept"] == query["target"] for r in accepted)
        ok = answer == query["gold"]
        correct += ok
        slot = summary["per_class"].setdefault(query["class"], {"correct": 0, "n": 0})
        slot["correct"] += int(ok); slot["n"] += 1
        records.append({"seed": query["seed"], "example_index": query["example_index"], "class": query["class"], "gold": query["gold"], "predicted": answer, "correct": ok})
    summary["accuracy"] = correct / len(queries)
    for value in summary["per_class"].values():
        value["accuracy"] = value["correct"] / value["n"]
    outdir = ROOT / "results/faustus_surface_h1/posthoc_fullcue_rule_20261204"
    outdir.mkdir(parents=True, exist_ok=False)
    (outdir / "predictions.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records))
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
