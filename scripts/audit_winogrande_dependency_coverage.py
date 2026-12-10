#!/usr/bin/env python3
"""Train-only spaCy dependency connectivity coverage; aggregate output only."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from audit_winogrande_train_source import (  # noqa: E402
    EOCD_RANGE, CENTRAL_RANGE, central_directory, extract_target, fetch,
)
from experiments.runtime_provenance import distribution_tree_hash  # noqa: E402

TRAIN = "winogrande_1.1/train_debiased.jsonl"
EXPECTED_MODEL_TREE = "c76f66236c59b15d4845365d5a2471d427317b9474dd1e8f68a9ef9165c54bab"
TOKEN = re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*", re.I)


def words(value: str) -> list[str]:
    return [match.group(0).casefold().replace("’", "'") for match in TOKEN.finditer(value)]


def span_token_indices(doc, wanted: list[str]) -> list[list[int]]:
    values: list[str] = []
    owners: list[int] = []
    for tok in doc:
        for match in TOKEN.finditer(tok.text):
            values.append(match.group(0).casefold().replace("’", "'"))
            owners.append(tok.i)
    spans=[]
    for i in range(len(values)-len(wanted)+1):
        if values[i:i+len(wanted)]==wanted:
            spans.append(sorted(set(owners[i:i+len(wanted)])))
    return spans


def span_head(doc, indices: list[int]) -> int:
    owned=set(indices)
    roots=[i for i in indices if doc[i].head.i not in owned or doc[i].head.i==i]
    return roots[0] if roots else indices[0]


def tree_distance(doc, first: int, second: int) -> int | None:
    ancestors={}
    node=doc[first];distance=0
    while True:
        ancestors[node.i]=distance
        if node.head.i==node.i:break
        node=node.head;distance+=1
    node=doc[second];distance=0
    while True:
        if node.i in ancestors:return ancestors[node.i]+distance
        if node.head.i==node.i:break
        node=node.head;distance+=1
    return None


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=Path("results/winogrande_dependency_graph_coverage_20261205_r1/profile.json"))
    args=ap.parse_args()
    model_tree=distribution_tree_hash("en-core-web-sm","en_core_web_sm")
    if model_tree!=EXPECTED_MODEL_TREE:
        raise RuntimeError(f"model tree mismatch: {model_tree}")
    import spacy
    from importlib import metadata
    if metadata.version("spacy")!="3.8.0" or metadata.version("en-core-web-sm")!="3.8.0":
        raise RuntimeError("unexpected spaCy/model distribution version")
    nlp=spacy.load("en_core_web_sm",disable=["ner","senter"])

    ranges=[]
    fetch(*EOCD_RANGE,ranges);cd=fetch(*CENTRAL_RANGE,ranges)
    entry=central_directory(cd)[TRAIN]
    raw=extract_target(TRAIN,entry,ranges)
    rows=[json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    stats=Counter();slot_deps=Counter();slot_pos=Counter();distances=Counter();option_heads=Counter()
    usable=0;both_paths=0;one_path=0;no_paths=0;blank_counts=Counter()
    texts=[row.get("sentence","") for row in rows]
    for row,doc in zip(rows,nlp.pipe(texts,batch_size=128)):
        blanks=[tok for tok in doc if tok.text=="_"]
        blank_counts[str(len(blanks))]+=1
        if len(blanks)!=1:
            stats["rows_not_one_blank_token"]+=1;continue
        slot=blanks[0];slot_deps[slot.dep_]+=1;slot_pos[slot.pos_]+=1
        roots=[tok for tok in doc if tok.head.i==tok.i]
        if not doc.has_annotation("DEP") or len(roots)!=1 or tree_distance(doc,slot.i,roots[0].i) is None:
            stats["rows_without_dependency_annotation"]+=1;continue
        usable+=1
        paths=[]
        for key in ("option1","option2"):
            span_words=words(row.get(key,""))
            spans=span_token_indices(doc,span_words)
            heads=[span_head(doc,indices) for indices in spans if indices]
            option_heads["option_mention_spans_"+key]+=len(spans)
            ds=[tree_distance(doc,slot.i,head) for head in heads]
            ds=[d for d in ds if d is not None]
            paths.append(min(ds) if ds else None)
            if ds: distances[str(min(ds))]+=1
        found=sum(value is not None for value in paths)
        both_paths+=found==2;one_path+=found==1;no_paths+=found==0
    n=len(rows)
    slot_rate=usable/n if n else 0
    both_rate=both_paths/n if n else 0
    report={
        "status":"PASS" if slot_rate>=0.95 and both_rate>=0.80 else "FAIL_OR_UNCERTAIN",
        "interpretation":"train-only dependency connectivity feasibility, not semantic or prediction quality",
        "rows":n,"rows_with_exactly_one_parsed_blank_and_dependency_tree":usable,"slot_parse_fraction":slot_rate,
        "rows_with_paths_to_both_options":both_paths,"both_option_path_fraction":both_rate,
        "rows_with_path_to_one_option":one_path,"rows_with_paths_to_neither_option":no_paths,
        "blank_token_count_distribution":dict(sorted(blank_counts.items())),
        "blank_dependency_labels":dict(sorted(slot_deps.items())),"blank_pos_labels":dict(sorted(slot_pos.items())),
        "option_mention_spans":dict(sorted(option_heads.items())),"shortest_path_length_counts":dict(sorted(distances.items(),key=lambda kv:int(kv[0]))),
        "train_member":TRAIN,"train_member_sha256":hashlib.sha256(raw).hexdigest(),"requested_ranges":ranges,
        "label_field_used":False,"separate_label_file_requested":False,"dev_or_test_payload_requested":False,
        "text_or_ids_saved":False,"spacy_version":metadata.version("spacy"),"model_version":metadata.version("en-core-web-sm"),
        "model_tree_sha256":model_tree,"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    if report["status"]!="PASS":raise SystemExit(2)


if __name__=="__main__":main()
