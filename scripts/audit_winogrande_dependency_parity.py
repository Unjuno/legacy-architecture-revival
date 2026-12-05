#!/usr/bin/env python3
"""Train-only aggregate parity audit for R44/R45 option dependency paths."""
from __future__ import annotations

import argparse, hashlib, json, re, sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/"scripts"))
from audit_winogrande_train_source import EOCD_RANGE,CENTRAL_RANGE,central_directory,extract_target,fetch
from audit_winogrande_dependency_coverage import words,span_token_indices,span_head,tree_distance,EXPECTED_MODEL_TREE
from experiments.runtime_provenance import distribution_tree_hash

TRAIN="winogrande_1.1/train_debiased.jsonl"
TOKEN=re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*",re.I)

def lex(s): return [(m.group(0).casefold().replace("’","'"),m.start(),m.end()) for m in TOKEN.finditer(s)]
def raw_spans(sentence,option):
    sent=lex(sentence.replace("_"," ")); needle=[x[0] for x in lex(option)]
    return [(sent[i][1],sent[i+len(needle)-1][2]) for i in range(len(sent)-len(needle)+1) if [x[0] for x in sent[i:i+len(needle)]]==needle] if needle else []
def overlap_tokens(doc,start,end): return [t.i for t in doc if not t.is_space and t.idx<end and t.idx+len(t.text)>start]
def r45_spans(doc,option):
    needle=[x[0] for x in lex(option)]; values=[]; owners=[]
    for tok in doc:
        for word,_,_ in lex(tok.text): values.append(word); owners.append(tok.i)
    return [sorted(set(owners[i:i+len(needle)])) for i in range(len(values)-len(needle)+1) if values[i:i+len(needle)]==needle] if needle else []

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,default=Path('results/winogrande_dependency_parity_20261205_r1/profile.json')); a=ap.parse_args()
    tree=distribution_tree_hash('en-core-web-sm','en_core_web_sm')
    if tree!=EXPECTED_MODEL_TREE: raise RuntimeError('model digest mismatch')
    import spacy
    from importlib import metadata
    if metadata.version('spacy')!='3.8.0' or metadata.version('en-core-web-sm')!='3.8.0': raise RuntimeError('parser pin mismatch')
    nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
    ranges=[]; fetch(*EOCD_RANGE,ranges); cd=fetch(*CENTRAL_RANGE,ranges); payload=extract_target(TRAIN,central_directory(cd)[TRAIN],ranges)
    rows=[json.loads(x) for x in payload.decode().splitlines() if x.strip()]
    c=Counter(); categories=Counter(); distance_eq=Counter(); candidate_eq=Counter(); head_eq=Counter()
    for row,doc in zip(rows,nlp.pipe([r.get('sentence','') for r in rows],batch_size=128)):
        blanks=[t for t in doc if t.text=='_']
        if len(blanks)!=1: c['not_one_blank']+=1; continue
        slot=blanks[0]; roots=[t for t in doc if t.head.i==t.i]
        eligible=doc.has_annotation('DEP') and len(roots)==1 and tree_distance(doc,slot.i,roots[0].i) is not None
        c['one_blank']+=1; c['r44_single_root_eligible']+=eligible
        f44=[]; f45=[]
        for key in ('option1','option2'):
            opt=row.get(key,''); r44=span_token_indices(doc,words(opt)); h44=[span_head(doc,x) for x in r44 if x]
            seq_spans=r45_spans(doc,opt)
            raw_char=raw_spans(row.get('sentence',''),opt)
            r45=[]; h45=[]
            for start,end in raw_char:
                inds=overlap_tokens(doc,start,end)
                if inds: r45.append(inds); h45.append(span_head(doc,inds))
            c['r44_span_occurrences']+=len(r44); c['r45_raw_char_occurrences']+=len(raw_char)
            c['r45_spacy_sequence_occurrences']+=len(raw); c['r45_mapped_char_occurrences']+=len(r45)
            candidate_eq['same_spacy_sequence_span_count']+=len(r44)==len(seq_spans)
            candidate_eq['same_presence']+=bool(r44)==bool(r45)
            candidate_eq['r44_present_r45_absent']+=bool(r44) and not bool(r45)
            candidate_eq['r45_present_r44_absent']+=bool(r45) and not bool(r44)
            candidate_eq['eligible_same_presence']+=eligible and bool(r44)==bool(r45)
            ds44=[tree_distance(doc,slot.i,h) for h in h44]; ds44=[d for d in ds44 if d is not None]
            ds45=[tree_distance(doc,slot.i,h) for h in h45]; ds45=[d for d in ds45 if d is not None]
            f44.append(min(ds44) if ds44 else None); f45.append(min(ds45) if ds45 else None)
            candidate_eq['same_token_index_sets']+=sorted(sorted(x) for x in r44)==sorted(sorted(x) for x in r45)
            candidate_eq['eligible_same_span_count']+=eligible and len(r44)==len(r45)
            candidate_eq['eligible_same_token_index_sets']+=eligible and sorted(sorted(x) for x in r44)==sorted(sorted(x) for x in r45)
            head_eq['same_head_multiset']+=sorted(h44)==sorted(h45)
            distance_eq['same_option_distance']+=f44[-1]==f45[-1]
            categories['r44_only_option_path']+=f44[-1] is not None and f45[-1] is None
            categories['r45_only_option_path']+=f44[-1] is None and f45[-1] is not None
            categories['both_path_same_distance']+=f44[-1] is not None and f45[-1] is not None and f44[-1]==f45[-1]
            categories['both_path_different_distance']+=f44[-1] is not None and f45[-1] is not None and f44[-1]!=f45[-1]
            if eligible:
                
                head_eq['eligible_same_head_multiset']+=sorted(h44)==sorted(h45)
        n44=sum(x is not None for x in f44); n45=sum(x is not None for x in f45)
        c[f'r44_paths_{n44}']+=1; c[f'r45_paths_{n45}']+=1
        categories[f'row_path_count_equal_{n44}_{n45}']+=1
        if eligible: c[f'eligible_r44_paths_{n44}']+=1; c[f'eligible_r45_paths_{n45}']+=1
    report={'status':'AGGREGATE_PARITY_AUDIT','rows':len(rows),'counts':dict(sorted(c.items())),
      'candidate_span_parity':dict(candidate_eq),'head_parity':dict(head_eq),'minimum_distance_parity':dict(distance_eq),
            'option_path_disagreement':dict(categories),'train_member':TRAIN,'train_member_sha256':hashlib.sha256(payload).hexdigest(),'requested_ranges':ranges,
      'answer_label_used':False,'separate_label_file_requested':False,'dev_or_test_payload_requested':False,'text_or_ids_saved':False,
      'spacy_version':metadata.version('spacy'),'model_version':metadata.version('en-core-web-sm'),'model_tree_sha256':tree,
      'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
