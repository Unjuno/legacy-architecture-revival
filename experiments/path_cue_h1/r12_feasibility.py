#!/usr/bin/env python3
"""R12 train/validation-only [CLS] vs relation-span feature screen."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,resource,subprocess,time
from collections import deque
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[2]
TRAIN=ROOT/'results/r12_generated_mechanics_20261204_r1/train.jsonl';VALID=ROOT/'results/r12_generated_mechanics_20261204_r1/validation.jsonl'
MODEL='distilbert/distilbert-base-uncased';REV='12040accade4e8a0f71eabdb258fecc2e7e948be';LABELS=('north','south','east','west');OPP={'north':'south','south':'north','east':'west','west':'east'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def stack():
 import torch
 from transformers import AutoModel,AutoTokenizer
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
 tok=AutoTokenizer.from_pretrained(MODEL,revision=REV,local_files_only=True);enc=AutoModel.from_pretrained(MODEL,revision=REV,local_files_only=True).eval()
 for p in enc.parameters():p.requires_grad_(False)
 return torch,tok,enc
def encode(rows,torch,tok,enc):
 cls=[];span=[];t0=time.perf_counter()
 with torch.no_grad():
  for i in range(0,len(rows),32):
   batchrows=rows[i:i+32];texts=[r['text'] for r in batchrows]
   bt=tok(texts,padding=True,truncation=True,max_length=64,return_offsets_mapping=True,return_tensors='pt')
   off=bt.pop('offset_mapping');out=enc(**bt).last_hidden_state.cpu();cls.append(out[:,0,:])
   pooled=[]
   for j,r in enumerate(batchrows):
    cs,ce=r['cue_span'];mask=(off[j,:,0]>=cs)&(off[j,:,1]<=ce)&(off[j,:,1]>off[j,:,0])
    if not bool(mask.any()):raise ValueError('empty contextual cue span')
    pooled.append(out[j,mask,:].mean(0))
   span.append(torch.stack(pooled))
 return torch.cat(cls),torch.cat(span),time.perf_counter()-t0
def fit(seed,torch,x,y,stories):
 import torch.nn as nn
 ids=sorted(set(stories));random.Random(912000+seed).shuffle(ids);hold=set(ids[:max(1,round(.1*len(ids)))])
 tr=[i for i,s in enumerate(stories) if s not in hold];dv=[i for i,s in enumerate(stories) if s in hold]
 torch.manual_seed(seed);h=nn.Linear(x.shape[1],4);opt=torch.optim.AdamW(h.parameters(),lr=.01,weight_decay=.01)
 best=-1;best_state=None;best_epoch=0;stale=0;hist=[];t0=time.perf_counter()
 for ep in range(1,101):
  h.train();order=list(tr);random.Random(seed*1000+ep).shuffle(order)
  for j in range(0,len(order),32):
   ix=order[j:j+32];yy=torch.tensor([LABELS.index(y[k]) for k in ix]);opt.zero_grad(set_to_none=True);loss=torch.nn.functional.cross_entropy(h(x[ix]),yy);loss.backward();opt.step()
  h.eval()
  with torch.no_grad():pred=h(x[dv]).argmax(-1).tolist()
  acc=sum(LABELS[p]==y[k] for p,k in zip(pred,dv))/len(dv);hist.append(acc)
  if acc>best:best=acc;best_epoch=ep;stale=0;best_state={k:v.detach().clone() for k,v in h.state_dict().items()}
  else:stale+=1
  if stale>=10:break
 h.load_state_dict(best_state)
 return h,{'seed':seed,'best_epoch':best_epoch,'holdout_accuracy':best,'train_rows':len(tr),'holdout_rows':len(dv),'history':hist,'fit_seconds':time.perf_counter()-t0}
def bfs(g,s,t):
 q=deque([s]);prev={s:None}
 while q:
  x=q.popleft()
  if x==t:
   z=[]
   while prev[x] is not None:y,d=prev[x];z.append(d);x=y
   return list(reversed(z))
  for d,y in sorted(g.get(x,())):
   if y not in prev:prev[y]=(x,d);q.append(y)
 return None
def routes(stories,preds,method,seed):
 out=[];cur=0
 for st in stories:
  g={}
  for f in st['facts']:
   if method=='O':d=f['direction']
   elif method=='A':d=f['direction'] if f['template_id']==-1 else None
   else:d=preds[cur]
   cur+=1
   if d in OPP:
    # A is north of B => B->A north, A->B south.
    g.setdefault(f['object'],[]).append((d,f['subject']));g.setdefault(f['subject'],[]).append((OPP[d],f['object']))
  for qi,q in enumerate(st['queries']):
   pred=bfs(g,q['source'],q['target']);out.append({'seed':seed,'story_id':st['story_id'],'query_index':qi,'method':method,'prediction':pred,'gold':q['gold'],'correct':pred==q['gold']})
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);p.add_argument('--registered-commit',required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise RuntimeError(f'clean registered commit required: {head}, dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
 tr,va=load(TRAIN),load(VALID)
 if len(tr)!=200 or len(va)!=400 or any(r['split']!='train' for r in tr) or any(r['split']!='validation' for r in va):raise ValueError('fixed split guard')
 if any((r['seed'],r['story_id'])!=(2026120410,i) for i,r in enumerate(tr)) or any((r['seed'],r['story_id'])!=(2026120411,i) for i,r in enumerate(va)):raise ValueError('split identity guard')
 trmeta=[(r['story_id'],f) for r in tr for f in r['facts']];vmeta=[(r['story_id'],f) for r in va for f in r['facts']]
 torch,tok,enc=stack();tx,ts,tc=encode([f for _,f in trmeta],torch,tok,enc);vx,vs,vc=encode([f for _,f in vmeta],torch,tok,enc)
 y=[f['direction'] for _,f in trmeta];sids=[sid for sid,_ in trmeta];heads={};fits={};rel=[];query=[];seeds=(17,23,41)
 for group,xtr,xv in (('CLS',tx,vx),('SPAN',ts,vs)):
  for seed in seeds:
   h,rec=fit(seed,torch,xtr,y,sids);fits[f'{group}_{seed}']=rec
   with torch.no_grad():pvals=[LABELS[j] for j in h(xv).argmax(-1).tolist()]
   heads[f'{group}_{seed}']={'weight':h.weight.detach().tolist(),'bias':h.bias.detach().tolist()}
   for i,((sid,f),pred) in enumerate(zip(vmeta,pvals)):
    rel.append({'group':group,'seed':seed,'fact_index':i,'story_id':sid,'text':f['text'],'gold':f['direction'],'prediction':pred,'template_id':f['template_id'],'cue_span':f['cue_span']})
   query.extend(routes(va,pvals,group,seed))
   if group=='CLS':query.extend(routes(va,[], 'A',seed));query.extend(routes(va,[],'O',seed))
 metrics={}
 for m in ('A','CLS','SPAN','O'):
  rr=[x for x in query if x['method']==m];metrics[m]={'correct':sum(x['correct'] for x in rr),'total':len(rr),'accuracy':sum(x['correct'] for x in rr)/len(rr)}
 status='VALIDATION_CANDIDATE_PASS' if metrics['SPAN']['accuracy']>=.85 and metrics['O']['accuracy']==1 else 'VALIDATION_CANDIDATE_FAIL'
 a.run.mkdir(parents=True,exist_ok=True)
 (a.run/'validation_relations.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rel));(a.run/'validation_queries.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in query));(a.run/'heads.json').write_text(json.dumps(heads,sort_keys=True))
 summary={'status':status,'metrics':metrics,'per_seed':{m:{str(s):sum(x['correct'] for x in query if x['method']==m and x['seed']==s)/sum(1 for x in query if x['method']==m and x['seed']==s) for s in seeds} for m in ('A','CLS','SPAN','O')},'fit':fits,'training_stories':len(tr),'training_fact_rows':len(trmeta),'validation_stories':len(va),'validation_fact_rows':len(vmeta),'validation_queries_per_seed':sum(len(x['queries']) for x in va),'train_encoder_seconds':tc,'validation_encoder_seconds':vc,'H1':'NOT_TESTED_CONFIRMATORY','H2':'NOT_TESTED','H3':'NOT_TESTED','test_data_generated_or_accessed':False}
 env={'registered_commit':head,'python':platform.python_version(),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'device':'cpu','threads':torch.get_num_threads(),'precision':'float32','model':MODEL,'revision':REV,'train_sha256':sha(TRAIN),'validation_sha256':sha(VALID),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'test_data_generated_or_accessed':False}
 (a.run/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');(a.run/'environment.json').write_text(json.dumps(env,indent=2,sort_keys=True)+'\n')
 sums=[f'{sha(q)}  {q.name}' for q in sorted(a.run.iterdir()) if q.is_file() and q.name!='SHA256SUMS'];(a.run/'SHA256SUMS').write_text('\n'.join(sums)+'\n')
 print(json.dumps({'status':status,'metrics':metrics,'query_rows':len(query),'relation_rows':len(rel),'train_encoder_seconds':tc,'validation_encoder_seconds':vc}))
if __name__=='__main__':main()
