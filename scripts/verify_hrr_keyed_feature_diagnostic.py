#!/usr/bin/env python3
"""Independent replay audit for the validation-only R4b diagnostic."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
from joblib import load
from sklearn.linear_model import LogisticRegression
from scipy.sparse import csr_matrix

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.hrr_memory.hrr_assoc import sparse_rows

def read(p): return [json.loads(x) for x in Path(p).read_text().splitlines()]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--result',type=Path,required=True);ap.add_argument('--input',type=Path,default=ROOT/'results/hrr_assoc_memory_20261204/working');ap.add_argument('--mlp',type=Path,default=ROOT/'results/hrr_assoc_validation_tuning_20261204/mlp_hidden1024_seed11.joblib');a=ap.parse_args()
 assert not (a.input/'test.jsonl').exists(), 'unexpected test file in source archive'
 train=read(a.input/'train.jsonl'); val=read(a.input/'validation.jsonl')
 def construct(rows):
  ptr=[0];indices=[];labels=[];meta=[]
  for ei,ep in enumerate(rows):
   facts={(int(s),int(r)):int(o) for s,r,o in ep['facts']}
   assert len(facts)==ep['n_facts']
   for qi,(s,r,y) in enumerate(ep['queries']):
    obj=facts[(int(s),int(r))];indices.append(obj);labels.append(int(y));ptr.append(len(indices));meta.append((ei,qi,ep['n_facts']))
  x=csr_matrix((np.ones(len(indices),dtype=np.float32),np.asarray(indices,dtype=np.int32),np.asarray(ptr,dtype=np.int32)),shape=(len(labels),16))
  return x,np.asarray(labels,dtype=np.int64),meta
 tx,ty,_=construct(train);vx,vy,meta=construct(val)
 clf=LogisticRegression(C=1.,solver='lbfgs',max_iter=1000,random_state=11).fit(tx,ty)
 kp=clf.predict(vx).astype(np.int64)
 mlp=load(a.mlp);mx,_,_=sparse_rows(val);mp=mlp.predict(mx).astype(np.int64)
 dp=[]
 for ep in val:
  factmap={(s,r):o for s,r,o in ep['facts']}
  dp.extend(factmap[(s,r)] for s,r,_ in ep['queries'])
 dp=np.asarray(dp,dtype=np.int64)
 raw=read(a.result/'predictions.jsonl'); assert len(raw)==len(vy)==19000
 for i,row in enumerate(raw):
  expected={'row':i,'episode':meta[i][0],'query':meta[i][1],'n_facts':meta[i][2],'gold':int(vy[i]),'dictionary':int(dp[i]),'keyed_linear':int(kp[i]),'MLP1024':int(mp[i])}
  assert row==expected,(i,row,expected)
 summary=json.loads((a.result/'summary.json').read_text())
 assert summary['validation_queries']==len(raw) and summary['mechanics_gate']['dictionary_key_match_all_queries']
 assert set(summary['timing'])=={'dictionary','keyed_linear','MLP1024'}
 assert all(len(v['all_times_ns'])==v['repetitions']==9 for v in summary['timing'].values())
 assert summary['train_sha256']==sha(a.input/'train.jsonl') and summary['validation_sha256']==sha(a.input/'validation.jsonl')
 print(json.dumps({'audit':'PASS','prediction_rows_replayed':len(raw),'feature_identity_train':bool(np.array_equal(tx.indices,ty)),'feature_identity_validation':bool(np.array_equal(vx.indices,vy)),'dictionary_exact_match':bool(np.array_equal(dp,vy)),'timing_methods':sorted(summary['timing'])},indent=2))
if __name__=='__main__':main()
