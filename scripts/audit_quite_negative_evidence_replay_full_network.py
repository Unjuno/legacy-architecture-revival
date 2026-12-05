#!/usr/bin/env python3
"""R55 full-network correction to the invalid R54 negative-answer replay."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.metadata,io,json,math,platform,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4";ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d";FIT={"ALARM","ASIA","CHILD","HAILFINDER","INSURANCE","MUNIN"};VAL={"SACHS","WATER"};ALLOWED=FIT|VAL
CATS=("valid_probability","inconsistent_evidence","other_solver_error","no_query_result","invalid_probability")
def get(u):
 req=urllib.request.Request(u,headers={"User-Agent":"legacy-architecture-revival-r55-audit"})
 with urllib.request.urlopen(req,timeout=60) as r:
  if r.status!=200:raise RuntimeError(f"HTTP {r.status}")
  return r.read()
def blocks(raw):return raw.decode('utf-8').split('\n\n')
def classify(program):
 try: result=get_evaluatable().create_from(PrologString(program)).evaluate()
 except InconsistentEvidenceError:return 'inconsistent_evidence'
 except Exception:return 'other_solver_error'
 if len(result)!=1:return 'no_query_result'
 try:v=float(next(iter(result.values())))
 except Exception:return 'invalid_probability'
 return 'valid_probability' if math.isfinite(v) and 0<=v<=1 else 'invalid_probability'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 version=importlib.metadata.version('problog')
 if version!='2.3.0':raise RuntimeError(f"expected ProbLog 2.3.0, found {version}")
 meta=get(f'{ROOT}/Metadata.csv');blob=hashlib.sha1(b'blob '+str(len(meta)).encode()+b'\0'+meta).hexdigest()
 if blob!=META_BLOB:raise RuntimeError('metadata blob mismatch')
 rows=list(csv.DictReader(io.StringIO(meta.decode())))
 selected=[(r['network_name'].strip(),r['filename'].strip()) for r in rows if r['split'].strip().casefold()=='train' and r['network_name'].strip() in ALLOWED]
 if {g for g,_ in selected}!=ALLOWED:raise RuntimeError('frozen allowlist mismatch')
 gp=defaultdict(Counter); files=Counter(); dig={f'{p}_{k}':hashlib.sha256() for p in ('fit','validation') for k in ('json','premises','qe')};neg_counts=Counter()
 for group,fn in selected:
  part='fit' if group in FIT else 'validation';jb=get(f'{ROOT}/data/{fn}.json');files['json']+=1;dig[f'{part}_json'].update(len(jb).to_bytes(8,'big'));dig[f'{part}_json'].update(jb)
  data=json.loads(jb.decode());qes=data.get('evidence_query_pairs',[])
  indices=[i for i,q in enumerate(qes) if isinstance(q.get('answer'),(int,float)) and not isinstance(q.get('answer'),bool) and math.isfinite(q['answer']) and q['answer']<0]
  gp[group]['subnetworks']+=1;gp[group]['negative_answers']+=len(indices);neg_counts[part]+=len(indices)
  if not indices:continue
  prem=get(f'{ROOT}/problog_data/premises/{fn}.pl');qe=get(f'{ROOT}/problog_data/evidence_query_pairs/{fn}.pl');files['premises']+=1;files['qe']+=1
  dig[f'{part}_premises'].update(len(prem).to_bytes(8,'big'));dig[f'{part}_premises'].update(prem);dig[f'{part}_qe'].update(len(qe).to_bytes(8,'big'));dig[f'{part}_qe'].update(qe)
  pblocks=blocks(prem);qblocks=blocks(qe)
  # The pinned reader concatenates every premise block to form the full BN,
  # then uses the ith QE block for the ith JSON question.
  full_premises=''.join(pblocks[i].replace(f'% Premise {i}\n','')+'\n' for i in range(len(pblocks)))
  for i in indices:
   if i>=len(qblocks):gp[group]['no_query_result']+=1;continue
   outcome=classify(full_premises+'\n'+qblocks[i]);gp[group][outcome]+=1
 parts={}
 for part,names in [('fit',FIT),('validation',VAL)]:
  c=Counter()
  for name in names:c.update(gp[name])
  parts[part]={**{k:c[k] for k in CATS},'negative_answers':neg_counts[part],
   'negative_subnetworks':sum(1 for n in names if gp[n]['negative_answers']),
   'payload_sha256':{k:dig[f'{part}_{k}'].hexdigest() for k in ('json','premises','qe')}}
 total=Counter()
 for p in parts.values():total.update({k:p[k] for k in CATS})
 support=total['inconsistent_evidence']==10 and not any(total[k] for k in CATS if k!='inconsistent_evidence')
 report={'run':'R55 QUITE full-network negative-answer evidence replay','status':'SENTINEL_ZERO_EVIDENCE_SUPPORTED' if support else 'SENTINEL_CLAIM_NOT_CONFIRMED',
  'source_commit':COMMIT,'metadata_git_blob_sha1':blob,'metadata_sha256':hashlib.sha256(meta).hexdigest(),'problog_version':version,'selected_official_train_subnetworks':len(selected),
  'payload_requests':dict(files),'negative_answers':sum(neg_counts.values()),'partition_results':parts,
  'group_results':{g:{k:gp[g][k] for k in ('subnetworks','negative_answers',*CATS)} for g in sorted(ALLOWED)},
  'outcomes':{k:total[k] for k in CATS},'official_validation_or_test_payloads_requested':False,'unapproved_groups_requested':False,
  'retained_values_ids_or_text':False,'solver_messages_retained':False,'models_fit_or_predictions_made':False,
  'runtime':{'python':sys.version.split()[0],'platform':platform.platform()}}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
