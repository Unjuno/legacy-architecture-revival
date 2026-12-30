#!/usr/bin/env python3
"""Prepare a metadata-current, still-unreviewed R75 v8 r8 review candidate.

This carries the exact v8 r7 English forms forward without changing them,
refreshes required source-document bindings, and adds blank reviewer-owned
trigger fields. It never marks a form approved or authorizes data generation.
"""
from __future__ import annotations
import argparse, copy, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments/faustus_r75/template_registry_candidate_v8_r7.json"
BOUND = {
    "r75_plan": "research/R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md",
    "amendment_001": "research/R75_PREREGISTRATION_AMENDMENT_001.md",
    "amendment_002": "research/R75_PREREGISTRATION_AMENDMENT_002.md",
    "amendment_003": "research/R75_PREREGISTRATION_AMENDMENT_003.md",
    "amendment_004": "research/R75_PREREGISTRATION_AMENDMENT_004.md",
    "amendment_005": "research/R75_PREREGISTRATION_AMENDMENT_005.md",
    "amendment_007": "research/R75_PREREGISTRATION_AMENDMENT_007.md",
    "amendment_008": "research/R75_PREREGISTRATION_AMENDMENT_008.md",
    "source_crosswalk": "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md",
    "audit_spec": "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    out = args.output if args.output.is_absolute() else ROOT / args.output
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    original = json.loads(SOURCE.read_text())
    candidate = copy.deepcopy(original)
    exact_forms = []
    for lineage in candidate["lineages"]:
        for label, item in lineage["templates"].items():
            exact_forms.append((lineage["lineage_id"], label,
                                json.dumps(item, sort_keys=True, ensure_ascii=False)))
            if item.get("review", {}).get("decision") != "PENDING":
                raise ValueError("source candidate unexpectedly contains a non-pending decision")
            phrases = item.get("primary_triggers")
            if not isinstance(phrases, list) or not phrases:
                raise ValueError(f"missing trigger inventory for {item['template_id']}")
            item["trigger_review"] = {
                "phrases": list(phrases),
                "reviewer_role": "PENDING_INDEPENDENT_HUMAN_REVIEW",
                "review_date": None,
                "rationale": "",
            }
    if len(exact_forms) != 140:
        raise ValueError(f"expected 140 forms, got {len(exact_forms)}")
    candidate["status"] = "DRAFT_REQUIRES_INDEPENDENT_HUMAN_REVIEW"
    candidate["generation_status"] = "NO_DATA_GENERATED"
    candidate["source_hashes"] = {key: sha(ROOT / rel) for key, rel in BOUND.items()}
    candidate["parent_registry_path"] = "experiments/faustus_r75/template_registry_candidate_v8_r7.json"
    candidate["parent_registry_sha256"] = sha(SOURCE)
    candidate["trigger_overlap_adjudications"] = []
    candidate["builder_sha256"] = sha(Path(__file__))
    candidate["decision_note"] = (
        "v8 r8 is a metadata-current review candidate derived from v8 r7. Exact English forms, "
        "truth conditions, roles, and author-declared trigger inventories are byte-for-byte unchanged. "
        "No semantic or trigger review is claimed: all 140 exact forms and trigger annotations remain "
        "pending independent human review, all cross-split trigger overlaps remain unadjudicated, and "
        "generation_status is NO_DATA_GENERATED. This candidate is not freeze-ready."
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(candidate, indent=2, ensure_ascii=False) + "\n")
    reloaded = json.loads(out.read_text())
    new_forms = []
    for lineage in reloaded["lineages"]:
        for label, item in lineage["templates"].items():
            item_without_new_blank_field = {key: value for key, value in item.items()
                                            if key != "trigger_review"}
            new_forms.append((lineage["lineage_id"], label,
                              json.dumps(item_without_new_blank_field, sort_keys=True,
                                         ensure_ascii=False)))
    if exact_forms != new_forms:
        out.unlink()
        raise RuntimeError("text/identity/role ordering changed while preparing successor")
    print(json.dumps({
        "status": "DRAFT_REVIEW_CANDIDATE_PREPARED_NOT_FROZEN",
        "output": str(out.relative_to(ROOT)),
        "candidate_sha256": sha(out),
        "parent_sha256": sha(SOURCE),
        "forms": len(exact_forms),
        "all_exact_forms_unchanged": True,
        "all_semantic_reviews_pending": True,
        "all_trigger_reviews_pending": True,
        "trigger_overlap_adjudications": 0,
        "task_rows_generated": 0,
    }, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
