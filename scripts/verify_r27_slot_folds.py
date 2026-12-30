#!/usr/bin/env python3
"""Independent verifier for frozen R27 slot-annotated train folds."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,importlib.util,sys
from collections import defaultdict
SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d';BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--audit',required=True,type=pathlib.Path);a=ap.parse_args()
 raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h(raw)==SHA and blob==BLOB
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')));assert len(rows)==2905
 root=pathlib.Path(__file__).resolve().parents[1]
 spec=importlib.util.spec_from_file_location('independent_cypher_parser',root/'scripts/verify_r27_zograscope_mechanics.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 sk=[]
 for r in rows:
  ast=mod.parse(r['mr'])
  for m in ast['matches']:
   for n in m['nodes']:
    for c in n['where']:c[1]='<R27_VALUE_SLOT>'
  sk.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
 byq=defaultdict(set)
 for i,r in enumerate(rows):byq[sk[i]].add(r['mr'])
 data=json.loads(a.folds.read_text());assert data['status']=='FROZEN_TRAIN_ONLY_SLOT_FOLDS' and data['input_column']=='nl_bracketed'
 ids={r['id']:i for i,r in enumerate(rows)}; reports=[];ok=True
 for f in data['seeds']:
  tr=[ids[x] for x in f['train_row_ids']];va=[ids[x] for x in f['validation_row_ids']];ts=set(tr);vs=set(va)
  no_dup=len(ts)==len(tr) and len(vs)==len(va);cover=ts.isdisjoint(vs) and ts|vs==set(range(len(rows)))
  train_q={rows[i]['mr'] for i in ts};valid_q={rows[i]['mr'] for i in vs};train_in={rows[i]['nl_bracketed'] for i in ts};valid_in={rows[i]['nl_bracketed'] for i in vs}
  supported={sk[i] for i in ts};vlabels={sk[i] for i in vs};eligible={lab for lab,q in byq.items() if len(q)>=2}
  unsup=sum(l not in supported for l in vlabels);inel=sum(l not in eligible for l in vlabels)
  trhash=h('\n'.join(rows[i]['id'] for i in sorted(ts)).encode());vahash=h('\n'.join(rows[i]['id'] for i in sorted(vs)).encode())
  good=(no_dup and cover and not(train_q&valid_q) and not(train_in&valid_in) and unsup==0 and inel==0 and trhash==f['train_ids_sha256'] and vahash==f['validation_ids_sha256'])
  ok &= good;reports.append({'seed':f['seed'],'train_rows':len(ts),'validation_rows':len(vs),'train_classes':len(supported),'validation_classes':len(vlabels),'eligible_classes':len(eligible),'query_group_overlap':len(train_q&valid_q),'bracketed_input_overlap':len(train_in&valid_in),'validation_labels_without_train_support':unsup,'ineligible_validation_labels':inel,'row_partition_valid':cover and no_dup,'membership_hashes_match':trhash==f['train_ids_sha256'] and vahash==f['validation_ids_sha256'],'status':'PASS' if good else 'FAIL'})
 out={'status':'PASS_INDEPENDENT_SLOT_FOLD_AUDIT' if ok else 'FAIL_INDEPENDENT_SLOT_FOLD_AUDIT','source_sha256':h(raw),'fold_sha256':h(a.folds.read_bytes()),'reports':reports};a.audit.parent.mkdir(parents=True,exist_ok=True);a.audit.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2));return 0 if ok else 1
if __name__=='__main__':raise SystemExit(main())
