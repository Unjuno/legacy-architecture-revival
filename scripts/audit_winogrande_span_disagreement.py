#!/usr/bin/env python3
"""Aggregate-only diagnosis of WinoGrande R44/R45 mention span differences."""
from __future__ import annotations
import argparse,hashlib,json,re,sys
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from audit_winogrande_train_source import EOCD_RANGE,CENTRAL_RANGE,central_directory,extract_target,fetch
from audit_winogrande_dependency_coverage import words,span_token_indices,EXPECTED_MODEL_TREE
from experiments.runtime_provenance import distribution_tree_hash
TRAIN='winogrande_1.1/train_debiased.jsonl'; TOKEN=re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*",re.I)
def lex(s): return [(m.group(0).casefold().replace('’',"'"),m.start(),m.end()) for m in TOKEN.finditer(s)]
def raw_spans(sentence,option):
    sent=lex(sentence.replace('_',' ')); needle=[x[0] for x in lex(option)]
    if not needle:return []
    return [(sent[i][1],sent[i+len(needle)-1][2]) for i in range(len(sent)-len(needle)+1) if [x[0] for x in sent[i:i+len(needle)]]==needle]
def bucket(n): return str(n) if n<4 else '4+'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path('results/winogrande_span_disagreement_20261205_r1/profile.json'));a=ap.parse_args()
    tree=distribution_tree_hash('en-core-web-sm','en_core_web_sm')
    if tree!=EXPECTED_MODEL_TREE:raise RuntimeError('model digest mismatch')
    import spacy
    from importlib import metadata
    if metadata.version('spacy')!='3.8.0' or metadata.version('en-core-web-sm')!='3.8.0':raise RuntimeError('parser pin mismatch')
    nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
    ranges=[];fetch(*EOCD_RANGE,ranges);cd=fetch(*CENTRAL_RANGE,ranges);payload=extract_target(TRAIN,central_directory(cd)[TRAIN],ranges)
    rows=[json.loads(x) for x in payload.decode().splitlines() if x.strip()]
    total=Counter();by_length=defaultdict(Counter);boundary=Counter();owner=Counter();matches=Counter()
    for row,doc in zip(rows,nlp.pipe([r.get('sentence','') for r in rows],batch_size=128)):
        for key in ('option1','option2'):
            option=row.get(key,''); w=words(option); b=bucket(len(w)); r44=span_token_indices(doc,w)
            rc=raw_spans(row.get('sentence',''),option); rchar=[]
            for start,end in rc:
                ids=[t.i for t in doc if not t.is_space and t.idx<end and t.idx+len(t.text)>start]
                if ids:rchar.append((start,end,tuple(ids)))
            seq_intervals=[]
            for ids in r44:
                toks=[doc[i] for i in ids]
                seq_intervals.append((min(t.idx for t in toks),max(t.idx+len(t.text) for t in toks),tuple(ids)))
            seq_set={(x,y) for x,y,_ in seq_intervals};raw_set={(x,y) for x,y,_ in rchar}
            total['option_slots']+=1; total['sequence_occurrences']+=len(seq_intervals);total['raw_char_occurrences']+=len(rc);total['raw_mapped_occurrences']+=len(rchar)
            total['exact_interval_matches']+=len(seq_set & raw_set);total['sequence_only_intervals']+=len(seq_set-raw_set);total['raw_only_intervals']+=len(raw_set-seq_set)
            by_length[b]['option_slots']+=1;by_length[b]['sequence_occurrences']+=len(seq_intervals);by_length[b]['raw_char_occurrences']+=len(rc)
            by_length[b]['exact_interval_matches']+=len(seq_set & raw_set);by_length[b]['sequence_only_intervals']+=len(seq_set-raw_set);by_length[b]['raw_only_intervals']+=len(raw_set-seq_set)
            by_length[b]['both_methods_present']+=bool(seq_intervals) and bool(rchar)
            by_length[b]['sequence_only_slot']+=bool(seq_intervals) and not bool(rchar)
            by_length[b]['raw_only_slot']+=bool(rchar) and not bool(seq_intervals)
            # R44 span owners may map several regex words to one parser token.
            owner['one_owner_token']+=sum(len(set(ids))==1 for ids in r44)
            owner['multiple_owner_tokens']+=sum(len(set(ids))>1 for ids in r44)
            owner['raw_span_multiple_tokens']+=sum(len(ids)>1 for _,_,ids in rchar)
            owner['raw_span_unmapped']+=len(rc)-len(rchar)
            # Boundary category for raw spans against parser-token boundaries.
            for start,end,ids in rchar:
                start_ok=any(doc[i].idx==start for i in ids);end_ok=any(doc[i].idx+len(doc[i].text)==end for i in ids)
                boundary['both_token_boundaries' if start_ok and end_ok else 'start_only' if start_ok else 'end_only' if end_ok else 'neither_boundary']+=1
            matches['same_occurrence_count']+=len(seq_intervals)==len(rchar)
            matches['same_presence']+=bool(seq_intervals)==bool(rchar)
            matches['sequence_only_path_slot']+=bool(seq_intervals) and not bool(rchar)
            matches['raw_only_path_slot']+=bool(rchar) and not bool(seq_intervals)
    report={'status':'AGGREGATE_SPAN_DIAGNOSTIC','rows':len(rows),'option_span_totals':dict(total),
      'by_option_lexical_token_count':{k:dict(v) for k,v in sorted(by_length.items(),key=lambda x:(x[0]=='4+',int(x[0]) if x[0]!='4+' else 0))},
      'parser_owner_and_mapping_counts':dict(owner),'raw_span_token_boundary_counts':dict(boundary),'slot_parity_counts':dict(matches),
      'train_member':TRAIN,'train_member_sha256':hashlib.sha256(payload).hexdigest(),'requested_ranges':ranges,
      'answer_field_used':False,'separate_label_file_requested':False,'dev_or_test_payload_requested':False,'text_or_ids_saved':False,
      'spacy_version':metadata.version('spacy'),'model_version':metadata.version('en-core-web-sm'),'model_tree_sha256':tree,
      'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
