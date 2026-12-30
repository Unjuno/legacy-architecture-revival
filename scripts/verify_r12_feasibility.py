#!/usr/bin/env python3
"""Independent R12 prediction and path audit using pinned encoder/heads."""
from __future__ import annotations
import argparse,hashlib,json,os
from collections import deque
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1];TRAIN=ROOT/'results/r12_generated_mechanics_20261204_r1/train.jsonl';VALID=ROOT/'results/r12_generated_mechanics_20261204_r1/validation.jsonl'
MODEL='distilbert/distilbert-base-uncased';REV='12040accade4e8a0f71eabdb258fecc2e7e948be';LABELS=('north','south','east','west');OPP={'north':'south','south':'north','east':'west','west':'east'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def bfs(g,s,t):
 q=deque([s]);prev={s:None}
 while q:
  x=q.popleft()
  if x==t:
   o=[]
   while prev[x] is not None:y,d=prev[x];o.append(d);x=y
   return list(reversed(o))
  for d,y in sorted(g.get(x,())):
   if y not in prev:prev[y]=(x,d);q.append(y)
 return None
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);a=p.parse_args();err=[]
 if (a.run/'test.jsonl').exists():err.append('test_file_present')
 tr=load(TRAIN);va=load(VALID);meta=[(s['story_id'],f) for s in va for f in s['facts']]
 rel=[json.loads(x) for x in (a.run/'validation_relations.jsonl').read_text().splitlines()];qr=[json.loads(x) for x in (a.run/'validation_queries.jsonl').read_text().splitlines()]
 heads=json.loads((a.run/'heads.json').read_text());summary=json.loads((a.run/'summary.json').read_text());env=json.loads((a.run/'environment.json').read_text())
 if env['train_sha256']!=sha(TRAIN) or env['validation_sha256']!=sha(VALID):err.append('input_hash')
 if env.get('test_data_generated_or_accessed') is not False:err.append('test_boundary')
 import torch
 from transformers import AutoModel,AutoTokenizer
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
 tok=AutoTokenizer.from_pretrained(MODEL,revision=REV,local_files_only=True);enc=AutoModel.from_pretrained(MODEL,revision=REV,local_files_only=True).eval()
 for p0 in enc.parameters():p0.requires_grad_(False)
 cls=[];span=[]
 with torch.no_grad():
  for i in range(0,len(meta),32):
   batchmeta=meta[i:i+32];bt=tok([f['text'] for _,f in batchmeta],padding=True,truncation=True,max_length=64,return_offsets_mapping=True,return_tensors='pt');offs=bt.pop('offset_mapping');hid=enc(**bt).last_hidden_state.cpu();cls.extend(hid[:,0,:]);
   for j,(_,f) in enumerate(batchmeta):
    cs,ce=f['cue_span'];mask=(offs[j,:,0]>=cs)&(offs[j,:,1]<=ce)&(offs[j,:,1]>offs[j,:,0])
    if not bool(mask.any()):err.append('empty_span_'+str(i+j));span.append(torch.zeros(hid.shape[-1]));continue
    span.append(hid[j,mask,:].mean(0))
 feats={'CLS':torch.stack(cls),'SPAN':torch.stack(span)}
 for group in ('CLS','SPAN'):
  for seed in (17,23,41):
   h=heads[f'{group}_{seed}'];w=torch.tensor(h['weight']);b=torch.tensor(h['bias'])
   with torch.no_grad():preds=[LABELS[i] for i in (feats[group]@w.T+b).argmax(-1).tolist()]
   saved=[r for r in rel if r['group']==group and r['seed']==seed]
   if len(saved)!=len(meta):err.append(f'{group}_{seed}_relation_count')
   for i,((sid,f),r,pred) in enumerate(zip(meta,saved,preds)):
    if (r['fact_index'],r['story_id'],r['text'],r['gold'],r['prediction'],r['cue_span'])!=(i,sid,f['text'],f['direction'],pred,f['cue_span']):err.append(f'{group}_{seed}_relation_{i}')
 for method in ('A','CLS','SPAN','O'):
  for seed in (17,23,41):
   rows=[x for x in qr if x['method']==method and x['seed']==seed];rpred=[x['prediction'] for x in rel if x['group']==method and x['seed']==seed] if method in ('CLS','SPAN') else [];cur=0;expect=[]
   for st in va:
    g={}
    for f in st['facts']:
     if method=='O':d=f['direction']
     elif method=='A':d=f['direction'] if f['template_id']==-1 else None
     else:d=rpred[cur]
     cur+=1
     if d in OPP:g.setdefault(f['object'],[]).append((d,f['subject']));g.setdefault(f['subject'],[]).append((OPP[d],f['object']))
    for qi,q in enumerate(st['queries']):
     pred=bfs(g,q['source'],q['target']);expect.append((st['story_id'],qi,pred,q['gold'],pred==q['gold']))
   if len(rows)!=len(expect):err.append(f'{method}_{seed}_query_count')
   for r,e in zip(rows,expect):
    if (r['story_id'],r['query_index'],r['prediction'],r['gold'],r['correct'])!=e:err.append(f'{method}_{seed}_query_{e[0]}_{e[1]}')
 metrics={}
 for m in ('A','CLS','SPAN','O'):
  rr=[r for r in qr if r['method']==m];metrics[m]={'correct':sum(r['correct'] for r in rr),'total':len(rr),'accuracy':sum(r['correct'] for r in rr)/len(rr) if rr else None}
 if summary.get('metrics')!=metrics:err.append('summary_metrics')
 report={'status':'PASS' if not err else 'FAIL','error_count':len(err),'errors':err[:100],'validation_relation_rows':len(rel),'validation_query_rows':len(qr),'metrics_recomputed':metrics,'test_member_present':False,'input_sha256':{'train':sha(TRAIN),'validation':sha(VALID)}}
 (a.run/'independent_verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True));raise SystemExit(bool(err))
if __name__=='__main__':main()
