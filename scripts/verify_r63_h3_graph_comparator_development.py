#!/usr/bin/env python3
"""Independent replay of train-only R63 graph-comparator development."""
import argparse,hashlib,json,random
from collections import defaultdict
from pathlib import Path
import numpy as np
import torch
from torch import nn
REL=('contains','precedes','assigned_to','derived_from');RIX={r:i for i,r in enumerate(REL)}
TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
class ReplayRGCN(nn.Module):
    def __init__(self):
        super().__init__()
        self.self1=nn.Parameter(torch.empty(2,16));self.rel1=nn.Parameter(torch.empty(4,2,16))
        self.self2=nn.Parameter(torch.empty(16,16));self.rel2=nn.Parameter(torch.empty(4,16,16))
        self.readout=nn.Linear(32,32);self.output=nn.Linear(32,1)
    def layer(self,adj,h,selfw,relw):
        z=h@selfw
        for r in range(4):z=z+torch.bmm(adj[:,r].transpose(1,2),h)@relw[r]
        return torch.relu(z)
    def forward(self,adj,markers,target,rule_query):
        h=self.layer(adj,markers,self.self1,self.rel1);h=self.layer(adj,h,self.self2,self.rel2)
        ix=torch.arange(h.shape[0]);return self.output(torch.relu(self.readout(torch.cat((h[ix,target],rule_query),1)))).squeeze(1)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def split(rows):
    cells=defaultdict(list)
    for i,r in enumerate(rows):cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(631021);held=set()
    for k in sorted(cells):
        ids=sorted(cells[k]);rng.shuffle(ids);held.update(ids[:50])
    return held
def arrays(rows):
    vals=[]
    for i,row in enumerate(rows):
        ids={e:j for j,e in enumerate(sorted(row['entities']))};a=np.zeros((4,14,14),np.float32)
        for f in row['facts']:a[RIX[f['relation']],ids[f['source']],ids[f['target']]]=1.
        for q in row['queries']:
            h=np.zeros((14,2),np.float32);h[ids[q['source']],0]=1.;h[ids[q['target']],1]=1.
            r=np.zeros(16,np.float32);off=0
            for rel in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):r[off+RIX[rel]]=1.;off+=4
            r[off+RIX[q['predicate']]]=1.
            vals.append((a,h,ids[q['target']],r,q['answer']=='TRUE',i))
    return [torch.from_numpy(np.asarray([x[k] for x in vals])) for k in range(5)]+[np.asarray([x[5] for x in vals])]
def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--run-dir',required=True);p.add_argument('--report',required=True);a=p.parse_args()
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    rows=read(a.train);errors=[]
    if len(rows)!=12000 or sha(a.train)!=TRAIN_SHA:errors.append('train_integrity')
    held=split(rows);d=arrays(rows);ix=np.asarray([i for i,g in enumerate(d[5]) if int(g) in held],np.int64)
    ix_t=torch.as_tensor(ix);gold=d[4][ix_t].numpy().astype(bool)
    split_file=json.loads((Path(a.run_dir)/'development_split.json').read_text())
    if set(split_file.get('heldout_rows',[]))!=held:errors.append('split_membership')
    expected_cells=defaultdict(int)
    for i in held:expected_cells[f"{rows[i]['schema_id']}|{rows[i]['path_orientation']}"]+=1
    if split_file.get('cell_counts')!=dict(expected_cells) or len(expected_cells)!=48 or any(n!=50 for n in expected_cells.values()):errors.append('split_factorial')
    predrows=read(Path(a.run_dir)/'predictions.jsonl')
    expected_rows=[i for i in range(len(rows)) if i in held]
    if len(predrows)!=len(expected_rows):errors.append('prediction_row_count')
    per={};pred_by_seed={}
    for seed in ('11','23','37'):
        model=ReplayRGCN();model.load_state_dict(torch.load(Path(a.run_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval()
        with torch.no_grad():pred=(model(d[0][ix_t],d[1][ix_t],d[2][ix_t],d[3][ix_t])>=0).numpy()
        pred_by_seed[seed]=pred
        cluster_values=[float(np.mean(pred[j:j+2]==gold[j:j+2])) for j in range(0,len(pred),2)]
        per[seed]={'query_accuracy':float(np.mean(pred==gold)),
            'cluster_accuracy_mean':float(np.mean(cluster_values)),
            'cluster_accuracy_min':float(np.min(cluster_values))}
        off=0
        for ri,row_i in enumerate(expected_rows):
            rec=predrows[ri]
            if rec.get('cluster_id')!=rows[row_i]['cluster_id']:errors.append(f'order:{ri}')
            expected=pred[off:off+2].tolist();off+=2
            stored=rec.get('systems',{}).get(seed,{}).get('answers')
            if stored!=expected:errors.append(f'prediction:{seed}:{ri}')
    mean=float(np.mean([v['query_accuracy'] for v in per.values()]));minimum=min(v['query_accuracy'] for v in per.values())
    adequate=mean>=.95 and minimum>=.90
    m=json.loads((Path(a.run_dir)/'metrics.json').read_text())
    if m['adequacy_gate']['pass']!=adequate or m['status']!=('DEVELOPMENT_ONLY_ADEQUACY_PASS' if adequate else 'DEVELOPMENT_ONLY_ADEQUACY_FAIL'):errors.append('gate_status')
    for s in per:
        if not np.isclose(per[s]['query_accuracy'],m['adequacy_gate']['per_seed'][s]['query_accuracy'],rtol=0,atol=1e-9):errors.append(f'metric:{s}:query_accuracy')
        for key in ('cluster_accuracy_mean','cluster_accuracy_min'):
            if not np.isclose(per[s][key],m['adequacy_gate']['cluster_summary'][s][key],rtol=0,atol=1e-9):errors.append(f'metric:{s}:{key}')
    report={'status':'PASS_INDEPENDENT_REPLAY' if not errors else 'FAIL_INDEPENDENT_REPLAY','errors':len(errors),'first_errors':errors[:40],
        'development_only':True,'adequacy_pass':adequate,'mean_query_accuracy':mean,'per_seed':per,
        'heldout_clusters':len(held),'confirmation_accessed':False,'train_sha256':sha(a.train)}
    Path(a.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':report['status'],'errors':report['errors'],'adequacy_pass':adequate,'mean':mean,'per_seed':per},sort_keys=True))
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
