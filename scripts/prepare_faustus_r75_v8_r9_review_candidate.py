#!/usr/bin/env python3
"""Prepare R75 v8 r9 from r8 with one author-side direction repair.

This is a draft-only revision. It preserves all pending review fields and does
not authorize data generation. The change fixes an apparent parent→child
surface direction in the D edge form L020-D; reviewers must still judge every
exact form in r9 independently.
"""
from __future__ import annotations
import argparse, copy, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments/faustus_r75/template_registry_candidate_v8_r8.json"
OLD = "The taxonomy connects general class {b} to its narrower subclass {a}."
NEW = "In the taxonomy, narrower class {a} is a descendant of general class {b}."


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    out = args.output if args.output.is_absolute() else ROOT / args.output
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    source_bytes = SOURCE.read_bytes()
    source = json.loads(source_bytes)
    candidate = copy.deepcopy(source)
    matches = []
    for lineage in candidate["lineages"]:
        for label, item in lineage["templates"].items():
            if item["template_id"] == "R75V8-L020-D":
                matches.append(item)
    if len(matches) != 1 or matches[0]["text"] != OLD:
        raise ValueError("expected exactly one unchanged L020-D source form")
    if candidate.get("status") != "DRAFT_REQUIRES_INDEPENDENT_HUMAN_REVIEW":
        raise ValueError("parent is not an unreviewed draft")
    matches[0]["text"] = NEW
    candidate["parent_registry_path"] = "experiments/faustus_r75/template_registry_candidate_v8_r8.json"
    candidate["parent_registry_sha256"] = hashlib.sha256(source_bytes).hexdigest()
    candidate["builder_sha256"] = sha(Path(__file__))
    candidate["decision_note"] = (
        "v8 r9 is an additive draft successor to v8 r8. Author-side source-text prescreen flagged "
        "L020-D as potentially describing the hierarchy edge from general class b to narrower class a, "
        "opposite the registered subclass(a)->superclass(b) direction. It was revised to state that a "
        "is a descendant of b. All other forms and review fields are carried forward unchanged. This "
        "repair is not independent human approval; all 140 forms, trigger annotations, and exact-overlap "
        "adjudications remain pending. No data are generated and the registry is not freeze-ready."
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(candidate, indent=2, ensure_ascii=False) + "\n")
    reloaded = json.loads(out.read_text())
    if reloaded["lineages"][19]["templates"]["D"]["text"] != NEW:
        out.unlink()
        raise RuntimeError("candidate write did not preserve the intended single correction")
    print(json.dumps({
        "status": "DRAFT_REVIEW_CANDIDATE_PREPARED_NOT_FROZEN",
        "output": str(out.relative_to(ROOT)),
        "candidate_sha256": sha(out),
        "parent_sha256": sha(SOURCE),
        "changed_form": "R75V8-L020-D",
        "old_text": OLD,
        "new_text": NEW,
        "all_reviews_pending": True,
        "task_rows_generated": 0,
    }, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
