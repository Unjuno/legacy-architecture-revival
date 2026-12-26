"""R116: vary distinct table tasks at a matched minibatch update/presentation budget."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,random,resource,time,warnings
from pathlib import Path
import joblib,numpy as np,sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info,threadpool_limits
HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R114=HERE.with_name('r114_table_mlp_optimization_diagnostic.py'); R114_SHA='97c19dbf6900709d393df7ad1a3861660e06ef3bab27e2052701411bea1e57c3'
R110=HERE.with_name('r110_family_generalization.py'); R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
PROTOCOL=ROOT/'research/R116_DFA_TABLE_DATA_DIVERSITY_PREREGISTRATION_20261226.md'
sp=importlib.util.spec_from_file_location('r114_helpers_for_r116',R114); h=importlib.util.module_from_spec(sp); sp.loader.exec_module(h); r110=h.r110
SEED=1162026; SEEDS=(17,23,41); SIZES=(2048,4096,8192); CAPS={2048:320,4096:160,8192:80}; DEV=512; DRAWS=10000; BOOT=116202612
r110.DATASET_SEED=SEED
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def choose(catalog):
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(catalog)),8192+DEV); train=ids[:8192]; dev=sorted(ids[8192:])
  if all(any(catalog[i][2]==f for i in group) for group in (train[:2048],train[:4096],train,dev) for f in range(6)):
   return train,dev,off
 raise RuntimeError('no nested prefix/family-covered split')
def build(out):
 out=Path(out)
 if out.exists(): raise SystemExit(f'refusing overwrite {out}')
 if sha(R110)!=R110_SHA or sha(R114)!=R114_SHA: raise SystemExit('dependency hash mismatch')
 c=r110.build_catalog(); ids,dv,off=choose(c)
 data={'status':'R116_TRAIN_DEV_ONLY','seed':SEED,'catalog_size':len(c),'sample_offset':off,'words':list(r110.WORDS),
  'train':[r110.make_row(i,'train',c) for i in ids],'dev':[r110.make_row(i,'dev',c) for i in dv],
  'r110_sha256':sha(R110),'r114_helper_sha256':sha(R114),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
 out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,separators=(',',':'))+'\n')
 return {'catalog_size':len(c),'sample_offset':off,'train_max':len(ids),'dev':len(dv),'nested_train_sizes':SIZES,'test':'not generated'}
def ci(x):
 a=np.asarray(x,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); vals=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(a),size=(m,len(a))); vals.extend(a[ix].mean(axis=1).tolist())
 return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def fit(seed,n,X,Y):
 cap=CAPS[n]; model=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=1e-4,batch_size=128,
   learning_rate_init=1e-3,max_iter=cap,early_stopping=False,tol=0,n_iter_no_change=cap+1,random_state=seed)
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); model.fit(X,Y); sec=time.perf_counter()-t
 return model,sec,[str(w.message) for w in caught]
def mainrun(data_path,out_dir):
 data=json.loads(Path(data_path).read_text()); out=Path(out_dir)
 if out.exists(): raise SystemExit(f'refusing existing output directory {out}')
 if sha(PROTOCOL)!=data.get('protocol_sha256') or sha(HERE)!=data.get('runner_sha256') or sha(R110)!=R110_SHA or sha(R114)!=R114_SHA: raise SystemExit('source/protocol binding mismatch')
 if data.get('status')!='R116_TRAIN_DEV_ONLY': raise SystemExit('wrong R116 data stage')
 t0=time.perf_counter(); c0=resource.getrusage(resource.RUSAGE_SELF); catalog=r110.build_catalog(); packed=r110.outcome_table(catalog); tr,dev=data['train'],data['dev']
 allX=np.stack([r110.encode_row(x) for x in tr]); Xd=np.stack([r110.encode_row(x) for x in dev]); Yall=h.table_targets(tr,packed[2]); Yd=h.table_targets(dev,packed[2])
 out.mkdir(parents=True); md=out/'models'; md.mkdir(); arrays={}; result={'status':'R116_DEV_SCREEN_COMPLETE','registered_commit':os.getenv('R116_REGISTERED_COMMIT','UNSET'),
  'data_sha256':sha(data_path),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'r110_sha256':sha(R110),'r114_helper_sha256':sha(R114),
  'train_max':len(tr),'dev_n':len(dev),'sizes':list(SIZES),'caps':{str(k):v for k,v in CAPS.items()},'target_presentations_per_fit':655360,
  'minibatch_updates_per_fit':5120,'per_seed':{},'fit_seconds':{},'environment':{'python':__import__('sys').version,'numpy':np.__version__,'scikit_learn':sklearn.__version__,
  'platform':__import__('platform').platform(),'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()},'outcome_table_bytes':int(packed[2].nbytes)}
 with threadpool_limits(limits=1):
  result['environment']['threadpool_info']=threadpool_info()
  for seed in SEEDS:
   result['per_seed'][str(seed)]={}; result['fit_seconds'][str(seed)]={}; accs={}
   for n in SIZES:
    model,sec,warn=fit(seed,n,allX[:n],Yall[:n]); pt=model.predict(allX[:n]); pd=model.predict(Xd)
    arrays[f'train_n{n}_seed{seed}']=np.asarray(pt,dtype=np.float32); arrays[f'dev_n{n}_seed{seed}']=np.asarray(pd,dtype=np.float32)
    def measure(raw,y):
     b=raw>=.5; truth=y.astype(bool); acc=np.mean(b==truth,axis=1); ex=np.all(b==truth,axis=1)
     return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(ex.sum()),'exact_table_rate':float(ex.mean())},acc
    mt,at=measure(pt,Yall[:n]); mdv,ad=measure(pd,Yd); accs[n]=ad
    model_path=md/f'n{n}_{seed}.joblib'; joblib.dump(model,model_path,compress=0)
    result['per_seed'][str(seed)][str(n)]={'train':mt,'dev':mdv,'n_iter':int(model.n_iter_),'loss':float(model.loss_),
      'fit_seconds':sec,'warnings':warn,'model':{'path':str(model_path),'sha256':sha(model_path),'bytes':model_path.stat().st_size}}
    result['fit_seconds'][str(seed)][str(n)]=sec
   contrasts={}
   for left,right in ((8192,2048),(8192,4096),(4096,2048)):
    delta=accs[left]-accs[right]; contrasts[f'{left}_minus_{right}']={'mean':float(delta.mean()),'ci95':ci(delta)}
   result['per_seed'][str(seed)]['contrasts']=contrasts
   current=resource.getrusage(resource.RUSAGE_SELF)
   if current.ru_utime+current.ru_stime-(c0.ru_utime+c0.ru_stime)>1800 or current.ru_maxrss>1024*1024:
    np.savez_compressed(out/'predictions.npz',**arrays); raise SystemExit('resource cap exceeded; partial outputs preserved')
 np.savez_compressed(out/'predictions.npz',**arrays)
 u=resource.getrusage(resource.RUSAGE_SELF); result['cpu_seconds']=(u.ru_utime+u.ru_stime)-(c0.ru_utime+c0.ru_stime); result['peak_rss_kib']=int(u.ru_maxrss); result['wall_seconds']=time.perf_counter()-t0
 supported=True; no_gain=True; cost_ok=True
 for seed in SEEDS:
  s=result['per_seed'][str(seed)]; d1=s['contrasts']['8192_minus_2048']; d2=s['contrasts']['8192_minus_4096']
  supported &= d1['mean']>=.01 and d1['ci95'][0]>0 and d2['mean']>=0
  no_gain &= d1['ci95'][1]<=0
  cost_ok &= abs(result['fit_seconds'][str(seed)]['8192']/result['fit_seconds'][str(seed)]['2048']-1)<=.2
  supported &= all(s[str(n)]['n_iter']==CAPS[n] for n in SIZES)
 result['disposition']='SUPPORTS_DATA_DIVERSITY' if supported and cost_ok else ('NO_MATERIAL_DATA_DIVERSITY_GAIN' if no_gain else 'UNCERTAIN')
 result['cost_ratio_8192_vs_2048_within_20pct']=bool(cost_ok)
 (out/'dev_results.json').write_text(json.dumps(result,indent=2)+'\n'); return result
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); b=sub.add_parser('build-dev'); b.add_argument('--out',required=True); r=sub.add_parser('run-dev'); r.add_argument('--data',required=True); r.add_argument('--out-dir',required=True); a=ap.parse_args()
 print(json.dumps(build(a.out) if a.cmd=='build-dev' else mainrun(a.data,a.out_dir),indent=2))
if __name__=='__main__': main()
