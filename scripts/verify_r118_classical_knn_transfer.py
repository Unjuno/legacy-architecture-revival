#!/usr/bin/env python3
"""Independent R118 audit; does not import the R118 runner."""
import argparse,hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
import joblib
ROOT=Path(__file__).resolve().parents[1]; R110=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py'; R113=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py'; PRO=ROOT/'research/R118_DFA_CLASSICAL_KNN_TRANSFER_PREREGISTRATION_20261226.md'
R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'; R113_SHA='5f48f7c1107a6a6ab5f7c09f5c6ec26fe2983b2c021036e2271ea7d91bdfb1cf'; BOOT=118202612; DRAWS=10000
sp=importlib.util.spec_from_file_location('r110_independent_r118',R110); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ci(d):
 a=np.asarray(d,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); vals=np.empty(DRAWS)
 for i in range(DRAWS): vals[i]=a[rng.integers(0,len(a),size=len(a))].mean()
 return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def rank(ids,p,mask,table):
 y=table[np.asarray(ids,dtype=np.int32)][:,mask].astype(np.float32); q=np.clip(p[mask],1e-6,1-1e-6)
 sc=-(y*np.log(q)[None,:]+(1-y)*np.log1p(-q)[None,:]).sum(axis=1); j=int(np.argmin(sc)); return ids[j],float(sc[j])
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--results',required=True); ap.add_argument('--predictions',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
 assert sha(R110)==R110_SHA and sha(R113)==R113_SHA
 data=json.loads(Path(a.data).read_text()); res=json.loads(Path(a.results).read_text()); pred=np.load(a.predictions)
 assert data['status']=='R118_TRAIN_DEV_ONLY' and data['r110_sha256']==R110_SHA and data['r113_sha256']==R113_SHA
 assert data['runner_sha256']==res['runner_sha256'] and data['protocol_sha256']==sha(PRO)==res['protocol_sha256']
 assert sha(a.data)==res['data_sha256']
 cat=m.build_catalog(); assert len(cat)==56014 and len(data['train'])==8192 and len(data['dev'])==512
 train_ids=[r['catalog_index'] for r in data['train']]; dev_ids=[r['catalog_index'] for r in data['dev']]
 assert len(set(train_ids+dev_ids))==8704
 packed=m.outcome_table(cat); table=packed[2]; train_y=table[np.asarray(train_ids,dtype=np.int32)].astype(np.float32)
 sigs=[frozenset((int(q),int(y)) for q,y in r['observations']) for r in data['train']]
 all_checks=0
 for seed in ('17','23','41'):
  rec=res['per_seed'][seed]; routes=rec['routes']; tab=table[np.asarray(dev_ids,dtype=np.int32)]
  for n in (2048,8192):
   x=pred[f'dev_mlp_n{n}_seed{seed}']; assert x.shape==(512,511)
   model_path=Path(a.results).parent/'models'/f'mlp_n{n}_seed{seed}.joblib'
   assert model_path.is_file() and model_path.stat().st_size==rec['models'][str(n)]['bytes']
   assert sha(model_path)==rec['models'][str(n)]['sha256']
   model=joblib.load(model_path); x_replay=model.predict(np.stack([m.encode_row(r) for r in data['dev']]))
   assert np.allclose(x_replay,x,rtol=0,atol=1e-6)
   acc=float(np.mean(np.mean((x>=.5)==tab.astype(bool),axis=1)))
   assert abs(acc-rec['table'][str(n)]['dev_mean_bit_accuracy'])<1e-12
   kp=pred[f'dev_knn_n{n}']; assert kp.shape==(512,511)
   for j,row in enumerate(data['dev']):
    sig=frozenset((int(q),int(y)) for q,y in row['observations'])
    inds=sorted(range(n),key=lambda i:(len(sig ^ sigs[i]),int(train_ids[i])))[:8]
    p=np.clip(train_y[np.asarray(inds)].mean(axis=0,dtype=np.float32),1e-6,1-1e-6)
    assert np.allclose(p,kp[j],rtol=0,atol=1e-7)
    ids=list(m.candidate_indices(m.consistent_bits(row,packed[3],packed[4])))
    assert len(ids)==routes['KNN_high'][j]['candidate_count']
    mask=np.ones(511,dtype=bool); mask[[int(q) for q,_ in row['observations']]]=False
    truth=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
    for arm,prob in [('MLP_low',pred[f'dev_mlp_n2048_seed{seed}'][j]),('MLP_high',pred[f'dev_mlp_n8192_seed{seed}'][j]),('KNN_low',pred['dev_knn_n2048'][j]),('KNN_high',pred['dev_knn_n8192'][j])]:
     chosen,score=rank(ids,prob,mask,table); saved=routes[arm][j]
     assert chosen==saved['chosen_index'] and abs(score-saved['score'])<1e-5
     assert bool(m.equivalent(cat[chosen][:2],truth))==saved['equivalent']
     assert saved['target_in_candidates']==any(cat[i][:2]==truth for i in ids)
    assert routes['A'][j]['chosen_index']==ids[0]
    all_checks+=1
  for x,y,name in [('MLP_high','KNN_high','MLP_high_minus_KNN_high'),('MLP_low','KNN_low','MLP_low_minus_KNN_low'),('MLP_high','A','MLP_high_minus_A'),('KNN_high','A','KNN_high_minus_A')]:
   d=[int(q['equivalent'])-int(r['equivalent']) for q,r in zip(routes[x],routes[y])]
   assert abs(np.mean(d)-rec['contrast'][name]['mean'])<1e-12 and np.allclose(ci(d),rec['contrast'][name]['ci95'],rtol=0,atol=1e-12)
 status='PASS_R118_DATA_AND_OUTPUT_AUDIT'
 report={'status':status,'grammar_size':len(cat),'train_n':len(data['train']),'dev_n':len(data['dev']),'route_rows_rechecked':all_checks,'test_rows_generated':False,'data_sha256':sha(a.data),'results_sha256':sha(a.results),'predictions_sha256':sha(a.predictions),'runner_sha256':res['runner_sha256'],'protocol_sha256':sha(PRO)}
 Path(a.out).write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
