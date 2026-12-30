"""R117: replicate matched-budget table data diversity and measure transfer to DFA candidates."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,random,resource,time,warnings
from pathlib import Path
import joblib,numpy as np,sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info,threadpool_limits
HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R116=HERE.with_name('r116_table_data_diversity.py'); R116_SHA='c6d1f07957f76c32c731457a3d3b6c2fda5a3081b1e800843f26f0a34fd30681'
R110=HERE.with_name('r110_family_generalization.py'); R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
PROTOCOL=ROOT/'research/R117_DFA_DATA_DIVERSITY_TRANSFER_PREREGISTRATION_20261226.md'
AMENDMENT=ROOT/'research/R117_DFA_DATA_DIVERSITY_TRANSFER_AMENDMENT_001_20261226.md'
sp=importlib.util.spec_from_file_location('r116_helpers_r117',R116); h=importlib.util.module_from_spec(sp); sp.loader.exec_module(h); r110=h.r110
SEED=1172026; SEEDS=(17,23,41); LOW=2048; HIGH=8192; DEV=512; CAPS={LOW:320,HIGH:80}; DRAWS=10000; BOOT=117202612
r110.DATASET_SEED=SEED
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def choose(catalog):
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(catalog)),HIGH+DEV); train=ids[:HIGH]; dev=sorted(ids[HIGH:])
  if all(any(catalog[i][2]==f for i in group) for group in (train[:LOW],train,dev) for f in range(6)): return train,dev,off
 raise RuntimeError('no family-covered split')
def build(out):
 out=Path(out)
 if out.exists(): raise SystemExit(f'refusing overwrite {out}')
 if sha(R116)!=R116_SHA or sha(R110)!=R110_SHA: raise SystemExit('dependency hash mismatch')
 c=r110.build_catalog(); train,dev,off=choose(c)
 data={'status':'R117_TRAIN_DEV_ONLY','seed':SEED,'catalog_size':len(c),'sample_offset':off,'words':list(r110.WORDS),
  'train':[r110.make_row(i,'train',c) for i in train],'dev':[r110.make_row(i,'dev',c) for i in dev],
  'r110_sha256':sha(R110),'r116_helper_sha256':sha(R116),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'amendment_sha256':sha(AMENDMENT)}
 out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,separators=(',',':'))+'\n')
 return {'catalog_size':len(c),'sample_offset':off,'train':len(train),'dev':len(dev),'test':'not generated'}
def ci(delta):
 a=np.asarray(delta,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); vals=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(a),size=(m,len(a))); vals.extend(a[ix].mean(axis=1).tolist())
 return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def fit(seed,n,X,Y):
 cap=CAPS[n]; model=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=1e-4,batch_size=128,
  learning_rate_init=1e-3,max_iter=cap,early_stopping=False,tol=0,n_iter_no_change=cap+1,random_state=seed)
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); model.fit(X,Y); sec=time.perf_counter()-t
 return model,sec,[str(w.message) for w in caught]
def rank(ids,p,unseen,table):
 if not ids: raise RuntimeError('empty candidate set')
 y=table[np.asarray(ids,dtype=np.int32)][:,unseen].astype(np.float32,copy=False); q=np.clip(p[unseen],1e-6,1-1e-6)
 score=-(y*np.log(q)[None,:]+(1-y)*np.log1p(-q)[None,:]).sum(axis=1); j=int(np.argmin(score)); return int(ids[j]),float(score[j])
def route(row,catalog,packed,model=None):
 ids=list(r110.candidate_indices(r110.consistent_bits(row,packed[3],packed[4]))); p=None
 if model is None: chosen=ids[0]; score=0.0
 else:
  p=np.clip(model.predict(r110.encode_row(row)[None,:])[0],1e-6,1-1e-6); unseen=np.ones(len(r110.WORDS),dtype=bool)
  if row['observations']: unseen[[int(q) for q,_ in row['observations']]]=False
  chosen,score=rank(ids,p,unseen,packed[2])
 truth=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
 return {'id':row['id'],'catalog_index':int(row['catalog_index']),'candidate_count':len(ids),'chosen_index':chosen,'score':score,
  'equivalent':bool(r110.equivalent(catalog[chosen][:2],truth)),'target_in_candidates':bool(truth==catalog[chosen][:2] or any(catalog[i][:2]==truth for i in ids))}
def time_route(rows,catalog,packed,model):
 sub=rows[:min(256,len(rows))]
 for row in sub[:20]: route(row,catalog,packed,model)
 vals=[]
 for _ in range(3):
  for row in sub:
   t=time.perf_counter_ns(); route(row,catalog,packed,model); vals.append((time.perf_counter_ns()-t)/1000)
 return {'n':len(vals),'median_us':float(np.median(vals)),'p95_us':float(np.quantile(vals,.95)),'raw_us':vals}
def run(data_path,out_dir):
 data=json.loads(Path(data_path).read_text()); out=Path(out_dir)
 if out.exists(): raise SystemExit(f'refusing existing output directory {out}')
 if sha(PROTOCOL)!=data.get('protocol_sha256') or sha(AMENDMENT)!=data.get('amendment_sha256') or sha(HERE)!=data.get('runner_sha256') or sha(R116)!=R116_SHA or sha(R110)!=R110_SHA: raise SystemExit('source/protocol binding mismatch')
 if data.get('status')!='R117_TRAIN_DEV_ONLY': raise SystemExit('wrong R117 stage')
 t0=time.perf_counter(); c0=resource.getrusage(resource.RUSAGE_SELF); cat=r110.build_catalog(); packed=r110.outcome_table(cat); tr,dev=data['train'],data['dev']
 X=np.stack([r110.encode_row(x) for x in tr]); Xd=np.stack([r110.encode_row(x) for x in dev]); Y=packed[2][np.asarray([row['catalog_index'] for row in tr],dtype=np.int32)].astype(np.float32,copy=False); Yd=packed[2][np.asarray([row['catalog_index'] for row in dev],dtype=np.int32)].astype(np.float32,copy=False); out.mkdir(parents=True); md=out/'models'; md.mkdir()
 arrays={}; result={'status':'R117_DEV_SCREEN_COMPLETE','registered_commit':os.getenv('R117_REGISTERED_COMMIT','UNSET'),'data_sha256':sha(data_path),
  'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'amendment_sha256':sha(AMENDMENT),'r110_sha256':sha(R110),'r116_helper_sha256':sha(R116),'train_max':len(tr),'dev_n':len(dev),
  'updates_per_fit':5120,'presentations_per_fit':655360,'per_seed':{},'environment':{'python':__import__('sys').version,'numpy':np.__version__,
  'scikit_learn':sklearn.__version__,'platform':__import__('platform').platform(),'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()},
  'outcome_table_bytes':int(packed[2].nbytes)}
 with threadpool_limits(limits=1):
  result['environment']['threadpool_info']=threadpool_info()
  for seed in SEEDS:
   models={}; seedrec={'fit_seconds':{},'table':{},'routed':{},'routes':{},'models':{}}
   acc={}; preddev={}
   for n in (LOW,HIGH):
    model,sec,warn=fit(seed,n,X[:n],Y[:n]); models[n]=model; pt=model.predict(X[:n]); pd=model.predict(Xd)
    arrays[f'train_n{n}_seed{seed}']=np.asarray(pt,dtype=np.float32); arrays[f'dev_n{n}_seed{seed}']=np.asarray(pd,dtype=np.float32); preddev[n]=pd
    def metrics(raw,y):
     bits=raw>=.5; truth=y.astype(bool); a=np.mean(bits==truth,axis=1); exact=np.all(bits==truth,axis=1)
     return {'mean_bit_accuracy':float(a.mean()),'exact_table_n':int(exact.sum()),'exact_table_rate':float(exact.mean())},a
    mt,atr=metrics(pt,Y[:n]); mdev,ad=metrics(pd,Yd); acc[n]=ad; model_path=md/f'n{n}_{seed}.joblib'; joblib.dump(model,model_path,compress=0)
    seedrec['table'][str(n)]={'train':mt,'dev':mdev,'n_iter':int(model.n_iter_),'loss':float(model.loss_),'warnings':warn}
    seedrec['fit_seconds'][str(n)]=sec; seedrec['models'][str(n)]={'path':str(model_path),'sha256':sha(model_path),'bytes':model_path.stat().st_size}
   devrows={'A':[],'C_low':[],'C_high':[]}
   unseen=[]
   for row in dev:
    mask=np.ones(len(r110.WORDS),dtype=bool)
    if row['observations']: mask[[int(q) for q,_ in row['observations']]]=False
    unseen.append(mask)
    devrows['A'].append(route(row,cat,packed,None)); devrows['C_low'].append(route(row,cat,packed,models[LOW])); devrows['C_high'].append(route(row,cat,packed,models[HIGH]))
   seedrec['routes']=devrows
   for arm,rows in devrows.items(): seedrec['routed'][arm]={'equivalent_n':sum(x['equivalent'] for x in rows),'equivalence_rate':sum(x['equivalent'] for x in rows)/len(rows)}
   dtab=acc[HIGH]-acc[LOW]; seedrec['table']['high_minus_low']={'mean':float(dtab.mean()),'ci95':ci(dtab)}
   for left,right,name in [('C_high','C_low','C_high_minus_C_low'),('C_low','A','C_low_minus_A'),('C_high','A','C_high_minus_A')]:
    delta=np.asarray([int(a['equivalent'])-int(b['equivalent']) for a,b in zip(devrows[left],devrows[right])],dtype=np.float64)
    seedrec['routed'][name]={'mean':float(delta.mean()),'ci95':ci(delta)}
   seedrec['timing_us']={'A':time_route(dev,cat,packed,None),'C_low':time_route(dev,cat,packed,models[LOW]),'C_high':time_route(dev,cat,packed,models[HIGH])}
   result['per_seed'][str(seed)]=seedrec
   current=resource.getrusage(resource.RUSAGE_SELF)
   if current.ru_utime+current.ru_stime-(c0.ru_utime+c0.ru_stime)>1800 or current.ru_maxrss>1024*1024:
    np.savez_compressed(out/'predictions.npz',**arrays); raise SystemExit('resource cap exceeded; completed seeds preserved')
 np.savez_compressed(out/'predictions.npz',**arrays); u=resource.getrusage(resource.RUSAGE_SELF)
 result['cpu_seconds']=(u.ru_utime+u.ru_stime)-(c0.ru_utime+c0.ru_stime); result['peak_rss_kib']=int(u.ru_maxrss); result['wall_seconds']=time.perf_counter()-t0
 h1=[]; h1no=[]; h06=[]; h06no=[]; cost=[]
 for seed in SEEDS:
  s=result['per_seed'][str(seed)]; tab=s['table']['high_minus_low']; d=s['routed']['C_high_minus_C_low']
  h1.append(tab['mean']>=.01 and tab['ci95'][0]>0); h1no.append(tab['ci95'][1]<=0)
  h06.append(d['mean']>=.01 and d['ci95'][0]>0); h06no.append(d['ci95'][1]<=0)
  cost.append(abs(s['fit_seconds']['8192']/s['fit_seconds']['2048']-1)<=.2)
 result['H1_disposition']='SUPPORTS_DATA_DIVERSITY' if all(h1) and all(cost) else ('FAIL_NO_REPLICATION' if all(h1no) else 'UNCERTAIN')
 result['H06_disposition']='SUPPORTS_DOWNSTREAM_TRANSFER' if all(h06) else ('FAIL_NO_POSITIVE_TRANSFER' if all(h06no) else 'UNCERTAIN')
 result['fit_cpu_ratio_within_20pct']=all(cost)
 (out/'dev_results.json').write_text(json.dumps(result,indent=2)+'\n'); return result
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); b=sub.add_parser('build-dev'); b.add_argument('--out',required=True); r=sub.add_parser('run-dev'); r.add_argument('--data',required=True); r.add_argument('--out-dir',required=True); a=ap.parse_args()
 print(json.dumps(build(a.out) if a.cmd=='build-dev' else run(a.data,a.out_dir),indent=2))
if __name__=='__main__': main()
