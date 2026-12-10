#!/usr/bin/env python3
"""Independent replay of R63 H3-v2 gate, predictions, aggregates and raw timing."""
import argparse, collections, hashlib, json, random
from pathlib import Path
import numpy as np
import torch
from torch import nn
REL=('contains','precedes','assigned_to','derived_from'); RI={x:i for i,x in enumerate(REL)}
SEEDS=(11,23,37)
class AuditNet(nn.Module):
 def __init__(self):
  super().__init__();self.self1=nn.Parameter(torch.empty(2,16));self.rel1=nn.Parameter(torch.empty(4,2,16));self.self2=nn.Parameter(torch.empty(16,16));self.rel2=nn.Parameter(torch.empty(4,16,16));self.readout=nn.Linear(32,32);self.output=nn.Linear(32,1)
 def layer(self,a,h,w,rw):
  z=h@w
  for k in range(4):z=z+torch.bmm(a[:,k].transpose(1,2),h)@rw[k]
  return torch.relu(z)
 def forward(self,a,h,t,r):
  h=self.layer(a,h,self.self1,self.rel1);h=self.layer(a,h,self.self2,self.rel2);ix=torch.arange(len(t));return self.output(torch.relu(self.readout(torch.cat((h[ix,t],r),1)))).squeeze(1)
def load(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def features(row):
 ix={e:i for i,e in enumerate(sorted(row['entities']))};a=np.zeros((4,14,14),np.float32)
 for f in row['facts']:a[RI[f['relation']],ix[f['source']],ix[f['target']]]=1
 hs=[];ts=[];rs=[]
 for q in row['queries']:
  h=np.zeros((14,2),np.float32);h[ix[q['source']],0]=1;h[ix[q['target']],1]=1;r=np.zeros(16,np.float32);off=0
  for x in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):r[off+RI[x]]=1;off+=4
  r[off+RI[q['predicate']]]=1;hs.append(h);ts.append(ix[q['target']]);rs.append(r)
 return a,hs,ts,rs
def predict_rows(model,rows):
 out=[];model.eval()
 with torch.no_grad():
  for row in rows:
   a,h,t,r=features(row);a=torch.from_numpy(np.repeat(a[None],2,axis=0));h=torch.from_numpy(np.stack(h));t=torch.tensor(t);r=torch.from_numpy(np.stack(r));out.extend((model(a,h,t,r)>=0).numpy().astype(bool).tolist())
 return out
def marker(row):
 adj=collections.defaultdict(set)
 for f in row['facts']:adj[(f['relation'],f['source'])].add(f['target'])
 b1,b2,head=(row['rule'][k] for k in ('body1','body2','head'));reached={(head,s,t) for (rel,s),ms in adj.items() if rel==b1 for m in ms for t in adj.get((b2,m),())}
 return [(q['predicate'],q['source'],q['target']) in reached for q in row['queries']]
def cluster_acc(pred,rows):
 ans=[];j=0
 for r in rows:ans.append(float(np.mean(np.asarray(pred[j:j+2])==np.asarray([q['answer']=='TRUE' for q in r['queries']]))));j+=2
 return np.asarray(ans)
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--confirmation',required=True);p.add_argument('--run',required=True);p.add_argument('--report',required=True);a=p.parse_args();run=Path(a.run);errors=[];torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 train=load(a.train);conf=load(a.confirmation);predrec=load(run/'predictions.jsonl');metrics=json.loads((run/'metrics.json').read_text());runtime=json.loads((run/'runtime_samples.json').read_text());
 cells=collections.defaultdict(list)
 for i,r in enumerate(train):cells[(r['schema_id'],r['path_orientation'])].append(i)
 rng=random.Random(631022);held=set()
 for k in sorted(cells):ids=sorted(cells[k]);rng.shuffle(ids);held.update(ids[:50])
 gate_rows=[r for i,r in enumerate(train) if i in held];gate={};
 for seed in SEEDS:
  m=AuditNet();m.load_state_dict(torch.load(run/f'models/gate_seed{seed}.pt',map_location='cpu',weights_only=True));pred=predict_rows(m,gate_rows);gold=[q['answer']=='TRUE' for r in gate_rows for q in r['queries']];gate[str(seed)]=float(np.mean(np.asarray(pred)==gold))
 if min(gate.values())<.90 or np.mean(list(gate.values()))<.95:errors.append('gate_failure')
 markerpred=[];gold=[];neural={s:[] for s in SEEDS}
 for r in conf:
  markerpred.extend(marker(r));gold.extend([q['answer']=='TRUE' for q in r['queries']])
 for seed in SEEDS:
  m=AuditNet();m.load_state_dict(torch.load(run/f'models/rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));neural[seed]=predict_rows(m,conf)
 if len(predrec)!=len(conf):errors.append('prediction_rows')
 for i,r in enumerate(predrec):
  src=conf[i]
  if r['cluster_id']!=src['cluster_id'] or r['gold_answers']!=[q['answer']=='TRUE' for q in src['queries']]:errors.append(f'record:{i}')
  if r['systems']['M']['answers']!=marker(src):errors.append(f'marker:{i}')
  for s in SEEDS:
   if r['systems']['N'][str(s)]['answers']!=neural[s][2*i:2*i+2]:errors.append(f'neural:{s}:{i}')
 acc={'M':float(np.mean(np.asarray(markerpred)==gold))};
 for s in SEEDS:acc[f'N:{s}']=float(np.mean(np.asarray(neural[s])==gold))
 if any(v!=1 for v in acc.values()):errors.append('not_ceiling_accuracy')
 # Recompute paired cluster accuracy bootstrap exactly.
 mc=cluster_acc(markerpred,conf);nc=np.stack([cluster_acc(neural[s],conf) for s in SEEDS]);deltas=[];brng=np.random.default_rng(631025)
 for _ in range(10000):ix=brng.integers(0,len(conf),len(conf));deltas.append(float(np.mean(mc[ix])-np.mean(nc[:,ix])))
 diff={'mean_delta':float(np.mean(mc)-np.mean(nc)),'ci95_percentile':[float(np.quantile(deltas,.025)),float(np.quantile(deltas,.975))]}
 by=collections.defaultdict(dict)
 for x in runtime:
  by[(x['method'],x['seed'])][x['pass_index']]=np.asarray(x['latencies_seconds'],float)
 if len(runtime)!=28 or any(len(v)!=200 for x in runtime for v in [x['latencies_seconds']]):errors.append('timing_shape')
 ma=np.mean(np.stack(list(by[('M','gold')].values())),axis=0);na=np.mean(np.stack([np.mean(np.stack(list(by[('N',str(s))].values())),axis=0) for s in SEEDS]),axis=0);rat=[];srng=np.random.default_rng(631024)
 for _ in range(10000):ix=srng.integers(0,200,200);rat.append(float(np.median(na[ix])/np.median(ma[ix])))
 speed={'ratio':float(np.median(na)/np.median(ma)),'ci95_percentile':[float(np.quantile(rat,.025)),float(np.quantile(rat,.975))]}
 if abs(speed['ratio']-metrics['speed_ratio_N_over_M']['ratio'])>1e-10:errors.append('speed_summary')
 rssm=max(x['peak_rss_kib'] for x in runtime if x['method']=='M');rssn=max(x['peak_rss_kib'] for x in runtime if x['method']=='N')
 if not (acc['M']==1 and diff['ci95_percentile'][0]>-.01 and speed['ci95_percentile'][0]>2 and rssm<=rssn):errors.append('decision')
 report={'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:30],'gate_query_accuracy':gate,'confirmation_accuracy':acc,'paired_delta':diff,'speed_ratio':speed,'worker_peak_rss_kib':{'M':rssm,'N':rssn},'timing_workers':len(runtime),'rows_replayed':len(conf),'train_sha256':hashlib.sha256(Path(a.train).read_bytes()).hexdigest(),'confirmation_sha256':hashlib.sha256(Path(a.confirmation).read_bytes()).hexdigest()}
 Path(a.report).parent.mkdir(parents=True,exist_ok=True);Path(a.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True));
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
