#!/usr/bin/env python3
"""Train-only R63 graph-aware comparator development; never reads confirmation."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,resource,sys,time
from collections import defaultdict
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import numpy as np
import torch
from torch import nn

REL=('contains','precedes','assigned_to','derived_from');RIX={r:i for i,r in enumerate(REL)}
SEEDS=(11,23,37);TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'

class TinyRGCN(nn.Module):
    def __init__(self):
        super().__init__()
        self.self1=nn.Parameter(torch.empty(2,16));self.rel1=nn.Parameter(torch.empty(4,2,16))
        self.self2=nn.Parameter(torch.empty(16,16));self.rel2=nn.Parameter(torch.empty(4,16,16))
        self.readout=nn.Linear(32,32);self.output=nn.Linear(32,1)
        for p in self.parameters():nn.init.xavier_uniform_(p) if p.ndim>1 else nn.init.zeros_(p)
    def layer(self,adj,h,selfw,relw):
        z=h@selfw
        for r in range(4):z=z+torch.bmm(adj[:,r].transpose(1,2),h)@relw[r]
        return torch.relu(z)
    def forward(self,adj,markers,target,rule_query):
        h=self.layer(adj,markers,self.self1,self.rel1)
        h=self.layer(adj,h,self.self2,self.rel2)
        rows=torch.arange(h.shape[0],device=h.device)
        z=torch.cat((h[rows,target],rule_query),dim=1)
        return self.output(torch.relu(self.readout(z))).squeeze(1)

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_jsonl(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def sample(row,q,row_i):
    entities=sorted(row['entities']);ix={e:i for i,e in enumerate(entities)}
    a=np.zeros((4,14,14),np.float32)
    for f in row['facts']:a[RIX[f['relation']],ix[f['source']],ix[f['target']]]=1.
    markers=np.zeros((14,2),np.float32);markers[ix[q['source']],0]=1.;markers[ix[q['target']],1]=1.
    rq=np.zeros(16,np.float32);off=0
    for rel in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):
        rq[off+RIX[rel]]=1.;off+=4
    rq[off+RIX[q['predicate']]]=1.
    return a,markers,ix[q['target']],rq,q['answer']=='TRUE',row_i
def make_data(rows):
    vals=[sample(row,q,i) for i,row in enumerate(rows) for q in row['queries']]
    return (np.asarray([x[0] for x in vals],np.float32),np.asarray([x[1] for x in vals],np.float32),
        np.asarray([x[2] for x in vals],np.int64),np.asarray([x[3] for x in vals],np.float32),
        np.asarray([x[4] for x in vals],np.float32),np.asarray([x[5] for x in vals],np.int64))
def holdout_rows(rows):
    cells=defaultdict(list)
    for i,r in enumerate(rows):cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(631021);held=set()
    for key in sorted(cells):
        ix=sorted(cells[key]);rng.shuffle(ix);held.update(ix[:50])
    return held
def run_fit(model,data,indices,seed):
    adj,markers,target,rq,y,_=data;order=np.asarray(indices,np.int64);opt=torch.optim.Adam(model.parameters(),lr=.005,weight_decay=0.);lossfn=nn.BCEWithLogitsLoss()
    rng=np.random.default_rng(seed);start=time.perf_counter()
    model.train()
    for _ in range(100):
        perm=rng.permutation(order)
        for begin in range(0,len(perm),256):
            ix=torch.as_tensor(perm[begin:begin+256],dtype=torch.long)
            opt.zero_grad(set_to_none=True);logit=model(adj[ix],markers[ix],target[ix],rq[ix]);loss=lossfn(logit,y[ix]);loss.backward();opt.step()
    return time.perf_counter()-start
def predict(model,data,indices):
    adj,markers,target,rq,y,_=data;ix=torch.as_tensor(indices,dtype=torch.long);model.eval()
    with torch.no_grad():p=(model(adj[ix],markers[ix],target[ix],rq[ix])>=0).cpu().numpy()
    return p,y[ix].cpu().numpy()
def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--output-dir',required=True);a=p.parse_args()
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    train_path=Path(a.train);out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    for name in ('metrics.json','predictions.jsonl','development_split.json','metadata.json'):
        if (out/name).exists():raise FileExistsError(out/name)
    if digest(train_path)!=TRAIN_SHA:raise RuntimeError('registered train hash mismatch')
    rows=read_jsonl(train_path)
    if len(rows)!=12000:raise RuntimeError('train row count mismatch')
    arrays=make_data(rows);held=holdout_rows(rows)
    fit_ix=np.asarray([i for i,row_i in enumerate(arrays[5]) if int(row_i) not in held],np.int64)
    held_ix=np.asarray([i for i,row_i in enumerate(arrays[5]) if int(row_i) in held],np.int64)
    data=tuple(torch.from_numpy(x) if i<5 else x for i,x in enumerate(arrays))
    model_dir=out/'models';model_dir.mkdir(parents=True,exist_ok=True)
    results={};fit_times={};predictions={};artifacts=[]
    for seed in SEEDS:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
        model=TinyRGCN();fit_times[str(seed)]=run_fit(model,data,fit_ix,seed)
        pred,gold=predict(model,data,held_ix)
        results[str(seed)]={'query_accuracy':float(np.mean(pred==gold))}
        predictions[str(seed)]=pred
        model_path=model_dir/f'rgcn_seed{seed}.pt';torch.save(model.state_dict(),model_path)
        artifacts.append({'path':str(model_path.relative_to(out)),'bytes':model_path.stat().st_size,'sha256':digest(model_path),'parameters':sum(p.numel() for p in model.parameters())})
    clean=[]
    for i in sorted(held):
        row=rows[i];rec={'cluster_id':row['cluster_id'],'gold_answers':[q['answer']=='TRUE' for q in row['queries']],'systems':{}}
        for seed in SEEDS:
            pp=predictions[str(seed)]
            rec['systems'][str(seed)]={'answers':[bool(pp[np.searchsorted(held_ix,2*i+j)]) for j in range(2)]}
        clean.append(rec)
    with (out/'predictions.jsonl').open('x') as f:
        for rec in clean:f.write(json.dumps(rec,sort_keys=True)+'\n')
    cluster_results={}
    for seed in map(str,SEEDS):
        vals=[float(np.mean([a==b for a,b in zip(rec['systems'][seed]['answers'],rec['gold_answers'])])) for rec in clean]
        cluster_results[seed]={'cluster_accuracy_mean':float(np.mean(vals)),'cluster_accuracy_min':float(np.min(vals))}
    mean=float(np.mean([results[str(s)]['query_accuracy'] for s in SEEDS]));min_seed=min(v['query_accuracy'] for v in results.values())
    adequate=mean>=.95 and min_seed>=.90
    cell_counts=defaultdict(int)
    for i in held:cell_counts[f"{rows[i]['schema_id']}|{rows[i]['path_orientation']}"]+=1
    split_report={'seed':631021,'heldout_rows':sorted(held),'fit_rows':[i for i in range(len(rows)) if i not in held],
        'heldout_clusters':len(held),'cell_counts':dict(cell_counts),'expected_per_cell':50,'cells':48}
    (out/'development_split.json').write_text(json.dumps(split_report,indent=2,sort_keys=True)+'\n')
    metrics={'status':'DEVELOPMENT_ONLY_ADEQUACY_PASS' if adequate else 'DEVELOPMENT_ONLY_ADEQUACY_FAIL',
        'adequacy_gate':{'pass':adequate,'mean_query_accuracy':mean,'min_seed_query_accuracy':float(min_seed),
            'per_seed':results,'cluster_summary':cluster_results},
        'fit_seconds':fit_times,'seeds':list(SEEDS),'epochs':100,'heldout_clusters':len(held),
        'heldout_queries':len(held_ix),'artifacts':artifacts,
        'H3_decision':'NOT_RUN_DEVELOPMENT_ONLY'}
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
    meta={'train_sha256':digest(train_path),'runner_sha256':digest(Path(__file__)),
        'python':sys.version,'platform':platform.platform(),'torch':torch.__version__,
        'numpy':np.__version__,'cpu_count':os.cpu_count(),'cpu_model':platform.processor() or 'NOT_AVAILABLE',
        'torch_threads':torch.get_num_threads(),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (out/'metadata.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':metrics['status'],'per_seed':results,'fit_seconds':fit_times},sort_keys=True))
if __name__=='__main__':main()
