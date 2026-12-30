"""Aggregate-only 3x3 exact target-token occurrence diagnostic; no test access."""
from __future__ import annotations
import hashlib,json
from collections import Counter,defaultdict
from pathlib import Path

BASE=Path('/tmp/legacy-whic-train-dev')
BOUND={"train":(1_521_231,"a504076cb1a35cebac32ea11bf6bd2984c58bb91",11_475),
       "dev":(162_799,"218291676128b058fb5553a89cb4e78d9274d597",1_217)}


def scan(split):
    data=(BASE/f'{split}.tsv').read_bytes()
    sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if (len(data),sha1)!=(BOUND[split][0],BOUND[split][1]):raise RuntimeError('source binding mismatch')
    rows=[]
    for line in data.decode('utf-8').splitlines():
        f=line.rstrip('\r\n').split('\t')
        if len(f)!=5 or f[4] not in {'0','1'}:raise ValueError('strict schema mismatch')
        rows.append(f)
    groups=defaultdict(list)
    for i,r in enumerate(rows):groups[tuple(sorted((r[1].casefold(),r[3].casefold())))].append(i)
    return rows,groups,{"bytes":len(data),"git_blob":sha1,"sha256":hashlib.sha256(data).hexdigest()}


def bucket(text,target):
    count=sum(token==target for token in text.split())
    return '0' if count==0 else '1' if count==1 else '2+'


def main():
    data={s:scan(s) for s in ('train','dev')}
    overlap=set(data['train'][1])&set(data['dev'][1])
    out_splits={}
    for split,(rows,groups,source) in data.items():
        removed={i for key in overlap for i in groups.get(key,())}
        matrix=Counter()
        for i,r in enumerate(rows):
            if i in removed:continue
            matrix[(bucket(r[0],r[1]),bucket(r[2],r[3]))]+=1
        table={left:{right:matrix[(left,right)] for right in ('0','1','2+')} for left in ('0','1','2+')}
        one_one=table['1']['1']; rows_remaining=len(rows)-len(removed)
        out_splits[split]={**source,'rows_after_pair_exclusion':rows_remaining,
          'left_target_occurrence_buckets_by_right_bucket':table,
          'rows_with_left_target_not_unique':sum(table[x][y] for x in ('0','2+') for y in ('0','1','2+')),
          'rows_with_right_target_not_unique':sum(table[x][y] for x in ('0','1','2+') for y in ('0','2+')),
          'rows_with_both_targets_unique':one_one,
          'matrix_total_matches_remaining_rows':sum(matrix.values())==rows_remaining,
          'eligible_count_matches_attempt001':one_one==BOUND[split][2]}
    checks=all(v['matrix_total_matches_remaining_rows'] and v['eligible_count_matches_attempt001'] for v in out_splits.values())
    out={'status':'PASS_TARGET_OCCURRENCE_AGGREGATE_ONLY' if checks else 'FAIL_TARGET_OCCURRENCE_AGGREGATE',
         'registered_plan':'research/NATLOG_WHIC_TRAIN_DEV_INTEGRITY_AMENDMENT_002_20261210.md',
         'splits':out_splits,'cross_split_overlap_groups_excluded':len(overlap),
         'test_accessed':False,'labels_used_for_diagnostic':False,'model_fit':False,
         'row_text_or_target_strings_emitted':False,'eligibility_policy_changed':False}
    print(json.dumps(out,indent=2,sort_keys=True))
    if not checks:raise SystemExit(1)


if __name__=='__main__':main()
