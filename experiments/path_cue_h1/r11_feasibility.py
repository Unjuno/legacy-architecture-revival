#!/usr/bin/env python3
"""R11 train/validation-only H1 candidate screen; has no test input option."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,resource,subprocess,time
from collections import deque
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[2]
TRAIN=ROOT/'results/r11_generated_mechanics_20261204_r1/train.jsonl'
VALID=ROOT/'results/r11_generated_mechanics_20261204_r1/validation.jsonl'
MODEL='distilbert/distilbert-base-uncased'; REV='12040accade4e8a0f71eabdb258fecc2e7e948be'
LABELS=('north','south','east','west'); VEC={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return [json.loads(x) for x in p.read_text().splitlines()]
def stack():
 import torch
 from transformers import AutoModel,AutoTokenizer
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
 tok=AutoTokenizer.from_pretrained(MODEL,revision=REV,local_files_only=True)
 enc=AutoModel.from_pretrained(MODEL,revision=REV,local_files_only=True).eval()
 for p in enc.parameters():p.requires_grad_(False)
 return torch,tok,enc
def encode(texts,torch,tok,enc):
 out=[]
 with torch.no_grad():
  for i in range(0,len(texts),64):
   batch=tok(texts[i:i+64],padding=True,truncation=True,max_length=64,return_tensors='pt')
   out.append(enc(**batch).last_hidden_state[:,0,:].cpu())
 return torch.cat(out)
def fit(seed,torch,x,y,stories):
 import torch.nn as nn
 ids=sorted(set(stories));random.Random(910000+seed).shuffle(ids);hold=set(ids[:max(1,round(.1*len(ids)))])
 tr=[i for i,s in enumerate(stories) if s not in hold];dv=[i for i,s in enumerate(stories) if s in hold]
 torch.manual_seed(seed);head=nn.Linear(x.shape[1],4);opt=torch.optim.AdamW(head.parameters(),lr=.01,weight_decay=.01)
 best=-1;state=None;be=0;stale=0;hist=[];t0=time.perf_counter()
 for ep in range(1,101):
  head.train();order=list(tr);random.Random(seed*1000+ep).shuffle(order)
  for j in range(0,len(order),32):
   ix=order[j:j+32];target=torch.tensor([LABELS.index(y[q]) for q in ix]);opt.zero_grad(set_to_none=True);loss=nn.functional.cross_entropy(head(x[ix]),target);loss.backward();opt.step()
  head.eval()
  with torch.no_grad():pred=head(x[dv]).argmax(-1).tolist()
  acc=sum(LABELS[p]==y[i] for p,i in zip(pred,dv))/len(dv);hist.append(acc)
  if acc>best:best=acc;be=ep;stale=0;state={k:v.detach().clone() for k,v in head.state_dict().items()}
  else:stale+=1
  if stale>=10:break
 head.load_state_dict(state)
 return head,{'seed':seed,'best_epoch':be,'holdout_accuracy':best,'train_rows':len(tr),'holdout_rows':len(dv),'history':hist,'fit_seconds':time.perf_counter()-t0}
def parse_fact(s):
 if not s.startswith('The ') or not s.endswith('.'):return None
 parts=s[4:-1].split(' is ')
 if len(parts)!=2:return None
 left,tail=parts; right_split=tail.rfind(' the ')
 if right_split<0:return None
 obj=tail[right_split+5:];cue=tail[:right_split]
 return (left,cue,obj) if left.startswith('entity') and obj.startswith('entity') else None
def bfs(graph,src,dst):
 q=deque([src]);prev={src:None}
 while q:
  x=q.popleft()
  if x==dst:
   p=[]
   while prev[x] is not None:old,d=prev[x];p.append(d);x=old
   return list(reversed(p))
  for d,y in sorted(graph.get(x,())):
   if y not in prev:prev[y]=(x,d);q.append(y)
 return None
def route(stories,preds,method,seed):
 rows=[];cursor=0
 for story in stories:
  g={}
  for f in story['facts']:
   parsed=parse_fact(f['text']);d=None
   if method=='O':d=f['direction']
   elif method=='A':
    if f['template_id']==-1:d=f['direction']
   else:d=preds[cursor]
   cursor+=1
   if d in VEC:
    # “A is north of B” means B→A is north and A→B is south.
    g.setdefault(f['object'],[]).append((d,f['subject']))
    opp={'north':'south','south':'north','east':'west','west':'east'}[d]
    g.setdefault(f['subject'],[]).append((opp,f['object']))
  for qi,q in enumerate(story['queries']):
   pred=bfs(g,q['source'],q['target']);rows.append({'seed':seed,'story_id':story['story_id'],'query_index':qi,'method':method,'prediction':pred,'gold':q['gold'],'correct':pred==q['gold']})
 return rows
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',required=True,type=Path);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise RuntimeError(f'clean registered commit required: {head} dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
 train,valid=load(TRAIN),load(VALID)
 if len(train)!=1200 or len(valid)!=400 or any(r['split']!='train' for r in train) or any(r['split']!='validation' for r in valid):raise ValueError('fixed split guard failed')
 if any((r['seed'],r['story_id'])!=(2026120401,i) for i,r in enumerate(train)) or any((r['seed'],r['story_id'])!=(2026120402,i) for i,r in enumerate(valid)):raise ValueError('seed/story guard failed')
 trainmeta=[(r['story_id'],f) for r in train for f in r['facts']];validmeta=[(r['story_id'],f) for r in valid for f in r['facts']]
 torch,tok,enc=stack();t0=time.perf_counter();tx=encode([f['text'] for _,f in trainmeta],torch,tok,enc);vx=encode([f['text'] for _,f in validmeta],torch,tok,enc);encode_seconds=time.perf_counter()-t0
 groups={'B':[i for i,(_,f) in enumerate(trainmeta) if f['template_id']==-1], 'C':list(range(len(trainmeta)))}
 heads={};fits={};preds={};query=[];relation=[];seeds=(17,23,41)
 for group in ('B','C'):
  ix=groups[group];x=tx[ix];y=[trainmeta[i][1]['direction'] for i in ix];stories=[trainmeta[i][0] for i in ix]
  preds[group]={}
  for seed in seeds:
   h,rec=fit(seed,torch,x,y,stories);rec['group']=group;fits[f'{group}_{seed}']=rec
   with torch.no_grad():p=[LABELS[j] for j in h(vx).argmax(-1).tolist()]
   preds[group][seed]=p;heads[f'{group}_{seed}']={'weight':h.weight.detach().tolist(),'bias':h.bias.detach().tolist()}
   for j,((sid,f),label) in enumerate(zip(validmeta,p)):
    relation.append({'group':group,'seed':seed,'fact_index':j,'story_id':sid,'text':f['text'],'gold':f['direction'],'prediction':label,'template_id':f['template_id']})
   query.extend(route(valid,p,'A',seed) if group=='B' else [])
   query.extend(route(valid,p,'B_'+group,seed))
   query.extend(route(valid,[],'O',seed)) if group=='B' else None
 # per-seed query evaluator consumes validation relations in story/fact order.
 metrics={}
 for m in ('A','B_B','B_C','O'):
  rs=[r for r in query if r['method']==m];metrics[m]={'correct':sum(x['correct'] for x in rs),'total':len(rs),'accuracy':sum(x['correct'] for x in rs)/len(rs) if rs else None}
 status='VALIDATION_CANDIDATE_PASS' if metrics['B_C']['accuracy']>=.85 and metrics['O']['accuracy']==1 else 'VALIDATION_CANDIDATE_FAIL'
 a.run.mkdir(parents=True,exist_ok=True)
 (a.run/'validation_queries.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in query))
 (a.run/'validation_relations.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in relation))
 (a.run/'heads.json').write_text(json.dumps(heads,sort_keys=True))
 summary={'status':status,'metrics':metrics,'per_seed':{m:{str(s):sum(r['correct'] for r in query if r['method']==m and r['seed']==s)/sum(1 for r in query if r['method']==m and r['seed']==s) for s in seeds} for m in ('A','B_B','B_C','O')},'fit':fits,'training_stories':len(train),'training_fact_rows':len(trainmeta),'B_train_rows':len(groups['B']),'C_train_rows':len(groups['C']),'validation_stories':len(valid),'validation_fact_rows':len(validmeta),'validation_queries_per_seed':sum(len(r['queries']) for r in valid),'encoder_seconds':encode_seconds,'H1':'NOT_TESTED_CONFIRMATORY','H2':'NOT_TESTED','H3':'NOT_TESTED','test_data_generated_or_accessed':False}
 env={'registered_commit':head,'python':platform.python_version(),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'device':'cpu','threads':torch.get_num_threads(),'precision':'float32','model':MODEL,'revision':REV,'train_sha256':sha(TRAIN),'validation_sha256':sha(VALID),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'test_data_generated_or_accessed':False}
 (a.run/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');(a.run/'environment.json').write_text(json.dumps(env,indent=2,sort_keys=True)+'\n')
 sums=[]
 for p in sorted(a.run.iterdir()):
  if p.is_file() and p.name!='SHA256SUMS':sums.append(f'{sha(p)}  {p.name}')
 (a.run/'SHA256SUMS').write_text('\n'.join(sums)+'\n');print(json.dumps({'status':status,'metrics':metrics,'query_rows':len(query),'relation_rows':len(relation),'encoder_seconds':encode_seconds}))
if __name__=='__main__':main()
