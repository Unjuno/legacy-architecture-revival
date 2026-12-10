"""Aggregate-only parser-assisted target occurrence diagnostic on train/dev."""
from __future__ import annotations
import hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
import en_core_web_sm
import spacy

BASE=Path('/tmp/legacy-whic-train-dev')
BOUND={"train":(1_521_231,"a504076cb1a35cebac32ea11bf6bd2984c58bb91",11_475),
       "dev":(162_799,"218291676128b058fb5553a89cb4e78d9274d597",1_217)}
STATUSES=('SURFACE_UNIQUE','SURFACE_REPEATED','LEMMA_UNIQUE','LEMMA_REPEATED','NONE')


def load_split(split):
    raw=(BASE/f'{split}.tsv').read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if (len(raw),blob)!=(BOUND[split][0],BOUND[split][1]):raise RuntimeError('source binding mismatch')
    rows=[]
    for n,line in enumerate(raw.decode('utf-8').splitlines(),1):
        f=line.rstrip('\r\n').split('\t')
        if len(f)!=5:raise ValueError(f'{split} invalid field count at row {n}')
        rows.append((f[0],f[1],f[2],f[3]))
    return rows,hashlib.sha256(raw).hexdigest()


def key(row):return tuple(sorted((row[1].casefold(),row[3].casefold())))


def locate(doc,target):
    surface=[t for t in doc if t.text==target]
    if len(surface)==1:return 'SURFACE_UNIQUE'
    if len(surface)>1:return 'SURFACE_REPEATED'
    lemma=[t for t in doc if t.lemma_.casefold()==target.casefold()]
    if len(lemma)==1:return 'LEMMA_UNIQUE'
    if len(lemma)>1:return 'LEMMA_REPEATED'
    return 'NONE'


def main():
    src={s:load_split(s) for s in ('train','dev')}
    groups={}
    for s,(rows,_) in src.items():
        g=defaultdict(list)
        for i,r in enumerate(rows):g[key(r)].append(i)
        groups[s]=g
    overlap=set(groups['train'])&set(groups['dev'])
    keep={s:[i for i,r in enumerate(src[s][0]) if key(r) not in overlap] for s in src}
    target_records=[]
    for s in ('train','dev'):
        rows=src[s][0]
        for i in keep[s]:
            lc,lw,rc,rw=rows[i]
            target_records.extend(((lc,(s,i,'left',lw)),(rc,(s,i,'right',rw))))
    nlp=spacy.load('en_core_web_sm')
    counts={s:{side:Counter() for side in ('left','right')} for s in ('train','dev')}
    statuses={s:{} for s in ('train','dev')}
    for doc,meta in nlp.pipe(target_records,as_tuples=True,batch_size=256):
        s,i,side,target=meta
        status=locate(doc,target)
        counts[s][side][status]+=1
        statuses.setdefault(s,{}).setdefault(i,{})[side]=status
    out_splits={}
    for s in ('train','dev'):
        rows=src[s][0]; by=statuses[s]
        joint=Counter()
        for i in keep[s]:joint[(by[i]['left'],by[i]['right'])]+=1
        exact=sum(n for (l,r),n in joint.items() if l=='SURFACE_UNIQUE' and r=='SURFACE_UNIQUE')
        locatable=sum(n for (l,r),n in joint.items() if l in {'SURFACE_UNIQUE','LEMMA_UNIQUE'}
                      and r in {'SURFACE_UNIQUE','LEMMA_UNIQUE'})
        body={'rows_after_pair_exclusion':len(keep[s]),
              'left_status_counts':{k:counts[s]['left'].get(k,0) for k in STATUSES},
              'right_status_counts':{k:counts[s]['right'].get(k,0) for k in STATUSES},
              'joint_surface_and_lemma_status_counts':{l:{r:joint.get((l,r),0) for r in STATUSES} for l in STATUSES},
              'exact_unique_on_both_sides':exact,'exact_or_unique_lemma_on_both_sides':locatable,
              'additional_rows_recovered_by_unique_lemma':locatable-exact,
              'source_sha256':src[s][1],
              'counts_reconcile':sum(counts[s]['left'].values())==len(keep[s])==sum(counts[s]['right'].values()),
              'exact_count_matches_attempt001':exact==BOUND[s][2]}
        out_splits[s]=body
    ok=all(x['counts_reconcile'] and x['exact_count_matches_attempt001'] for x in out_splits.values())
    out={'status':'PASS_PARSER_TARGET_DIAGNOSTIC_ONLY' if ok else 'FAIL_PARSER_TARGET_DIAGNOSTIC',
         'registered_plan':'research/NATLOG_WHIC_TRAIN_DEV_INTEGRITY_AMENDMENT_003_20261210.md',
         'parser_version':spacy.__version__,'model_version':en_core_web_sm.__version__,
         'splits':out_splits,'cross_split_pair_groups_removed':len(overlap),
         'test_accessed':False,'labels_used':False,'model_fit':False,
         'row_content_or_target_strings_emitted':False,'eligibility_policy_changed':False}
    print(json.dumps(out,indent=2,sort_keys=True))
    if not ok:raise SystemExit(1)


if __name__=='__main__':main()
