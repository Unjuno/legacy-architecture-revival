#!/usr/bin/env python3
"""Aggregate-only whole-sentence token boundary analysis for WinoGrande spans."""
from __future__ import annotations
import argparse,hashlib,json,re,sys
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from audit_winogrande_train_source import EOCD_RANGE,CENTRAL_RANGE,central_directory,extract_target,fetch
from audit_winogrande_dependency_coverage import words,span_token_indices,EXPECTED_MODEL_TREE
from experiments.runtime_provenance import distribution_tree_hash
TRAIN='winogrande_1.1/train_debiased.jsonl';TOKEN=re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*",re.I)
def lex_spans(s):return [(m.group(0).casefold().replace('’',"'"),m.start(),m.end()) for m in TOKEN.finditer(s)]
def raw_spans(sentence,option):
    sent=lex_spans(sentence.replace('_',' '));needle=words(option)
    return [(sent[i][1],sent[i+len(needle)-1][2]) for i in range(len(sent)-len(needle)+1) if [x[0] for x in sent[i:i+len(needle)]]==needle] if needle else []
def bucket(n):return str(n) if n<4 else '4+'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path('results/winogrande_raw_token_boundary_20261205_r1/profile.json'));a=ap.parse_args()
    tree=distribution_tree_hash('en-core-web-sm','en_core_web_sm')
    if tree!=EXPECTED_MODEL_TREE:raise RuntimeError('model digest mismatch')
    import spacy
    from importlib import metadata
    if metadata.version('spacy')!='3.8.0' or metadata.version('en-core-web-sm')!='3.8.0':raise RuntimeError('parser pin mismatch')
    nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
    ranges=[];fetch(*EOCD_RANGE,ranges);cd=fetch(*CENTRAL_RANGE,ranges);payload=extract_target(TRAIN,central_directory(cd)[TRAIN],ranges)
    rows=[json.loads(x) for x in payload.decode().splitlines() if x.strip()]
    seqcat=Counter();rawcat=Counter();bylen=defaultdict(Counter)
    for row,doc in zip(rows,nlp.pipe([r.get('sentence','') for r in rows],batch_size=128)):
        sentence=row.get('sentence',''); whole=lex_spans(sentence.replace('_',' '))
        for key in ('option1','option2'):
            option=row.get(key,'');expected=words(option);b=bucket(len(expected))
            seq=span_token_indices(doc,expected);raw=raw_spans(sentence,option);rawset=set(raw);seqset=set()
            seqints=[]
            for inds in seq:
                if not inds:continue
                toks=[doc[i] for i in inds];start=min(t.idx for t in toks);end=max(t.idx+len(t.text) for t in toks);seqints.append((start,end));seqset.add((start,end))
            for start,end in seqset-rawset:
                overlap=[(w,s,e) for w,s,e in whole if s<end and e>start]
                if len(overlap)==0:label='no_raw_token_overlap'
                elif len(overlap)>1:label='overlaps_multiple_raw_tokens'
                elif overlap[0][1]<=start and overlap[0][2]>=end:label='inside_one_raw_token'
                else:label='partial_overlap_one_raw_token'
                if len(overlap)==1 and overlap[0][1]==start and overlap[0][2]==end:label='exact_raw_token_boundary'
                seqcat[label]+=1;bylen[b]['seq_'+label]+=1
            for start,end in rawset-seqset:
                ids=[t.i for t in doc if not t.is_space and t.idx<end and t.idx+len(t.text)>start]
                pieces=[]
                for i in ids:pieces.extend((m.group(0).casefold().replace('’',"'")) for m in TOKEN.finditer(doc[i].text))
                label='no_spacy_token_overlap' if not ids else 'same_lexical_piece_count' if len(pieces)==len(expected) else 'spacy_piece_count_differs'
                rawcat[label]+=1;bylen[b]['raw_'+label]+=1
    report={'status':'AGGREGATE_RAW_TOKEN_BOUNDARY_AUDIT','rows':len(rows),'sequence_only_interval_boundary_classes':dict(seqcat),
      'raw_only_interval_parser_classes':dict(rawcat),'by_option_lexical_token_count':{k:dict(v) for k,v in sorted(bylen.items(),key=lambda x:(x[0]=='4+',int(x[0]) if x[0]!='4+' else 0))},
      'train_member':TRAIN,'train_member_sha256':hashlib.sha256(payload).hexdigest(),'requested_ranges':ranges,
      'answer_field_used':False,'separate_label_file_requested':False,'dev_or_test_payload_requested':False,'text_or_ids_saved':False,
      'spacy_version':metadata.version('spacy'),'model_version':metadata.version('en-core-web-sm'),'model_tree_sha256':tree,
      'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
