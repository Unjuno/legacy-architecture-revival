#!/usr/bin/env python3
"""Independent checkpoint and prediction replay for the R61 R-GCN screen."""
from __future__ import annotations
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parents[1];R=('parent_of','part_of','located_in','works_for');N=20;H=64
class IndependentLayer(nn.Module):
 def __init__(self,di,do):
  super().__init__();self.root=nn.Linear(di,do);self.rel=nn.Parameter(torch.empty(4,di,do));nn.init.xavier_uniform_(self.rel)
 def forward(self,h,a):
  accum=0
  for rel in range(4):accum=accum+torch.bmm(a[:,rel],h)@self.rel[rel]
  return torch.relu(self.root(h)+accum)
class ReplayNet(nn.Module):
 def __init__(self):
  super().__init__();self.layers=nn.ModuleList([IndependentLayer(18,H)]+[IndependentLayer(H,H) for _ in range(3)]);self.out=nn.Sequential(nn.Linear(3*H+16,H),nn.ReLU(),nn.Linear(H,2))
 def forward(self,x,a,src,tgt):
  h=x
  for layer in self.layers:h=layer(h,a)
  idx=torch.arange(len(h),device=h.device);u=h[idx,src];v=h[idx,tgt]
  return self.out(torch.cat([u,v,u*v,x[:,0,2:]],dim=1))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def prepare(stories):
 xs=[];ads=[];ss=[];ts=[];ys=[];ids=[]
 for story in stories:
  for q in story['queries']:
   names=sorted(set([z for fact in story['facts'] for z in (fact['head'],fact['tail'])]+[q['start'],q['target']]));ix={z:i for i,z in enumerate(names)}
   if len(names)>N:raise ValueError('node cap')
   x=np.zeros((N,18),np.float32);x[ix[q['start']],0]=1;x[ix[q['target']],1]=1
   spec=np.zeros(16,np.float32)
   for j,r in enumerate(q['relations']):spec[4*j+R.index(r)]=1
   x[:,2:]=spec
   adj=np.zeros((4,N,N),np.float32)
   for f in story['facts']:adj[R.index(f['relation']),ix[f['tail']],ix[f['head']]]=1
   xs.append(x);ads.append(adj);ss.append(ix[q['start']]);ts.append(ix[q['target']]);ys.append(int(q['answer']));ids.append((story['story_id'],q['query_id']))
 return torch.tensor(xs),torch.tensor(ads),torch.tensor(ss),torch.tensor(ts),torch.tensor(ys),ids
def direct(story,q):
 state={q['start']}
 for rel in q['relations']:state={f['tail'] for f in story['facts'] if f['relation']==rel and f['head'] in state}
 return int(q['target'] in state)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 data=json.loads((a.data_dir/'data_manifest.json').read_text());train=load(a.data_dir/'train.jsonl');dev=load(a.data_dir/'development.jsonl');m=json.loads((a.run/'summary.json').read_text());
 if m['train_sha256']!=digest(a.data_dir/'train.jsonl') or m['development_sha256']!=digest(a.data_dir/'development.jsonl'):raise ValueError('data hash mismatch')
 x,adj,src,tgt,y,ids=prepare(dev);torch.set_num_threads(1);preds=[];accs=[];ckhash={}
 for seed in (17,23,41):
  path=a.run/f'rgcn_seed_{seed}.pt';ckhash[str(seed)]=digest(path);net=ReplayNet();state=torch.load(path,map_location='cpu',weights_only=True);net.load_state_dict(state);net.eval();
  with torch.no_grad():p=net(x,adj,src,tgt).argmax(1).tolist()
  acc=float(np.mean(np.array(p)==y.numpy()));accs.append(acc);preds.extend({'seed':seed,'story_id':sid,'query_id':qid,'gold':int(g),'predicted':int(pr)} for (sid,qid),g,pr in zip(ids,y.tolist(),p))
 saved=[json.loads(z) for z in (a.run/'predictions.jsonl').read_text().splitlines() if z.strip()];key=lambda r:(r['seed'],r['story_id'],r['query_id'],r['gold'],r['predicted']);expected={key(r) for r in preds};got={key(r) for r in saved};mismatches=len(expected^got)+int(len(saved)!=len(got))
 for si,s in enumerate(dev):
  for q in s['queries']:
   if direct(s,q)!=int(q['answer']):raise ValueError('gold-edge oracle mismatch')
 summary_match=m.get('verifier_sha256')==digest(Path(__file__).resolve()) and m.get('runner_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/h3_dev.py') and all(abs(float(m['seed_results'][i]['dev_accuracy'])-accs[i])<1e-12 for i in range(3)) and abs(float(m['mean_dev_accuracy'])-float(np.mean(accs)))<1e-12 and m['checkpoint_sha256']==ckhash and m.get('dev_h3_gate')==bool(np.mean(accs)>=.95 and min(accs)>=.90 and all(z['early_stopped'] for z in m['seed_results']))
 out={'status':'PASS_R61_H3_INDEPENDENT_REPLAY' if mismatches==0 and summary_match else 'FAIL_R61_H3_INDEPENDENT_REPLAY','prediction_rows':len(saved),'replayed_rows':len(preds),'prediction_mismatches':mismatches,'replayed_seed_accuracy':dict(zip(('17','23','41'),accs)),'checkpoint_sha256':ckhash,'summary_matches_replay':summary_match,'gold_graph_oracle_checks':len(dev)*2,'confirmation_accessed':False,'python':sys.version.split()[0],'torch':torch.__version__}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
