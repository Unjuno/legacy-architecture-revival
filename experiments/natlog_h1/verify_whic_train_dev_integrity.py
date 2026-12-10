"""Independent replay of the train/dev-only WHiC integrity aggregates."""
from __future__ import annotations
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

BASE=Path('/tmp/legacy-whic-train-dev')
RESULT=Path('results/natlog_whic_train_dev_integrity_20261210_attempt001/raw_output.json')
EXPECTED={
 'train':(1_521_231,'a504076cb1a35cebac32ea11bf6bd2984c58bb91'),
 'dev':(162_799,'218291676128b058fb5553a89cb4e78d9274d597')}


def sha_git_blob(payload):
 return hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\0'+payload).hexdigest()


def scan(split):
 payload=(BASE/f'{split}.tsv').read_bytes()
 fields=[]
 for n,line in enumerate(payload.decode('utf-8').splitlines(),1):
  parts=line.rstrip('\r\n').split('\t')
  if len(parts)!=5 or parts[-1] not in {'0','1'} or not all(parts[:4]):
   raise ValueError(f'{split} invalid row {n}')
  fields.append(parts)
 labels=Counter(r[4] for r in fields)
 def key(r): return tuple(sorted((r[1].casefold(),r[3].casefold())))
 memberships=defaultdict(list)
 for i,r in enumerate(fields): memberships[key(r)].append(i)
 def unique_token(context,target):
  return sum(1 for t in context.split() if t==target)==1
 eligible={}
 for i,r in enumerate(fields):
  eligible[i]=unique_token(r[0],r[1]) and unique_token(r[2],r[3])
 return {'payload':payload,'fields':fields,'labels':labels,'groups':memberships,'eligible':eligible,
         'metadata':{'bytes':len(payload),'git_blob':sha_git_blob(payload),
                     'sha256':hashlib.sha256(payload).hexdigest()}}


def main():
 source={s:scan(s) for s in ('train','dev')}
 overlap=set(source['train']['groups']) & set(source['dev']['groups'])
 expected=json.loads(RESULT.read_text())
 checks=[]
 for split in ('train','dev'):
  s=source[split]; size,blob=EXPECTED[split]; report=expected['splits'][split]
  excluded={i for k in overlap for i in s['groups'].get(k,())}
  common=[i for i,ok in s['eligible'].items() if ok and i not in excluded]
  observed={'bytes':s['metadata']['bytes'],'git_blob':s['metadata']['git_blob'],
            'sha256':s['metadata']['sha256'],'rows':len(s['fields']),
            'label_counts':{str(k):s['labels'].get(k,0) for k in ('0','1')},
            'cross_split_overlap_groups_excluded':len(overlap),
            'cross_split_overlap_rows_excluded':len(excluded),
            'rows_excluded_for_missing_or_repeated_exact_target':sum(not ok for i,ok in s['eligible'].items() if i not in excluded),
            'common_A_B_C_eligible_rows':len(common)}
  matched=all(report[k]==v for k,v in observed.items()) and size==observed['bytes'] and blob==observed['git_blob']
  checks.append({'split':split,'all_independent_aggregates_match':matched,'aggregate_keys_checked':len(observed)})
 remaining={split:set(s['groups'])-overlap for split,s in source.items()}
 checks.append({'split':'cross_partition','all_overlapping_keys_removed':not (remaining['train']&remaining['dev']),
                'overlap_group_count_matches':len(overlap)==expected['unique_unordered_pair_keys_overlapping']})
 ok=all(x.get('all_independent_aggregates_match',x.get('all_overlapping_keys_removed',False)) for x in checks)
 out={'status':'PASS_INDEPENDENT_TRAIN_DEV_REPLAY' if ok else 'FAIL_INDEPENDENT_TRAIN_DEV_REPLAY',
      'checks':checks,'test_accessed':False,'model_fit':False,'row_content_emitted':False}
 print(json.dumps(out,indent=2,sort_keys=True))
 if not ok: raise SystemExit(1)


if __name__=='__main__':main()
