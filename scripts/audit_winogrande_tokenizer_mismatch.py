#!/usr/bin/env python3
"""Aggregate-only characterization of WinoGrande raw/spaCy lexical span mismatches."""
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
def lex(s): return [m.group(0).casefold().replace('’',"'") for m in TOKEN.finditer(s)]
def raw_spans(sentence,option):
    sent=[(m.group(0).casefold().replace('’',"'"),m.start(),m.end()) for m in TOKEN.finditer(sentence.replace('_',' '))]
    needle=lex(option)
    return [(sent[i][1],sent[i+len(needle)-1][2]) for i in range(len(sent)-len(needle)+1) if [x[0] for x in sent[i:i+len(needle)]]==needle] if needle else []
def bucket(n):return str(n) if n<4 else '4+'
def classify(actual,expected):
    if actual==expected:return 'source_slice_lexically_exact'
    if not actual:return 'source_slice_no_lexical_token'
    if len(actual)!=len(expected):return 'source_slice_token_count_mismatch'
    return 'source_slice_same_count_different_tokens'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path('results/winogrande_tokenizer_mismatch_20261205_r1/profile.json'));a=ap.parse_args()
    tree=distribution_tree_hash('en-core-web-sm','en_core_web_sm')
    if tree!=EXPECTED_MODEL_TREE:raise RuntimeError('model digest mismatch')
    import spacy
    from importlib import metadata
    if metadata.version('spacy')!='3.8.0' or metadata.version('en-core-web-sm')!='3.8.0':raise RuntimeError('parser pin mismatch')
    nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
    ranges=[];fetch(*EOCD_RANGE,ranges);cd=fetch(*CENTRAL_RANGE,ranges);payload=extract_target(TRAIN,central_directory(cd)[TRAIN],ranges)
    rows=[json.loads(x) for x in payload.decode().splitlines() if x.strip()]
    kinds=Counter();by_length=defaultdict(Counter);raw_only=Counter();totals=Counter()
    for row,doc in zip(rows,nlp.pipe([r.get('sentence','') for r in rows],batch_size=128)):
        sentence=row.get('sentence','')
        for key in ('option1','option2'):
            option=row.get(key,'');expected=words(option);b=bucket(len(expected))
            seq=span_token_indices(doc,expected); rchars=raw_spans(sentence,option)
            seq_intervals=[]
            for inds in seq:
                toks=[doc[i] for i in inds];start=min(t.idx for t in toks);end=max(t.idx+len(t.text) for t in toks)
                seq_intervals.append((start,end,tuple(inds)))
            seqset={(s,e) for s,e,_ in seq_intervals};rawset=set(rchars)
            for start,end,inds in seq_intervals:
                if (start,end) in rawset:continue
                actual=lex(sentence[start:end]);kind=classify(actual,expected)
                same_elsewhere=any(x!= (start,end) for x in rchars)
                owner_words=[]
                for i in inds:owner_words.extend(lex(doc[i].text))
                token_surface_exact=owner_words==expected
                label=kind+('_raw_occurrence_elsewhere' if same_elsewhere else '_no_raw_occurrence')
                kinds[label]+=1;by_length[b][label]+=1
                totals['sequence_only_intervals']+=1;totals['sequence_only_owner_surface_exact']+=token_surface_exact
                totals['sequence_only_owner_tokens_single']+=len(set(inds))==1
            for start,end in rchars:
                if (start,end) in seqset:continue
                ids=[t.i for t in doc if not t.is_space and t.idx<end and t.idx+len(t.text)>start]
                expanded=[]
                for i in ids:expanded.extend(lex(doc[i].text))
                label=classify(expanded,expected)
                raw_only[label]+=1;by_length[b]['raw_only_'+label]+=1;totals['raw_only_intervals']+=1
    report={'status':'AGGREGATE_TOKENIZER_MISMATCH_AUDIT','rows':len(rows),'sequence_only_interval_classes':dict(kinds),
      'raw_only_interval_classes':dict(raw_only),'by_option_lexical_token_count':{k:dict(v) for k,v in sorted(by_length.items(),key=lambda x:(x[0]=='4+',int(x[0]) if x[0]!='4+' else 0))},
      'summary':dict(totals),'train_member':TRAIN,'train_member_sha256':hashlib.sha256(payload).hexdigest(),'requested_ranges':ranges,
      'answer_field_used':False,'separate_label_file_requested':False,'dev_or_test_payload_requested':False,'text_or_ids_saved':False,
      'spacy_version':metadata.version('spacy'),'model_version':metadata.version('en-core-web-sm'),'model_tree_sha256':tree,
      'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
