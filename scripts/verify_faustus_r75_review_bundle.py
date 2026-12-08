#!/usr/bin/env python3
"""Fail-closed structural audit for the three current R75 review worksheets.

This tool only checks identity/completeness and candidate binding. It never
edits/freezes a registry and cannot establish reviewer independence or truth.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")
SPLITS = ("train", "validation", "confirmation")
PAIRS = (("train", "validation"), ("train", "confirmation"), ("validation", "confirmation"))
SEMANTIC_FIELDS = ("review_item_id", "lineage_id", "split", "label", "template_id", "template_text", "expected_source_role", "expected_target_role", "registered_truth_condition", "registered_non_entailments", "entailment_decision", "edge_direction_correct", "extra_edge_present", "naturalness_1_to_5", "reviewer_notes", "proposed_revision")
METADATA_FIELDS = ("review_item_id", "lineage_id", "split", "label", "template_id", "template_text", "reviewed_primary_trigger_phrases", "trigger_rationale", "reviewed_voice", "reviewed_construction", "reviewed_negation", "reviewed_modifiers", "reviewer_role", "review_date", "review_notes", "declared_label_trigger_inventory_reference", "surface_token_match_reference")
OVERLAP_FIELDS = ("overlap_id", "label", "normalized_phrase", "split_a", "forms_a_json", "split_b", "forms_b_json", "decision", "reviewer_role", "review_date", "rationale")
DECISIONS = {"APPROVED", "REVISE", "REJECTED"}
OVERLAP_DECISIONS = {"ACCEPT_NECESSARY_CUE", "REVISE_CANDIDATE"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm_trigger(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def valid_date(s: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def read_csv(path: Path, fields: tuple[str, ...], name: str, errors: list[str]) -> list[dict]:
    try:
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if tuple(reader.fieldnames or ()) != fields:
                errors.append(f"{name}: header mismatch")
                return []
            return list(reader)
    except Exception as exc:
        errors.append(f"{name}: cannot read: {exc}")
        return []


def expected_overlaps(registry: dict) -> dict[tuple[str,str,str,str], tuple[str,str]]:
    by_key: dict[tuple[str,str], dict[str,list[dict]]] = defaultdict(lambda: defaultdict(list))
    for lineage in registry.get("lineages", []):
        for label in LABELS:
            item = lineage["templates"][label]
            for phrase in item.get("primary_triggers", []):
                n = norm_trigger(str(phrase))
                if n:
                    by_key[(label,n)][lineage["split"]].append({
                        "review_item_id": f"{lineage['lineage_id']}-{label}",
                        "template_id": item["template_id"], "text": item["text"],
                        "declared_phrase": phrase,
                    })
    expected = {}
    for (label, phrase), groups in by_key.items():
        for a,b in PAIRS:
            if groups[a] and groups[b]:
                row_id=f"{label}-{phrase.replace(' ','_')}-{a}-{b}"
                expected[(label,phrase,a,b)] = (
                    row_id,
                    json.dumps(groups[a], ensure_ascii=False, sort_keys=True) + "\n" +
                    json.dumps(groups[b], ensure_ascii=False, sort_keys=True),
                )
    return expected


def audit(semantic_path: Path, metadata_path: Path, overlap_path: Path,
          registry_path: Path, claimed_registry_sha: str) -> dict:
    errors: list[str] = []
    registry=json.loads(registry_path.read_text())
    registry_sha=sha(registry_path)
    if claimed_registry_sha.lower() != registry_sha:
        errors.append("claimed reviewed candidate hash does not match registry")
    sem=read_csv(semantic_path,SEMANTIC_FIELDS,"semantic worksheet",errors)
    meta=read_csv(metadata_path,METADATA_FIELDS,"trigger/tag worksheet",errors)
    overlaps=read_csv(overlap_path,OVERLAP_FIELDS,"trigger-overlap worksheet",errors)

    expected={}
    for li in registry.get("lineages",[]):
        for label,item in li.get("templates",{}).items():
            rid=f"{li['lineage_id']}-{label}"
            expected[rid]={"lineage_id":li["lineage_id"],"split":li["split"],"label":label,
                "template_id":item["template_id"],"template_text":item["text"],
                "source_role":item["source_role"],"target_role":item["target_role"],
                "truth_condition":item["truth_condition"],
                "non_entailments":" | ".join(item["non_entailments"]),
                "triggers_json":json.dumps(item["primary_triggers"],ensure_ascii=False),
                "trigger_review":item.get("trigger_review",{})}
    if len(expected)!=140: errors.append(f"candidate has {len(expected)} forms; expected 140")

    def check_ids(rows:list[dict],kind:str):
        ids=[r.get("review_item_id","") for r in rows]
        counts=Counter(ids)
        if len(rows)!=len(expected): errors.append(f"{kind}: row count {len(rows)} != {len(expected)}")
        for rid in sorted(set(expected)-set(ids)): errors.append(f"{kind}: missing row {rid}")
        for rid in sorted(set(ids)-set(expected)): errors.append(f"{kind}: unknown row {rid}")
        for rid,n in counts.items():
            if not rid or n>1: errors.append(f"{kind}: blank or duplicate row id {rid!r}")
    check_ids(sem,"semantic"); check_ids(meta,"metadata")

    sem_by={r.get("review_item_id",""):r for r in sem}
    meta_by={r.get("review_item_id",""):r for r in meta}
    for rid,exp in expected.items():
        s=sem_by.get(rid,{}); m=meta_by.get(rid,{})
        for k,v in (("lineage_id",exp['lineage_id']),("split",exp['split']),("label",exp['label']),
                    ("template_id",exp['template_id']),("template_text",exp['template_text']),
                    ("expected_source_role",exp['source_role']),("expected_target_role",exp['target_role']),
                    ("registered_truth_condition",exp['truth_condition']),
                    ("registered_non_entailments",exp['non_entailments'])):
            if s.get(k,"")!=v: errors.append(f"semantic {rid}: changed {k}")
        for k,v in (("lineage_id",exp['lineage_id']),("split",exp['split']),("label",exp['label']),
                    ("template_id",exp['template_id']),("template_text",exp['template_text'])):
            if m.get(k,"")!=v: errors.append(f"metadata {rid}: changed {k}")
        for k,v in (("declared_label_trigger_inventory_reference",exp['triggers_json']),):
            if m.get(k,"")!=v: errors.append(f"metadata {rid}: changed {k}")
        dec=s.get("entailment_decision","").strip().upper()
        if dec not in DECISIONS: errors.append(f"semantic {rid}: incomplete/invalid decision")
        for k in ("edge_direction_correct","extra_edge_present"):
            if s.get(k,"").strip().upper() not in {"YES","NO"}: errors.append(f"semantic {rid}: invalid {k}")
        try:
            if int(s.get("naturalness_1_to_5", "")) not in range(1,6): raise ValueError()
        except ValueError: errors.append(f"semantic {rid}: invalid naturalness score")
        if not s.get("reviewer_notes","").strip(): errors.append(f"semantic {rid}: missing reviewer notes")
        if dec in {"REVISE","REJECTED"} and not s.get("proposed_revision","").strip(): errors.append(f"semantic {rid}: revision/rejection lacks rationale/replacement")

        try:
            phrases=json.loads(m.get("reviewed_primary_trigger_phrases",""))
            if not isinstance(phrases,list) or not phrases or any(not isinstance(x,str) or not x.strip() for x in phrases): raise ValueError()
        except Exception: errors.append(f"metadata {rid}: reviewed_primary_trigger_phrases must be a JSON array of strings")
        for k in ("trigger_rationale","reviewed_voice","reviewed_construction","reviewed_negation","reviewed_modifiers","reviewer_role","review_date","review_notes"):
            if not m.get(k,"").strip(): errors.append(f"metadata {rid}: missing {k}")
        role=m.get("reviewer_role","").lower()
        if "independent" not in role or "human" not in role: errors.append(f"metadata {rid}: reviewer role must declare independent human")
        if not valid_date(m.get("review_date","")): errors.append(f"metadata {rid}: invalid review date")
        # This candidate is immutable: if trigger phrases differ, it needs a revised exact-hash candidate and review.
        if m.get("reviewed_primary_trigger_phrases",""):
            try:
                declared=json.loads(exp['triggers_json'])
                if sorted(norm_trigger(x) for x in phrases) != sorted(norm_trigger(x) for x in declared):
                    errors.append(f"metadata {rid}: trigger changes require a new candidate hash/review")
            except Exception: pass

    expected_ov=expected_overlaps(registry)
    rows_by_key={}
    for row in overlaps:
        key=(row.get("label",""),row.get("normalized_phrase",""),row.get("split_a",""),row.get("split_b",""))
        if key in rows_by_key: errors.append(f"overlap: duplicate key {key}")
        rows_by_key[key]=row
    if len(overlaps)!=len(expected_ov): errors.append(f"overlap: row count {len(overlaps)} != {len(expected_ov)}")
    for key,(row_id,serialized_forms) in expected_ov.items():
        label,phrase,a,b=key; row=rows_by_key.get(key,{})
        expected_a,expected_b=serialized_forms.split("\n",1)
        if row.get("overlap_id","")!=row_id: errors.append(f"overlap {key}: changed row id")
        for k,v in (("forms_a_json",expected_a),("forms_b_json",expected_b)):
            if row.get(k,"")!=v: errors.append(f"overlap {key}: changed {k}")
        decision=row.get("decision","").strip().upper()
        if decision not in OVERLAP_DECISIONS: errors.append(f"overlap {key}: incomplete/invalid decision")
        if not row.get("rationale","").strip(): errors.append(f"overlap {key}: missing rationale")
        role=row.get("reviewer_role","").lower()
        if "independent" not in role or "human" not in role: errors.append(f"overlap {key}: reviewer role must declare independent human")
        if not valid_date(row.get("review_date","")): errors.append(f"overlap {key}: invalid review date")

    revisions=sum(r.get("entailment_decision","").strip().upper()!="APPROVED" for r in sem)
    overlap_revisions=sum(r.get("decision","").strip().upper()!="ACCEPT_NECESSARY_CUE" for r in overlaps)
    complete=not errors
    status=("STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENT_IDENTITY_AND_SEMANTIC_AUDIT" if complete and not revisions and not overlap_revisions
            else "COMPLETE_BUT_CANDIDATE_REVISION_REQUIRED" if complete
            else "NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED")
    return {"status":status,"candidate_sha256":registry_sha,"claimed_candidate_sha256":claimed_registry_sha,
        "semantic_sha256":sha(semantic_path),"metadata_sha256":sha(metadata_path),"overlap_sha256":sha(overlap_path),
        "expected_form_rows":len(expected),"semantic_rows":len(sem),"metadata_rows":len(meta),
        "expected_overlap_rows":len(expected_ov),"overlap_rows":len(overlaps),
        "semantic_nonapprovals":revisions,"overlap_revisions":overlap_revisions,
        "errors":errors,"limitations":["This is structural validation only; it does not establish reviewer identity, independence, conflicts, semantic correctness, or naturalness.",
        "It does not merge responses into a registry or set freeze status. A maintainer must verify identity/conflicts, create an additive registry, and run the current registry validator."]}


def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument("--semantic",type=Path,required=True);p.add_argument("--metadata",type=Path,required=True)
    p.add_argument("--overlaps",type=Path,required=True);p.add_argument("--registry",type=Path,required=True)
    p.add_argument("--claimed-candidate-sha256",required=True)
    a=p.parse_args()
    paths=[a.semantic,a.metadata,a.overlaps,a.registry]
    paths=[x if x.is_absolute() else ROOT/x for x in paths]
    result=audit(paths[0],paths[1],paths[2],paths[3],a.claimed_candidate_sha256)
    print(json.dumps(result,indent=2,sort_keys=True))
    if result['status']=="NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED": raise SystemExit(2)

if __name__=="__main__":main()
