"""R115: fresh-split alpha comparison for finite DFA table MLPs."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, os, random, resource, time, warnings
from pathlib import Path
import joblib, numpy as np, sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info, threadpool_limits
HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R114=HERE.with_name('r114_table_mlp_optimization_diagnostic.py'); R114_SHA='97c19dbf6900709d393df7ad1a3861660e06ef3bab27e2052701411bea1e57c3'
R110=HERE.with_name('r110_family_generalization.py'); R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
PROTOCOL=ROOT/'research/R115_TABLE_MLP_REGULARIZATION_PREREGISTRATION_20261226.md'
sp=importlib.util.spec_from_file_location('r114_helpers_for_r115',R114); h=importlib.util.module_from_spec(sp); sp.loader.exec_module(h)
r110=h.r110
SEED=1152026; FIT_SEEDS=(17,23,41); TRAIN=4096; DEV=512; DRAWS=10000; BOOT_SEED=115202612
r110.DATASET_SEED=SEED

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def split(catalog):
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(catalog)),TRAIN+DEV); tr=sorted(ids[:TRAIN]); dv=sorted(ids[TRAIN:])
  if all(any(catalog[i][2]==f for i in group) for group in (tr,dv) for f in range(6)): return tr,dv,off
 raise RuntimeError('no family-covered split')
def build(out):
 out=Path(out)
 if out.exists(): raise SystemExit(f'refusing overwrite {out}')
 if sha(R114)!=R114_SHA or sha(R110)!=R110_SHA: raise SystemExit('dependency hash mismatch')
 catalog=r110.build_catalog(); tr,dv,off=split(catalog)
 data={'status':'R115_TRAIN_DEV_ONLY','seed':SEED,'catalog_size':len(catalog),'sample_offset':off,'words':list(r110.WORDS),
  'train':[r110.make_row(i,'train',catalog) for i in tr],'dev':[r110.make_row(i,'dev',catalog) for i in dv],
  'r110_sha256':sha(R110),'r114_helper_sha256':sha(R114),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
 out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,separators=(',',':'))+'\n')
 return {'catalog_size':len(catalog),'sample_offset':off,'train':len(tr),'dev':len(dv),'test':'not generated'}
def ci(delta):
 x=np.asarray(delta,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT_SEED)); vals=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(x),size=(m,len(x))); vals.extend(x[ix].mean(axis=1).tolist())
 return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def fit(seed,alpha,X,Y):
 model=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=alpha,batch_size=128,learning_rate_init=1e-3,max_iter=80,early_stopping=False,tol=1e-5,n_iter_no_change=15,random_state=seed)
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); model.fit(X,Y); sec=time.perf_counter()-t
 return model,sec,[str(w.message) for w in caught]
def timing(model,rows):
 subset=rows[:min(256,len(rows))]
 for row in subset[:20]: model.predict(r110.encode_row(row)[None,:])
 vals=[]
 for _ in range(3):
  for row in subset:
   x=r110.encode_row(row)[None,:]; t=time.perf_counter_ns(); y=model.predict(x)[0]; _=y>=.5; vals.append((time.perf_counter_ns()-t)/1000)
 return {'samples':len(vals),'median_us':float(np.median(vals)),'p95_us':float(np.quantile(vals,.95)),'raw_us':vals}
def run(data_path,out_dir):
 data=json.loads(Path(data_path).read_text()); out=Path(out_dir)
 if out.exists(): raise SystemExit(f'refusing existing output directory {out}')
 if sha(R110)!=R110_SHA or sha(R114)!=R114_SHA or sha(PROTOCOL)!=data.get('protocol_sha256'): raise SystemExit('source/protocol binding mismatch')
 if data.get('status')!='R115_TRAIN_DEV_ONLY' or data.get('runner_sha256')!=sha(HERE): raise SystemExit('stale R115 task data')
 t0=time.perf_counter(); c0=resource.getrusage(resource.RUSAGE_SELF); catalog=r110.build_catalog(); packed=r110.outcome_table(catalog)
 tr,dv=data['train'],data['dev']; Xtr=np.stack([r110.encode_row(x) for x in tr]); Xdv=np.stack([r110.encode_row(x) for x in dv])
 Ytr=h.table_targets(tr,packed[2]); Ydv=h.table_targets(dv,packed[2]); outputs={}; result={'status':'R115_DEV_SCREEN_COMPLETE','registered_commit':os.getenv('R115_REGISTERED_COMMIT','UNSET'),
  'data_sha256':sha(data_path),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'r110_sha256':sha(R110),'r114_helper_sha256':sha(R114),
  'train_n':len(tr),'dev_n':len(dv),'seeds':list(FIT_SEEDS),'alphas':{'low':1e-4,'high':1e-2},'per_seed':{},'fit_seconds':{},
  'environment':{'python':__import__('sys').version,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'platform':__import__('platform').platform(),
  'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()},'target_bytes':int(Ytr.nbytes),'outcome_table_bytes':int(packed[2].nbytes)}
 out.mkdir(parents=True); md=out/'models'; md.mkdir()
 with threadpool_limits(limits=1):
  result['environment']['threadpool_info']=threadpool_info()
  for seed in FIT_SEEDS:
   low,ls,lw=fit(seed,1e-4,Xtr,Ytr); high,hs,hw=fit(seed,1e-2,Xtr,Ytr)
   p={'low_train':low.predict(Xtr),'low_dev':low.predict(Xdv),'high_train':high.predict(Xtr),'high_dev':high.predict(Xdv)}
   for k,v in p.items(): outputs[f'{k}_seed{seed}']=np.asarray(v,dtype=np.float32)
   def metrics(a,y):
    b=a>=.5; truth=y.astype(bool); acc=np.mean(b==truth,axis=1); exact=np.all(b==truth,axis=1)
    return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(exact.sum()),'exact_table_rate':float(exact.mean())},acc
   ml,altr=metrics(p['low_train'],Ytr); mld,aldv=metrics(p['low_dev'],Ydv); mh,ahtr=metrics(p['high_train'],Ytr); mhd,ahdv=metrics(p['high_dev'],Ydv)
   dtr=ahtr-altr; ddv=ahdv-aldv
   result['per_seed'][str(seed)]={'low_alpha':{'train':ml,'dev':mld},'high_alpha':{'train':mh,'dev':mhd},
    'high_minus_low':{'train_mean':float(dtr.mean()),'train_ci95':ci(dtr),'dev_mean':float(ddv.mean()),'dev_ci95':ci(ddv)},
    'n_iter':{'low':int(low.n_iter_),'high':int(high.n_iter_)},'loss':{'low':float(low.loss_),'high':float(high.loss_)},'warnings':{'low':lw,'high':hw},
    'inference_timing_us':{'low':timing(low,dv),'high':timing(high,dv)},'models':{}}
   result['fit_seconds'][str(seed)]={'low':ls,'high':hs}
   for name,model in [('low',low),('high',high)]:
    path=md/f'{name}_{seed}.joblib'; joblib.dump(model,path,compress=0); result['per_seed'][str(seed)]['models'][name]={'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
   u=resource.getrusage(resource.RUSAGE_SELF)
   if u.ru_utime+u.ru_stime-(c0.ru_utime+c0.ru_stime)>1800 or u.ru_maxrss>1024*1024:
    np.savez_compressed(out/'predictions.npz',**outputs); raise SystemExit('resource cap exceeded; completed seeds preserved')
 np.savez_compressed(out/'predictions.npz',**outputs)
 u=resource.getrusage(resource.RUSAGE_SELF); result['cpu_seconds']=(u.ru_utime+u.ru_stime)-(c0.ru_utime+c0.ru_stime); result['peak_rss_kib']=int(u.ru_maxrss); result['wall_seconds']=time.perf_counter()-t0
 devmeans=[x['high_minus_low']['dev_mean'] for x in result['per_seed'].values()]; devcis=[x['high_minus_low']['dev_ci95'] for x in result['per_seed'].values()]; trmeans=[x['high_minus_low']['train_mean'] for x in result['per_seed'].values()]
 if all(m>=.01 and c[0]>0 for m,c in zip(devmeans,devcis)) and all(m>=-.01 for m in trmeans): result['disposition']='SUPPORTS_REGULARIZATION'
 elif all(c[1]<=0 for c in devcis): result['disposition']='NO_MATERIAL_DEV_GAIN'
 else: result['disposition']='UNCERTAIN'
 (out/'dev_results.json').write_text(json.dumps(result,indent=2)+'\n'); return result
def main():
 ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='cmd',required=True); b=sp.add_parser('build-dev'); b.add_argument('--out',required=True); r=sp.add_parser('run-dev'); r.add_argument('--data',required=True); r.add_argument('--out-dir',required=True); a=ap.parse_args()
 print(json.dumps(build(a.out) if a.cmd=='build-dev' else run(a.data,a.out_dir),indent=2))
if __name__=='__main__': main()
