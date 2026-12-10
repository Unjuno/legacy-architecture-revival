#!/usr/bin/env python3
"""Fit-only source-answer audit for the R80 typed-IR execution route."""
from __future__ import annotations
import argparse,hashlib,json,urllib.request
from collections import Counter
from pathlib import Path
from verify_fit_ast_roundtrip_v2 import solve
ROOT=Path(__file__).resolve().parents[2]
COMMIT='2d5197b867452da937ab9cd44091ec962da8a0b4'
BASE=f'https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus/data/'
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(path):
 req=urllib.request.Request(BASE+path,headers={'User-Agent':'legacy-architecture-revival-fit-answer-audit'})
 with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl');ap.add_argument('--run-dir',type=Path,required=True);ap.add_argument('--data-manifest',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/data_manifest.json');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 manifest=json.loads(a.data_manifest.read_text()); source_hashes=manifest['source_file_sha256']
 rows=[json.loads(z) for z in a.train_jsonl.read_text().splitlines() if z]; irrows=[json.loads(z) for z in (a.run_dir/'fit_ir.jsonl').read_text().splitlines() if z]
 by_group={}
 for key,info in manifest['subnetworks'].items():
  if info['group'] in {'ALARM','ASIA','CHILD','INSURANCE','MUNIN'}: by_group[(info['group'],info['file'])]=info
 source_data={}; verified_hashes={}
 for (group,file),info in by_group.items():
  raw=fetch(file+'.json'); actual=sha(raw); expected=source_hashes[file+'.json']
  if actual!=expected:raise ValueError(f'source JSON hash mismatch: {file}')
  data=json.loads(raw); source_data[(group,file)]=data; verified_hashes[file+'.json']=actual
 premises={};
 for r in rows:
  if r['kind']=='premise':premises.setdefault((r['group'],r['subnetwork']),[]).append(r['target'])
 result=[]; counts=Counter(); mismatches=[]
 for r,e in zip(rows,irrows):
  if any(r.get(k)!=e.get(k) for k in ('group','subnetwork','split','kind','record_index')):raise ValueError('source/IR row identity mismatch')
  if sha(r['target'].encode())!=e['source_target_sha256']:raise ValueError('source/IR target hash mismatch')
  if r['kind']!='qe':continue
  src=source_data[(r['group'],r['subnetwork'])]['evidence_query_pairs'][r['record_index']]
  gold=float(src['answer']); program='\n'.join(premises[(r['group'],r['subnetwork'])])+'\n'+r['target']
  outcome=solve(program)
  if gold<0:expected='inconsistent_evidence'; match=outcome['status']==expected
  else:expected='numeric'; match=outcome['status']==expected and abs(outcome['probability']-gold)<=1e-6
  counts[(expected,outcome['status'], 'match' if match else 'mismatch')]+=1
  x={'group':r['group'],'subnetwork':r['subnetwork'],'record_index':r['record_index'],'gold_answer':gold,'expected_status':expected,'result':outcome,'match':match}
  result.append(x)
  if not match:mismatches.append(x)
 report={'study':'R80 fit-only official JSON answer cross-check','status':'PASS_ALL_FIT_GOLD_ANSWERS' if not mismatches else 'FAIL_FIT_GOLD_ANSWERS','stage':'EXISTING_FIT_ONLY','source_commit':COMMIT,'source_json_sha256':verified_hashes,'fit_qes_checked':len(result),'status_cross_counts':{'|'.join(k):v for k,v in sorted(counts.items())},'mismatch_count':len(mismatches),'mismatches':mismatches,'development_confirmation_test_accessed':False,'model_run':False,'efficiency_claim':False,'limits':['Fit-only oracle conformity; answers are from official source JSON, not independent semantic annotation.','No learned representation, held-out generalization, H1/H2/H3, or efficiency tested.']}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n'); print(json.dumps({k:report[k] for k in ('status','fit_qes_checked','status_cross_counts','mismatch_count')},sort_keys=True))
if __name__=='__main__':main()
