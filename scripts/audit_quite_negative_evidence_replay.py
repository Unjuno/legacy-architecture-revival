#!/usr/bin/env python3
"""R54: replay only negative-answer QUITE queries with pinned train ProbLog."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.metadata,io,json,math,platform,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

from problog import get_evaluatable
from problog.program import PrologString

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4"; ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d"; FIT={"ALARM","ASIA","CHILD","HAILFINDER","INSURANCE","MUNIN"}; VAL={"SACHS","WATER"}; ALLOWED=FIT|VAL
CATS=("valid_probability","inconsistent_evidence","other_solver_error","no_query_result","invalid_probability")
def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"legacy-architecture-revival-r54-audit"})
 with urllib.request.urlopen(req,timeout=60) as r:
  if r.status!=200:raise RuntimeError(f"HTTP {r.status}")
  return r.read()
def blocks(raw): return raw.decode('utf-8').split('\n\n')
def classify(program):
 try:
  result=get_evaluatable().create_from(PrologString(program)).evaluate()
 except Exception as e:
  name=type(e).__name__.lower(); msg=str(e).lower()
  if 'inconsistent' in name or 'inconsistent evidence' in msg or 'evidence has zero' in msg:
   return 'inconsistent_evidence'
  return 'other_solver_error'
 if len(result)!=1:return 'no_query_result'
 try: value=float(next(iter(result.values())))
 except Exception:return 'invalid_probability'
 return 'valid_probability' if math.isfinite(value) and 0<=value<=1 else 'invalid_probability'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 version=importlib.metadata.version('problog')
 if version!='2.3.0':raise RuntimeError(f"expected ProbLog 2.3.0, found {version}")
 meta=get(f"{ROOT}/Metadata.csv");blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
 if blob!=META_BLOB:raise RuntimeError(f"metadata blob mismatch: {blob}")
 rows=list(csv.DictReader(io.StringIO(meta.decode())))
 selected=[(r['network_name'].strip(),r['filename'].strip()) for r in rows if r['split'].strip().casefold()=='train' and r['network_name'].strip() in ALLOWED]
 if {g for g,_ in selected}!=ALLOWED:raise RuntimeError('frozen group allowlist mismatch')
 profiles=defaultdict(Counter);dig={f'{p}_{k}':hashlib.sha256() for p in ('fit','validation') for k in ('json','premises','qe')};fetched=Counter();negative_count=Counter();alignment=Counter()
 for group,fn in selected:
  part='fit' if group in FIT else 'validation'; jb=get(f"{ROOT}/data/{fn}.json");fetched['json']+=1;dig[f'{part}_json'].update(len(jb).to_bytes(8,'big'));dig[f'{part}_json'].update(jb)
  data=json.loads(jb.decode()); answers=data.get('evidence_query_pairs',[]); negidx=[i for i,q in enumerate(answers) if isinstance(q.get('answer'),(int,float)) and not isinstance(q.get('answer'),bool) and math.isfinite(q['answer']) and q['answer']<0]
  profiles[group]['subnetworks']+=1; profiles[group]['negative_answers']+=len(negidx);negative_count[part]+=len(negidx)
  if not negidx:continue
  pb=get(f"{ROOT}/problog_data/premises/{fn}.pl");qb=get(f"{ROOT}/problog_data/evidence_query_pairs/{fn}.pl");fetched['premises']+=1;fetched['qe']+=1
  dig[f'{part}_premises'].update(len(pb).to_bytes(8,'big'));dig[f'{part}_premises'].update(pb);dig[f'{part}_qe'].update(len(qb).to_bytes(8,'big'));dig[f'{part}_qe'].update(qb)
  pblocks=blocks(pb);qblocks=blocks(qb);alignment[part]+=1
  for i in negidx:
   if i>=len(pblocks) or i>=len(qblocks): profiles[group]['no_query_result']+=1;continue
   category=classify(pblocks[i]+'\n\n'+qblocks[i]);profiles[group][category]+=1
 parts={}
 for part,names in [('fit',FIT),('validation',VAL)]:
  c=Counter()
  for name in names:c.update(profiles[name])
  parts[part]={**{k:c[k] for k in CATS},'negative_answers':negative_count[part],
   'negative_subnetwork_payloads':alignment[part],
   'payload_sha256':{k:dig[f'{part}_{k}'].hexdigest() for k in ('json','premises','qe')}}
 total=Counter()
 for p in parts.values():total.update({k:p[k] for k in CATS})
 report={'run':'R54 QUITE negative-answer evidence replay','status':'SENTINEL_ZERO_EVIDENCE_SUPPORTED' if total['inconsistent_evidence']==10 and not total['valid_probability'] else 'SENTINEL_CLAIM_NOT_CONFIRMED',
  'source_commit':COMMIT,'metadata_git_blob_sha1':blob,'metadata_sha256':hashlib.sha256(meta).hexdigest(),'problog_version':version,'selected_official_train_subnetworks':len(selected),
  'payload_requests':dict(fetched),'official_validation_or_test_payloads_requested':False,'unapproved_groups_requested':False,'models_fit_or_predictions_made':False,
  'negative_answers':sum(negative_count.values()),'partition_results':parts,'group_results':{g:{k:profiles[g][k] for k in ('subnetworks','negative_answers',*CATS,'no_query_result')} for g in sorted(ALLOWED)},
  'outcomes':{k:total[k] for k in CATS},'retained_program_or_answer_text':False,'retained_example_ids_or_filenames':False,
  'runtime':{'python':sys.version.split()[0],'platform':platform.platform()}}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
