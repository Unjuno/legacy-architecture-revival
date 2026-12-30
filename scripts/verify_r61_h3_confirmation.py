#!/usr/bin/env python3
"""Independent prediction replay and raw timing integrity checks for R61 H3."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parents[1];REL=('parent_of','part_of','located_in','works_for');N=20;H=64
class L(nn.Module):
 def __init__(self,di,do):
  super().__init__();self.root=nn.Linear(di,do);self.rel=nn.Parameter(torch.empty(4,di,do));nn.init.xavier_uniform_(self.rel)
 def forward(self,h,a):
  v=0
  for r in range(4):v=v+torch.bmm(a[:,r],h)@self.rel[r]
  return torch.relu(self.root(h)+v)
class Net(nn.Module):
 def __init__(self):
  super().__init__();self.layers=nn.ModuleList([L(18,H)]+[L(H,H) for _ in range(3)]);self.out=nn.Sequential(nn.Linear(3*H+16,H),nn.ReLU(),nn.Linear(H,2))
 def forward(self,x,a,s,t):
  h=x
  for m in self.layers:h=m(h,a)
  ix=torch.arange(len(h));u=h[ix,s];v=h[ix,t];return self.out(torch.cat((u,v,u*v,x[:,0,2:]),1))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def prep(stories):
 xx=[];aa=[];ss=[];tt=[];ids=[];gold=[]
 for story in stories:
  for q in story['queries']:
   names=sorted({v for f in story['facts'] for v in (f['head'],f['tail'])}|{q['start'],q['target']});ix={v:i for i,v in enumerate(names)};x=np.zeros((N,18),np.float32);x[ix[q['start']],0]=1;x[ix[q['target']],1]=1;seq=np.zeros(16,np.float32)
   for i,r in enumerate(q['relations']):seq[i*4+REL.index(r)]=1
   x[:,2:]=seq;a=np.zeros((4,N,N),np.float32)
   for f in story['facts']:a[REL.index(f['relation']),ix[f['tail']],ix[f['head']]]=1
   xx.append(x);aa.append(a);ss.append(ix[q['start']]);tt.append(ix[q['target']]);ids.append((story['story_id'],q['query_id']));gold.append(int(q['answer']))
 return torch.tensor(xx),torch.tensor(aa),torch.tensor(ss),torch.tensor(tt),ids,gold
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--checkpoints',type=Path,required=True);ap.add_argument('--classical',type=Path,required=True);ap.add_argument('--rgcn',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 stories=read(a.data_dir/'confirmation.jsonl');x,adj,s,t,ids,gold=prep(stories);torch.set_num_threads(1);expected=[]
 for seed in (17,23,41):
  model=Net();p=a.checkpoints/f'rgcn_seed_{seed}.pt';model.load_state_dict(torch.load(p,map_location='cpu',weights_only=True));model.eval()
  with torch.no_grad():pred=model(x,adj,s,t).argmax(1).tolist()
  expected.extend((seed,sid,qid,g,p) for (sid,qid),g,p in zip(ids,gold,pred))
 saved=read(a.rgcn/'predictions.jsonl');key=lambda z:(z['seed'],z['story_id'],z['query_id'],z['gold'],z['predicted']);want=set(expected);got={key(z) for z in saved};mismatch=len(want^got)+int(len(saved)!=len(got))
 cp=read(a.classical/'predictions.jsonl');errors=sum(int(z['predicted'])!=int(z['gold']) for z in cp)
 latency_rows={}
 for d in (a.classical,a.rgcn):
  rows=read(d/'latencies.jsonl');latency_rows[d.name]=len(rows);summary=json.loads((d/'summary.json').read_text());latency_rows[d.name+'_hashes']=bool(summary.get('predictions_sha256')==sha(d/'predictions.jsonl') and summary.get('latencies_sha256')==sha(d/'latencies.jsonl'))
 checks=latency_rows['classical']==12000 and latency_rows['rgcn']==36000 and latency_rows['classical_hashes'] and latency_rows['rgcn_hashes']
 out={'status':'PASS_R61_H3_CONFIRMATION_REPLAY' if mismatch==0 and errors==0 and checks else 'FAIL_R61_H3_CONFIRMATION_REPLAY','rgcn_prediction_rows':len(saved),'replayed_rows':len(expected),'prediction_mismatches':mismatch,'classical_prediction_errors':errors,'latency_row_counts':latency_rows,'confirmation_accessed':True}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
