#!/usr/bin/env python3
"""R4b validation-only keyed-feature/readout diagnostic; never touches test data."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
import numpy as np,scipy,sklearn
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from joblib import load
from experiments.hrr_memory.hrr_assoc import sparse_rows,dict_episode,cpu_model
threadpool_limits(limits=1)
E=16;R=4

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return [json.loads(s) for s in Path(path).read_text().splitlines()]
def keyed_features(episodes):
 indptr=[0];indices=[];labels=[];meta=[]
 for ei,ep in enumerate(episodes):
  index={(int(s),int(r)):int(o) for s,r,o in ep['facts']}
  if len(index)!=ep['n_facts']:raise ValueError('duplicate key in episode')
  for qi,(s,r,_answer) in enumerate(ep['queries']):
   key=(int(s),int(r))
   if key not in index:raise ValueError('query key absent from stored facts')
   indices.append(index[key]);indptr.append(len(indices));labels.append(int(_answer));meta.append((ei,qi,int(ep['n_facts'])))
 x=csr_matrix((np.ones(len(indices),dtype=np.float32),np.asarray(indices,dtype=np.int32),np.asarray(indptr,dtype=np.int32)),shape=(len(labels),E))
 return x,np.asarray(labels,dtype=np.int64),meta

def summarize(pred,truth,meta):
 out={}
 for n in (1,2,4,8,16,32):
  ix=[i for i,m in enumerate(meta) if m[2]==n]
  out[str(n)]={'n_queries':len(ix),'accuracy':float(np.mean(pred[ix]==truth[ix])) if ix else None}
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,default=ROOT/'results/hrr_assoc_memory_20261204/working');ap.add_argument('--mlp',type=Path,default=ROOT/'results/hrr_assoc_validation_tuning_20261204/mlp_hidden1024_seed11.joblib');ap.add_argument('--out',type=Path,required=True);ap.add_argument('--repeats',type=int,default=5);args=ap.parse_args()
 if (args.input/'test.jsonl').exists():raise RuntimeError('refusing: test.jsonl exists in archived source')
 if args.out.exists() and any(args.out.iterdir()):raise FileExistsError(args.out)
 train_p=args.input/'train.jsonl';val_p=args.input/'validation.jsonl';train=read(train_p);val=read(val_p)
 tx,ty,tmeta=keyed_features(train);vx,vy,vmeta=keyed_features(val)
 assert np.all(np.diff(tx.indptr)==1) and np.all(np.diff(vx.indptr)==1)
 assert np.array_equal(tx.indices,ty) and np.array_equal(vx.indices,vy)
 clf=LogisticRegression(C=1.0,solver='lbfgs',max_iter=1000,random_state=11,multi_class='auto')
 t=time.perf_counter();clf.fit(tx,ty);fit_s=time.perf_counter()-t
 # Load the already-viewed tuned MLP; do not refit or select any hyperparameters.
 mlp=load(args.mlp)
 def keyed_predict():
  x,_,_=keyed_features(val);return clf.predict(x).astype(np.int64)
 def mlp_predict():
  x,_,_=sparse_rows(val);return mlp.predict(x).astype(np.int64)
 # Verify query count/order in the direct reference, then generate per-query predictions.
 drows=[]
 for ep in val:
  mem={(s,r):o for s,r,o in ep['facts']}
  for s,r,_ in ep['queries']:drows.append(mem[(s,r)])
 dp=np.asarray(drows,dtype=np.int64);kp=keyed_predict();mp=mlp_predict()
 assert len(dp)==len(vy)==len(kp)==len(mp)
 acc={name:summarize(pred,vy,vmeta) for name,pred in [('dictionary',dp),('keyed_linear',kp),('MLP1024',mp)]}
 timings={}
 for name,fn in [('dictionary',lambda:np.asarray([o for ep in val for o in dict_episode(ep)],dtype=np.int64)),('keyed_linear',keyed_predict),('MLP1024',mlp_predict)]:
  samples=[]
  for _ in range(args.repeats):
   t=time.perf_counter_ns();p=fn();samples.append(time.perf_counter_ns()-t)
   assert len(p)==len(vy)
 timings[name]={'repetitions':args.repeats,'median_full_feature_build_and_predict_ns':statistics.median(samples),'all_times_ns':samples}
 args.out.mkdir(parents=True,exist_ok=True)
 with (args.out/'predictions.jsonl').open('w') as f:
  for i,(y,d,k,m,meta) in enumerate(zip(vy,dp,kp,mp,vmeta)):f.write(json.dumps({'row':i,'episode':meta[0],'query':meta[1],'n_facts':meta[2],'gold':int(y),'dictionary':int(d),'keyed_linear':int(k),'MLP1024':int(m)},separators=(',',':'))+'\n')
 summary={'status':'VALIDATION_ONLY_EXPLORATORY_DIAGNOSTIC','confirmatory':False,'test_read_or_generated':False,'primary_n_facts':16,'train_episodes':len(train),'validation_episodes':len(val),'train_queries':len(ty),'validation_queries':len(vy),'train_sha256':sha(train_p),'validation_sha256':sha(val_p),'original_mlp_sha256':sha(args.mlp),'keyed_feature_definition':'for each query key (subject,relation), one active object coordinate for the stored fact with exactly matching key; query answer field is ignored by feature builder','mechanics_gate':{'one_active_feature_per_query':bool(np.all(np.diff(vx.indptr)==1)),'feature_label_identity_train':bool(np.array_equal(tx.indices,ty)),'feature_label_identity_validation':bool(np.array_equal(vx.indices,vy)),'dictionary_key_match_all_queries':bool(np.array_equal(dp,vy))},'accuracy_by_fact_count':acc,'timing':timings,'fit_time_s':fit_s,'keyed_model_parameter_bytes':int(clf.coef_.nbytes+clf.intercept_.nbytes),'MLP_parameter_bytes':int(sum(a.nbytes for a in (*mlp.coefs_,*mlp.intercepts_))),'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'platform':platform.platform(),'cpu':cpu_model(),'threads':1}}
 summary['status']='PASS_MECHANICS_VALIDATION_ADEQUATE' if summary['mechanics_gate']['one_active_feature_per_query'] and summary['mechanics_gate']['feature_label_identity_validation'] and acc['keyed_linear']['16']['accuracy']>=.95 else 'FAIL_OR_INADEQUATE'
 (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 files=[]
 for p in sorted(args.out.rglob('*')):
  if p.is_file() and p.name!='SHA256SUMS':files.append(f"{sha(p)}  {p.relative_to(args.out)}")
 (args.out/'SHA256SUMS').write_text('\n'.join(files)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
