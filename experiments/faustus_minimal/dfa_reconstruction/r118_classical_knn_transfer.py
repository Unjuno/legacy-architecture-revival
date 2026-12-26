"""R118 frozen development comparison: MLP table priors vs classical kNN."""
from __future__ import annotations
import argparse, hashlib, importlib.util, itertools, json, os, random, resource, time, warnings
from pathlib import Path
import numpy as np, sklearn, joblib
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_info, threadpool_limits

HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R110=HERE.with_name('r110_family_generalization.py'); R113=HERE.with_name('r113_function_table_prior.py')
R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
R113_SHA='5f48f7c1107a6a6ab5f7c09f5c6ec26fe2983b2c021036e2271ea7d91bdfb1cf'
PROTOCOL=ROOT/'research/R118_DFA_CLASSICAL_KNN_TRANSFER_PREREGISTRATION_20261226.md'
sp=importlib.util.spec_from_file_location('r110_r118',R110); r110=importlib.util.module_from_spec(sp); sp.loader.exec_module(r110)
SEED=1182026; FIT_SEEDS=(17,23,41); LOW,HIGH=2048,8192; DEV=512; K=8; DRAWS=10000; BOOT=118202612

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def assert_sources():
    if sha(R110)!=R110_SHA or sha(R113)!=R113_SHA: raise SystemExit('pinned source hash mismatch')
def choose(cat):
    for off in range(10000):
        ids=random.Random(SEED+off).sample(range(len(cat)),HIGH+DEV); train=ids[:HIGH]; dev=sorted(ids[HIGH:])
        if all(any(cat[i][2]==f for i in part) for part in (train[:LOW],train,dev) for f in range(6)): return train,dev,off
    raise RuntimeError('no family-covered split')
def build(out):
    assert_sources(); out=Path(out)
    if out.exists(): raise SystemExit(f'refusing overwrite {out}')
    cat=r110.build_catalog(); tr,dv,off=choose(cat)
    obj={'status':'R118_TRAIN_DEV_ONLY','seed':SEED,'catalog_size':len(cat),'sample_offset':off,'words':list(r110.WORDS),
         'train':[r110.make_row(i,'train',cat) for i in tr], 'dev':[r110.make_row(i,'dev',cat) for i in dv],
         'r110_sha256':sha(R110),'r113_sha256':sha(R113),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(obj,separators=(',',':'))+'\n')
    return {'catalog_size':len(cat),'sample_offset':off,'train':len(tr),'dev':len(dv),'test':'not generated'}
def sig(row): return frozenset((int(q),int(y)) for q,y in row['observations'])
def knn(row,sigs,train_y,train_catalog_ids,k=K):
    s=sig(row); inds=sorted(range(len(sigs)),key=lambda i:(len(s ^ sigs[i]),int(train_catalog_ids[i])))[:k]
    p=np.clip(train_y[np.asarray(inds)].mean(axis=0,dtype=np.float32),1e-6,1-1e-6)
    return p,inds
def rank(ids,p,unseen,table):
    y=table[np.asarray(ids,dtype=np.int32)][:,unseen].astype(np.float32,copy=False); q=np.clip(p[unseen],1e-6,1-1e-6)
    scores=-(y*np.log(q)[None,:]+(1-y)*np.log1p(-q)[None,:]).sum(axis=1); j=int(np.argmin(scores))
    return int(ids[j]),float(scores[j])
def route(row,cat,packed,p=None):
    ids=list(r110.candidate_indices(r110.consistent_bits(row,packed[3],packed[4])))
    if not ids: raise RuntimeError('empty candidate set')
    if p is None: chosen=ids[0]; score=0.
    else:
        unseen=np.ones(len(r110.WORDS),dtype=bool)
        if row['observations']: unseen[[int(q) for q,_ in row['observations']]]=False
        chosen,score=rank(ids,p,unseen,packed[2])
    truth=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
    return {'candidate_count':len(ids),'chosen_index':chosen,'equivalent':bool(r110.equivalent(cat[chosen][:2],truth)),
            'target_in_candidates':bool(any(cat[i][:2]==truth for i in ids)),'score':score}
def ci(delta):
    a=np.asarray(delta,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); vals=np.empty(DRAWS)
    for i in range(DRAWS): vals[i]=a[rng.integers(0,len(a),size=len(a))].mean()
    return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def fit(seed,n,X,Y):
    cap={LOW:320,HIGH:80}[n]
    m=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=1e-4,batch_size=128,learning_rate_init=1e-3,max_iter=cap,early_stopping=False,tol=0,n_iter_no_change=cap+1,random_state=seed)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); m.fit(X,Y); sec=time.perf_counter()-t
    return m,sec,[str(w.message) for w in ws]
def timed(fn,rows):
    sub=rows[:64]
    for row in sub[:8]: fn(row)
    vals=[]
    for _ in range(2):
        for row in sub:
            t=time.perf_counter_ns(); fn(row); vals.append((time.perf_counter_ns()-t)/1000)
    return {'n':len(vals),'median_us':float(np.median(vals)),'p95_us':float(np.quantile(vals,.95)),'raw_us':vals}
def run(data_path,outdir):
    assert_sources(); data=json.loads(Path(data_path).read_text()); out=Path(outdir)
    if out.exists(): raise SystemExit(f'refusing overwrite {out}')
    if data.get('status')!='R118_TRAIN_DEV_ONLY' or data.get('runner_sha256')!=sha(HERE) or data.get('protocol_sha256')!=sha(PROTOCOL): raise SystemExit('stale data/source binding')
    if data.get('r110_sha256')!=R110_SHA or data.get('r113_sha256')!=R113_SHA: raise SystemExit('data dependency mismatch')
    t0=time.perf_counter(); cpu0=resource.getrusage(resource.RUSAGE_SELF); cat=r110.build_catalog(); packed=r110.outcome_table(cat)
    tr,dv=data['train'],data['dev']; X=np.stack([r110.encode_row(r) for r in tr]); Xd=np.stack([r110.encode_row(r) for r in dv]); table=packed[2]
    yt=table[np.asarray([r['catalog_index'] for r in tr],dtype=np.int32)].astype(np.float32); yd=table[np.asarray([r['catalog_index'] for r in dv],dtype=np.int32)].astype(np.float32)
    sigs=[sig(r) for r in tr]; train_catalog_ids=[int(r['catalog_index']) for r in tr]; out.mkdir(parents=True); (out/'models').mkdir()
    raw={'status':'R118_DEV_SCREEN_COMPLETE','data_sha256':sha(data_path),'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'r110_sha256':R110_SHA,'r113_sha256':R113_SHA,'train_n':len(tr),'dev_n':len(dv),'per_seed':{},'environment':{'python':__import__('sys').version,'numpy':np.__version__,'sklearn':sklearn.__version__,'platform':__import__('platform').platform(),'cpu_model':r110.cpu_model_name(),'threadpool_info':threadpool_info()}}
    pred={}
    with threadpool_limits(limits=1):
      for seed in FIT_SEEDS:
        rec={'fit_seconds':{},'table':{},'routes':{},'equivalence':{},'contrast':{},'timing_us':{},'models':{}}
        models={}; probs={}
        for n in (LOW,HIGH):
            m,sec,warn=fit(seed,n,X[:n],yt[:n]); models[n]=m; ph=m.predict(Xd); pt=m.predict(X[:n]); probs[n]=ph
            path=out/'models'/f'mlp_n{n}_seed{seed}.joblib'; joblib.dump(m,path,compress=0)
            def acc(p,y): return np.mean((p>=.5)==y.astype(bool),axis=1)
            da=acc(ph,yd); ta=acc(pt,yt[:n]); rec['table'][str(n)]={'dev_mean_bit_accuracy':float(da.mean()),'train_mean_bit_accuracy':float(ta.mean()),'train_iter':int(m.n_iter_),'warnings':warn}
            rec['fit_seconds'][str(n)]=sec; rec['models'][str(n)]={'sha256':sha(path),'bytes':path.stat().st_size}
            pred[f'dev_mlp_n{n}_seed{seed}']=ph.astype(np.float32); pred[f'train_mlp_n{n}_seed{seed}']=pt.astype(np.float32)
        knn_p={LOW:[],HIGH:[]}; knn_ix={LOW:[],HIGH:[]}
        for n in (LOW,HIGH):
            for row in dv:
                p,ix=knn(row,sigs[:n],yt[:n],train_catalog_ids[:n]); knn_p[n].append(p); knn_ix[n].append(ix)
            knn_p[n]=np.asarray(knn_p[n],dtype=np.float32)
            pred[f'dev_knn_n{n}']=knn_p[n]
        arms={'A':[],'MLP_low':[],'MLP_high':[],'KNN_low':[],'KNN_high':[]}
        for j,row in enumerate(dv):
            arms['A'].append(route(row,cat,packed))
            arms['MLP_low'].append(route(row,cat,packed,probs[LOW][j]))
            arms['MLP_high'].append(route(row,cat,packed,probs[HIGH][j]))
            arms['KNN_low'].append(route(row,cat,packed,knn_p[LOW][j]))
            arms['KNN_high'].append(route(row,cat,packed,knn_p[HIGH][j]))
        rec['routes']=arms
        for arm,rows in arms.items(): rec['equivalence'][arm]=sum(r['equivalent'] for r in rows)/len(rows)
        for a,b,name in [('MLP_high','KNN_high','MLP_high_minus_KNN_high'),('MLP_low','KNN_low','MLP_low_minus_KNN_low'),('MLP_high','A','MLP_high_minus_A'),('KNN_high','A','KNN_high_minus_A')]:
            d=np.asarray([int(x['equivalent'])-int(y['equivalent']) for x,y in zip(arms[a],arms[b])]); rec['contrast'][name]={'mean':float(d.mean()),'ci95':ci(d)}
        for n in (LOW,HIGH):
            rec['timing_us'][f'MLP_{n}']=timed(lambda row,n=n: route(row,cat,packed,models[n].predict(r110.encode_row(row)[None,:])[0]),dv)
            rec['timing_us'][f'KNN_{n}']=timed(lambda row,n=n: route(row,cat,packed,knn(row,sigs[:n],yt[:n],train_catalog_ids[:n])[0]),dv)
        rec['timing_us']['A']=timed(lambda row:route(row,cat,packed),dv)
        raw['per_seed'][str(seed)]=rec
        u=resource.getrusage(resource.RUSAGE_SELF)
        if u.ru_utime+u.ru_stime-(cpu0.ru_utime+cpu0.ru_stime)>1800 or u.ru_maxrss>1024*1024:
            np.savez_compressed(out/'predictions.npz',**pred); raise SystemExit('resource cap; partial seeds preserved')
    np.savez_compressed(out/'predictions.npz',**pred)
    u=resource.getrusage(resource.RUSAGE_SELF); raw['cpu_seconds']=(u.ru_utime+u.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime); raw['wall_seconds']=time.perf_counter()-t0; raw['peak_rss_kib']=int(u.ru_maxrss)
    supported=[]; no=[]
    for s in FIT_SEEDS:
        z=raw['per_seed'][str(s)]['contrast']['MLP_high_minus_KNN_high']; supported.append(z['mean']>=.01 and z['ci95'][0]>0); no.append(z['ci95'][1]<=0)
    raw['primary_disposition']='SUPPORTS_MLP_OVER_KNN' if all(supported) else ('FAIL_MLP_NOT_BETTER' if all(no) else 'UNCERTAIN')
    (out/'dev_results.json').write_text(json.dumps(raw,indent=2)+'\n'); return raw

def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='cmd',required=True); b=sp.add_parser('build-dev'); b.add_argument('--out',required=True); r=sp.add_parser('run-dev'); r.add_argument('--data',required=True); r.add_argument('--out-dir',required=True); a=ap.parse_args(); print(json.dumps(build(a.out) if a.cmd=='build-dev' else run(a.data,a.out_dir),indent=2))
if __name__=='__main__': main()
