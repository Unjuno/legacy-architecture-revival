#!/usr/bin/env python3
"""Explain R44 dependency coverage losses with train-only aggregate diagnostics."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/"scripts"))
from audit_winogrande_train_source import EOCD_RANGE,CENTRAL_RANGE,central_directory,extract_target,fetch
from audit_winogrande_dependency_coverage import tree_distance
from experiments.runtime_provenance import distribution_tree_hash

TRAIN="winogrande_1.1/train_debiased.jsonl"
EXPECTED_MODEL_TREE="c76f66236c59b15d4845365d5a2471d427317b9474dd1e8f68a9ef9165c54bab"
TOKEN=re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*",re.I)


def lex(text: str):
    return [(m.group(0).casefold().replace("’","'"),m.start(),m.end()) for m in TOKEN.finditer(text)]


def exact_raw_spans(sentence: str, option: str):
    sent=lex(sentence.replace("_"," "));needle=[x[0] for x in lex(option)]
    spans=[]
    for i in range(len(sent)-len(needle)+1):
        if [x[0] for x in sent[i:i+len(needle)]]==needle:
            spans.append((sent[i][1],sent[i+len(needle)-1][2]))
    return spans


def spacy_spans(doc, option: str):
    needle=[x[0] for x in lex(option)]
    values=[];owners=[]
    for tok in doc:
        for word,_,_ in lex(tok.text):values.append(word);owners.append(tok.i)
    spans=[]
    for i in range(len(values)-len(needle)+1):
        if values[i:i+len(needle)]==needle:spans.append(sorted(set(owners[i:i+len(needle)])))
    return spans


def overlap_tokens(doc,start,end):
    return [t.i for t in doc if not t.is_space and t.idx<end and t.idx+len(t.text)>start]


def span_head(doc,indices):
    owned=set(indices)
    roots=[i for i in indices if doc[i].head.i not in owned or doc[i].head.i==i]
    return roots[0] if roots else indices[0]


def closest_path(doc,slot,heads):
    ds=[tree_distance(doc,slot,h) for h in heads]
    ds=[d for d in ds if d is not None]
    return min(ds) if ds else None


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=Path("results/winogrande_dependency_breakdown_20261205_r1/profile.json"))
    a=ap.parse_args()
    tree_hash=distribution_tree_hash("en-core-web-sm","en_core_web_sm")
    if tree_hash!=EXPECTED_MODEL_TREE:raise RuntimeError("spaCy model tree hash mismatch")
    import spacy
    from importlib import metadata
    if metadata.version("spacy")!="3.8.0" or metadata.version("en-core-web-sm")!="3.8.0":raise RuntimeError("spaCy/model version mismatch")
    nlp=spacy.load("en_core_web_sm",disable=["ner","senter"])
    ranges=[];fetch(*EOCD_RANGE,ranges);cd=fetch(*CENTRAL_RANGE,ranges);entry=central_directory(cd)[TRAIN];raw=extract_target(TRAIN,entry,ranges)
    rows=[json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    counts=Counter();root_counts=Counter();sent_counts=Counter();blank_dep=Counter();blank_pos=Counter()
    raw_presence=Counter();spacy_presence=Counter();char_mapped=Counter();same_sentence=Counter();same_root=Counter();distance_counts=Counter()
    usable=0;multi_blank=0;deps_missing=0
    for row,doc in zip(rows,nlp.pipe([r.get("sentence","") for r in rows],batch_size=128)):
        roots=[t for t in doc if t.head.i==t.i];sentences=list(doc.sents)
        root_counts[str(len(roots))]+=1;sent_counts[str(len(sentences))]+=1
        slots=[t for t in doc if t.text=="_"]
        counts["one_blank"]+=len(slots)==1;counts["not_one_blank"]+=len(slots)!=1
        if len(slots)!=1:continue
        slot=slots[0];blank_dep[slot.dep_ or "<EMPTY>"]+=1;blank_pos[slot.pos_ or "<EMPTY>"]+=1
        if not doc.has_annotation("DEP"):deps_missing+=1;counts["doc_without_DEP"]+=1
        if slot.sent is not None and slot.sent.root is not None and tree_distance(doc,slot.i,slot.sent.root.i) is not None:
            usable+=1;counts["blank_connected_to_own_sentence_root"]+=1
        else:counts["blank_not_connected_to_own_sentence_root"]+=1
        per_option=[]
        for opt in (row.get("option1",""),row.get("option2","")):
            r_spans=exact_raw_spans(row.get("sentence",""),opt)
            s_spans=spacy_spans(doc,opt)
            raw_presence["option_present"]+=bool(r_spans)
            spacy_presence["option_present"]+=bool(s_spans)
            if r_spans and not s_spans:counts["raw_present_spacy_tokenization_miss"]+=1
            mapped=[]
            for start,end in r_spans:
                indices=overlap_tokens(doc,start,end)
                if indices:mapped.append(indices)
            char_mapped["option_span_mapped"]+=bool(mapped)
            heads=[span_head(doc,indices) for indices in mapped]
            ds=[tree_distance(doc,slot.i,h) for h in heads];ds=[d for d in ds if d is not None]
            if ds:
                best=min(ds);distance_counts[str(best)]+=1
                head=next(h for h in heads if tree_distance(doc,slot.i,h)==best)
                same_sentence["option_path_same_sentence"]+=doc[head].sent.start==slot.sent.start
                same_root["option_path_same_root"]+=doc[head].sent.root.i==slot.sent.root.i
                per_option.append(best)
            else:per_option.append(None)
        found=sum(d is not None for d in per_option)
        counts["both_option_paths"]+=found==2;counts["one_option_path"]+=found==1;counts["no_option_paths"]+=found==0
    n=len(rows)
    report={
        "status":"DESCRIPTIVE_BREAKDOWN_ONLY","rows":n,
        "global_dependency_root_count_distribution":dict(sorted(root_counts.items(),key=lambda kv:int(kv[0]))),
        "sentence_count_distribution":dict(sorted(sent_counts.items(),key=lambda kv:int(kv[0]))),
        "blank_token_counts":{"one":counts["one_blank"],"not_one":counts["not_one_blank"]},
        "blank_dependency_labels":dict(sorted(blank_dep.items())),"blank_pos_labels":dict(sorted(blank_pos.items())),
        "docs_without_dependency_annotation":deps_missing,
        "blank_connected_to_own_sentence_root":counts["blank_connected_to_own_sentence_root"],
        "blank_connected_fraction":usable/n if n else None,
        "candidate_option_occurrences":{"raw_R43_tokenizer":raw_presence["option_present"],"spacy_token_sequence":spacy_presence["option_present"],"char_span_mapped_to_spacy":char_mapped["option_span_mapped"]},
        "raw_present_but_spacy_token_sequence_missed":counts["raw_present_spacy_tokenization_miss"],
        "option_to_blank_dependency_paths":{"both":counts["both_option_paths"],"one":counts["one_option_path"],"neither":counts["no_option_paths"]},
        "option_paths_within_same_sentence":same_sentence["option_path_same_sentence"],
        "option_paths_within_same_root_component":same_root["option_path_same_root"],
        "shortest_dependency_path_length_counts":dict(sorted(distance_counts.items(),key=lambda kv:int(kv[0]))),
        "train_member":TRAIN,"train_member_sha256":hashlib.sha256(raw).hexdigest(),"requested_ranges":ranges,
        "label_field_used":False,"separate_label_file_requested":False,"dev_or_test_payload_requested":False,"text_or_ids_saved":False,
        "spacy_version":metadata.version("spacy"),"model_version":metadata.version("en-core-web-sm"),"model_tree_sha256":tree_hash,
        "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))


if __name__=="__main__":main()
