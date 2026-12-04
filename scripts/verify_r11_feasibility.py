#!/usr/bin/env python3
"""Independent R11 audit: re-encode validation facts, replay heads/routes, recompute metrics."""
from __future__ import annotations
import argparse,hashlib,json,os
from collections import deque
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1];TRAIN=ROOT/'results/r11_generated_mechanics_20261204_r1/train.jsonl';VALID=ROOT/'results/r11_generated_mechanics_20261204_r1/validation.jsonl'
MODEL='distilbert/distilbert-base-uncased';REV='12040accade4e8a0f71eabdb258fecc2e7e948be';LABELS=('north','south','east','west');OPP={'north':'south','south':'north','east':'west','west':'east'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def bfs(g,s,t):
 q=deque([s]);p={s:None}
 while q:
  x=q.popleft()
  if x==t:
   z=[]
   while p[x] is not None:y,d=p[x];z.append(d);x=y
   return list(reversed(z))
  for d,y in sorted(g.get(x,())):
   if y not in p:p[y]=(x,d);q.append(y)
 return None
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',required=True,type=Path);a=ap.parse_args();err=[];_train=load(TRAIN);va=load(VALID)
 if (a.run/'test.jsonl').exists():err.append('unexpected_test_file')
 for f in ('validation_queries.jsonl','validation_relations.jsonl','heads.json','summary.json','environment.json','SHA256SUMS'):
  if not (a.run/f).exists():err.append('missing_'+f)
 if err:raise SystemExit(json.dumps(err))
 summary=json.loads((a.run/'summary.json').read_text());env=json.loads((a.run/'environment.json').read_text());heads=json.loads((a.run/'heads.json').read_text())
 if env['train_sha256']!=sha(TRAIN) or env['validation_sha256']!=sha(VALID):err.append('input_hash')
 if env.get('test_data_generated_or_accessed') is not False:err.append('test_boundary')
 facts=[(r['story_id'],f) for r in va for f in r['facts']]
 rel=[json.loads(x) for x in (a.run/'validation_relations.jsonl').read_text().splitlines()]
 qrows=[json.loads(x) for x in (a.run/'validation_queries.jsonl').read_text().splitlines()]
 # Recompute encoder features and each saved linear head independently.
 import torch
 from transformers import AutoModel,AutoTokenizer
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
 tok=AutoTokenizer.from_pretrained(MODEL,revision=REV,local_files_only=True);enc=AutoModel.from_pretrained(MODEL,revision=REV,local_files_only=True).eval()
 for p in enc.parameters():p.requires_grad_(False)
 z=[]
 with torch.no_grad():
  for i in range(0,len(facts),64):
   batch=tok([f['text'] for _,f in facts[i:i+64]],padding=True,truncation=True,max_length=64,return_tensors='pt');z.append(enc(**batch).last_hidden_state[:,0,:].cpu())
 x=torch.cat(z)
 for group in ('B','C'):
  for seed in (17,23,41):
   key=f'{group}_{seed}';h=heads[key];w=torch.tensor(h['weight']);b=torch.tensor(h['bias']);
   # Only output predictions require the validation features.
   with torch.no_grad():p=[LABELS[i] for i in (x@w.T+b).argmax(-1).tolist()]
   saved=[r for r in rel if r['group']==group and r['seed']==seed]
   if len(saved)!=len(facts):err.append(key+'_relation_count')
   for i,(row,pred,(sid,fact)) in enumerate(zip(saved,p,facts)):
    if row.get('fact_index')!=i or row.get('story_id')!=sid or row.get('text')!=fact['text'] or row.get('gold')!=fact['direction'] or row.get('prediction')!=pred:err.append(key+f'_relation_{i}')
 # Independently reconstruct graph and compare every saved query row.
 for method in ('A','B_B','B_C','O'):
  for seed in (17,23,41):
   rows=[r for r in qrows if r['method']==method and r['seed']==seed];cursor=0;expected=[]
   relation_pred=None
   if method.startswith('B_'):
    group=method[-1];rr=[r for r in rel if r['group']==group and r['seed']==seed];relation_pred=[r['prediction'] for r in rr]
   for story in va:
    g={}
    for f in story['facts']:
     if method=='O':d=f['direction']
     elif method=='A':d=f['direction'] if f['template_id']==-1 else None
     else:d=relation_pred[cursor]
     cursor+=1
     if d in OPP:g.setdefault(f['subject'],[]).append((d,f['object']));g.setdefault(f['object'],[]).append((OPP[d],f['subject']))
    for qi,q in enumerate(story['queries']):
     pred=bfs(g,q['source'],q['target']);expected.append((story['story_id'],qi,pred,q['gold'],pred==q['gold']))
   if len(rows)!=len(expected):err.append(method+str(seed)+'_query_count')
   for r,e in zip(rows,expected):
    got=(r['story_id'],r['query_index'],r['prediction'],r['gold'],r['correct'])
    if got!=e:err.append(method+str(seed)+f'_query_{e[0]}_{e[1]}')
 metrics={}
 for m in ('A','B_B','B_C','O'):
  rr=[r for r in qrows if r['method']==m];metrics[m]={'correct':sum(r['correct'] for r in rr),'total':len(rr),'accuracy':sum(r['correct'] for r in rr)/len(rr) if rr else None}
 if metrics!=summary['metrics']:err.append('summary_metrics')
 report={'status':'PASS' if not err else 'FAIL','error_count':len(err),'errors':err[:100],'input_hashes':{'train':sha(TRAIN),'validation':sha(VALID)},'validation_query_rows':len(qrows),'relation_prediction_rows':len(rel),'test_member_present':False,'metrics_recomputed':metrics}
 (a.run/'independent_verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True));raise SystemExit(bool(err))
if __name__=='__main__':main()
