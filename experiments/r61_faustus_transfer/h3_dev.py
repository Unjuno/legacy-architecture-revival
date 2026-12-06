#!/usr/bin/env python3
"""R61 H3 train/development-only four-relation R-GCN adequacy screen."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,subprocess,sys,time,copy
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parents[2];REL=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41);NODES=20;WIDTH=64;BATCH=128

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def encode(stories):
 X=[];A=[];SRC=[];TGT=[];Y=[];groups=[]
 for s in stories:
  for q in s['queries']:
   names=sorted({v for f in s['facts'] for v in (f['head'],f['tail'])}|{q['start'],q['target']})
   if len(names)>NODES:raise ValueError('node cap violated')
   ids={v:i for i,v in enumerate(names)};x=np.zeros((NODES,18),np.float32);x[ids[q['start']],0]=1;x[ids[q['target']],1]=1;seq=np.zeros(16,np.float32)
   if len(q['relations'])>4:raise ValueError('path sequence cap')
   for pos,r in enumerate(q['relations']):seq[pos*4+REL.index(r)]=1
   x[:,2:]=seq
   aa=np.zeros((4,NODES,NODES),np.float32)
   for f in s['facts']:aa[REL.index(f['relation']),ids[f['tail']],ids[f['head']]]=1
   X.append(x);A.append(aa);SRC.append(ids[q['start']]);TGT.append(ids[q['target']]);Y.append(int(q['answer']));groups.append((s['story_id'],q['query_id']))
 return tuple(torch.tensor(z) for z in (X,A,SRC,TGT,Y)),groups
class Layer(nn.Module):
 def __init__(self,di,do):
  super().__init__();self.root=nn.Linear(di,do);self.rel=nn.Parameter(torch.empty(4,di,do));nn.init.xavier_uniform_(self.rel)
 def forward(self,x,a):
  msg=0
  for r in range(4):msg=msg+torch.bmm(a[:,r],x)@self.rel[r]
  return torch.relu(self.root(x)+msg)
class Net(nn.Module):
 def __init__(self):
  super().__init__();self.layers=nn.ModuleList([Layer(18,WIDTH)]+[Layer(WIDTH,WIDTH) for _ in range(3)]);self.out=nn.Sequential(nn.Linear(WIDTH*3+16,WIDTH),nn.ReLU(),nn.Linear(WIDTH,2))
 def forward(self,x,a,src,tgt):
  h=x
  for layer in self.layers:h=layer(h,a)
  ids=torch.arange(len(h),device=h.device);hs=h[ids,src];ht=h[ids,tgt];q=x[:,0,2:]
  return self.out(torch.cat((hs,ht,hs*ht,q),1))
def batches(ids,batch=BATCH):
 for i in range(0,len(ids),batch):yield ids[i:i+batch]
def run():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit('CLEAN_REGISTERED_COMMIT_REQUIRED')
 if a.out.exists():raise SystemExit('REFUSE_EXISTING_OUTPUT')
 m=json.loads((a.data_dir/'data_manifest.json').read_text())
 if m.get('stage')!='DEVELOPMENT_ONLY' or m.get('confirmation_created'):raise SystemExit('DEV_ONLY_RUNNER_REFUSES_CONFIRMATION')
 if m.get('generator_sha256')!=sha(ROOT/'experiments/r61_faustus_transfer/generate_data.py'):raise SystemExit('GENERATOR_HASH_MISMATCH')
 for nm in ('train','development'):
  if sha(a.data_dir/f'{nm}.jsonl')!=m['splits'][f'{nm}.jsonl']['sha256']:raise SystemExit('DATA_HASH_MISMATCH')
 train,dev=rows(a.data_dir/'train.jsonl'),rows(a.data_dir/'development.jsonl');tr,gr=encode(train);dv,gdev=encode(dev);tx,ta,ts,tt,ty=tr;vx,va,vs,vt,vy=dv
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True);a.out.mkdir(parents=True);records=[];result={'status':'R61_H3_DEVELOPMENT_SCREEN','registered_commit':head,'runner_sha256':sha(Path(__file__).resolve()),'verifier_sha256':sha(ROOT/'scripts/verify_r61_h3_dev.py'),'data_manifest_sha256':sha(a.data_dir/'data_manifest.json'),'train_sha256':sha(a.data_dir/'train.jsonl'),'development_sha256':sha(a.data_dir/'development.jsonl'),'python':sys.version.split()[0],'platform':platform.platform(),'numpy':np.__version__,'torch':torch.__version__,'cpu_model':next((z.split(':',1)[1].strip() for z in Path('/proc/cpuinfo').read_text().splitlines() if z.startswith('model name')),'unknown'),'threads':1,'architecture':{'layers':4,'width':WIDTH,'relation_types':4,'node_cap':NODES,'attention':False},'seed_results':[],'confirmation_accessed':False}
 storyids=sorted(s['story_id'] for s in train)
 for seed in SEEDS:
  rng=random.Random(seed);ordered=storyids.copy();rng.shuffle(ordered);nst=max(1,round(.10*len(ordered)));stopstories=set(ordered[:nst]);fitstories=set(ordered[nst:]);fitids=[i for i,(sid,_) in enumerate(gr) if sid in fitstories];stopids=[i for i,(sid,_) in enumerate(gr) if sid in stopstories]
  torch.manual_seed(seed);net=Net();opt=torch.optim.Adam(net.parameters(),lr=.001);lossfn=nn.CrossEntropyLoss();best=1e9;beststate=None;bestepoch=0;wait=0;converged=False;t0=time.perf_counter()
  for epoch in range(1,101):
   net.train();shuffle=fitids.copy();random.Random(seed*1000+epoch).shuffle(shuffle)
   for ix in batches(shuffle):
    logits=net(tx[ix],ta[ix],ts[ix],tt[ix]);loss=lossfn(logits,ty[ix]);opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),1.0);opt.step()
   net.eval()
   with torch.no_grad():
    vals=[]
    for ix in batches(stopids):vals.append(float(lossfn(net(tx[ix],ta[ix],ts[ix],tt[ix]),ty[ix])))
   val=float(np.mean(vals))
   if val<best-1e-6:best=val;beststate=copy.deepcopy(net.state_dict());bestepoch=epoch;wait=0
   else:wait+=1
   if wait>=10:converged=True;break
  fitsec=time.perf_counter()-t0
  if beststate is None:raise RuntimeError('no valid checkpoint')
  net.load_state_dict(beststate);net.eval();pred=[]
  with torch.no_grad():
   for ix in batches(list(range(len(gdev)))):pred.extend(net(vx[ix],va[ix],vs[ix],vt[ix]).argmax(1).tolist())
  acc=float(np.mean(np.array(pred)==vy.numpy()));result['seed_results'].append({'seed':seed,'dev_accuracy':acc,'stop_loss':best,'best_epoch':bestepoch,'epochs_run':epoch,'early_stopped':converged,'fit_seconds':fitsec,'fit_stories':len(fitstories),'stop_stories':len(stopstories)})
  for (sid,qid),gold,p in zip(gdev,vy.tolist(),pred):records.append({'seed':seed,'story_id':sid,'query_id':qid,'gold':int(gold),'predicted':int(p)})
  torch.save(beststate,a.out/f'rgcn_seed_{seed}.pt')
 result['mean_dev_accuracy']=float(np.mean([x['dev_accuracy'] for x in result['seed_results']]));result['minimum_seed_dev_accuracy']=min(x['dev_accuracy'] for x in result['seed_results']);result['dev_h3_gate']=bool(result['mean_dev_accuracy']>=.95 and result['minimum_seed_dev_accuracy']>=.90 and all(x['early_stopped'] for x in result['seed_results']));result['gate_decision']='PASS_R61_DEV_ADEQUACY' if result['dev_h3_gate'] else 'FAIL_R61_DEV_ADEQUACY';result['checkpoint_bytes']={str(s):(a.out/f'rgcn_seed_{s}.pt').stat().st_size for s in SEEDS};result['checkpoint_sha256']={str(s):sha(a.out/f'rgcn_seed_{s}.pt') for s in SEEDS}
 (a.out/'predictions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in records));(a.out/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:result[k] for k in ('mean_dev_accuracy','minimum_seed_dev_accuracy','dev_h3_gate','gate_decision')},indent=2))
if __name__=='__main__':run()
