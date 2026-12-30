"""R114: compare 80 vs 320 iteration caps for finite DFA table prediction."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, os, random, resource, statistics, time, warnings
from pathlib import Path
import joblib, numpy as np, sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info, threadpool_limits

HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R110=HERE.with_name('r110_family_generalization.py'); R110_SHA='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
PROTOCOL=ROOT/'research/R114_TABLE_MLP_OPTIMIZATION_DIAGNOSTIC_PREREGISTRATION_20261226.md'
SEED=1142026; FIT_SEEDS=(17,23,41); TRAIN_N=4096; DEV_N=512; DRAWS=10000; BOOT_SEED=114202612
sp=importlib.util.spec_from_file_location('r110_for_r114',R110); r110=importlib.util.module_from_spec(sp); sp.loader.exec_module(r110)
r110.DATASET_SEED=SEED

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def boot_ci(deltas):
    a=np.asarray(deltas,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT_SEED)); means=[]
    for start in range(0,DRAWS,128):
        m=min(128,DRAWS-start); ix=rng.integers(0,len(a),size=(m,len(a))); means.extend(a[ix].mean(axis=1).tolist())
    return [float(np.quantile(means,.025)),float(np.quantile(means,.975))]
def split_indices(catalog):
    for off in range(10000):
        ids=random.Random(SEED+off).sample(range(len(catalog)),TRAIN_N+DEV_N)
        tr=sorted(ids[:TRAIN_N]); dv=sorted(ids[TRAIN_N:])
        if all(any(catalog[i][2]==fam for i in group) for group in (tr,dv) for fam in range(6)):
            return tr,dv,off
    raise RuntimeError('no registered family-covered sample')
def build_data(out):
    out=Path(out)
    if out.exists(): raise SystemExit(f'refusing to overwrite {out}')
    if sha(R110)!=R110_SHA: raise SystemExit('R110 grammar hash mismatch')
    catalog=r110.build_catalog(); tr,dv,off=split_indices(catalog)
    payload={'status':'R114_TRAIN_DEV_ONLY','seed':SEED,'catalog_size':len(catalog),'sample_offset':off,
             'words':list(r110.WORDS),'train':[r110.make_row(i,'train',catalog) for i in tr],
             'dev':[r110.make_row(i,'dev',catalog) for i in dv], 'r110_sha256':sha(R110),
             'runner_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(payload,separators=(',',':'))+'\n')
    return {'catalog_size':len(catalog),'sample_offset':off,'train':len(tr),'dev':len(dv),'test':'not generated'}
def fit(cap,seed,X,Y):
    model=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=1e-4,batch_size=128,
       learning_rate_init=1e-3,max_iter=cap,early_stopping=False,tol=1e-5,n_iter_no_change=15,random_state=seed)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); model.fit(X,Y); sec=time.perf_counter()-t
    return model,sec,[str(w.message) for w in caught]
def table_targets(rows,all_table): return all_table[np.asarray([x['catalog_index'] for x in rows],dtype=np.int32)].astype(np.float32,copy=False)
def score_table(pred,target):
    bits=pred>=.5; y=target.astype(bool)
    return np.mean(bits==y,axis=1),np.all(bits==y,axis=1)
def score_B(pred,rows,table):
    acc=[]; valid=[]; eq=[]; exact=[]
    for out,row in zip(pred,rows):
        dfa=r110.decode_prediction(out); target=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
        valid.append(r110.grammar_valid(*dfa)); eq.append(r110.equivalent(dfa,target)); exact.append(dfa==target)
        acc.append(np.mean([r110.accepts(*dfa,w)==r110.accepts(*target,w) for w in r110.WORDS]))
    return {'bit_accuracy':np.asarray(acc),'valid':np.asarray(valid,dtype=bool),'equivalent':np.asarray(eq,dtype=bool),'canonical_exact':np.asarray(exact,dtype=bool)}
def timed_predict(model,rows,decode):
    subset=rows[:min(256,len(rows))]
    for row in subset[:20]: model.predict(r110.encode_row(row)[None,:])
    samples=[]
    for _ in range(3):
        for row in subset:
            x=r110.encode_row(row)[None,:]; t=time.perf_counter_ns(); out=model.predict(x)[0]; decode(out); samples.append((time.perf_counter_ns()-t)/1000)
    return {'samples':len(samples),'median_us':float(np.median(samples)),'p95_us':float(np.quantile(samples,.95)),'raw_us':samples}
def run_dev(data_path,out_dir):
    if sha(R110)!=R110_SHA or sha(PROTOCOL)!=json.loads(Path(data_path).read_text()).get('protocol_sha256'):
        raise SystemExit('R114 source/protocol binding mismatch')
    data=json.loads(Path(data_path).read_text());
    if data.get('status')!='R114_TRAIN_DEV_ONLY' or data.get('runner_sha256')!=sha(HERE) or data.get('r110_sha256')!=R110_SHA: raise SystemExit('stale R114 input')
    out=Path(out_dir)
    if out.exists(): raise SystemExit(f'refusing existing output directory {out}')
    t0=time.perf_counter(); cpu0=resource.getrusage(resource.RUSAGE_SELF); catalog=r110.build_catalog(); packed=r110.outcome_table(catalog)
    train,dev=data['train'],data['dev']; Xtr=np.stack([r110.encode_row(x) for x in train]); Xdev=np.stack([r110.encode_row(x) for x in dev])
    Ystruct=np.stack([r110.encode_target(x['target']) for x in train]); Ytable=table_targets(train,packed[2]); Ydev=table_targets(dev,packed[2])
    outputs={}; result={'status':'R114_DEV_DIAGNOSTIC_COMPLETE','registered_commit':os.environ.get('R114_REGISTERED_COMMIT','UNSET'),
       'protocol_sha256':sha(PROTOCOL),'runner_sha256':sha(HERE),'r110_sha256':sha(R110),'data_sha256':sha(data_path),
       'train_n':len(train),'dev_n':len(dev),'fit_seeds':list(FIT_SEEDS),'caps':{'B':80,'T80':80,'T320':320},'per_seed':{},
       'fit_seconds':{},'environment':{'python':__import__('sys').version,'numpy':np.__version__,'scikit_learn':sklearn.__version__,
        'platform':__import__('platform').platform(),'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()},
       'outcome_table_bytes':int(packed[2].nbytes),'training_target_bytes':{'structure':int(Ystruct.nbytes),'table':int(Ytable.nbytes)}}
    out.mkdir(parents=True); md=out/'models'; md.mkdir()
    with threadpool_limits(limits=1):
      result['environment']['threadpool_info']=threadpool_info()
      for seed in FIT_SEEDS:
        bm,bt,bw=fit(80,seed,Xtr,Ystruct); t80,t80s,w80=fit(80,seed,Xtr,Ytable); t320,t320s,w320=fit(320,seed,Xtr,Ytable)
        pred={'B80_train':bm.predict(Xtr),'B80_dev':bm.predict(Xdev),
              'T80_train':t80.predict(Xtr),'T80_dev':t80.predict(Xdev),
              'T320_train':t320.predict(Xtr),'T320_dev':t320.predict(Xdev)}
        for k,v in pred.items(): outputs[f'{k}_seed{seed}']=np.asarray(v,dtype=np.float32)
        btr=score_B(pred['B80_train'],train,packed[2]); bdv=score_B(pred['B80_dev'],dev,packed[2])
        t80tr,te80tr=score_table(pred['T80_train'],Ytable); t80dv,te80dv=score_table(pred['T80_dev'],Ydev)
        t32tr,te32tr=score_table(pred['T320_train'],Ytable); t32dv,te32dv=score_table(pred['T320_dev'],Ydev)
        dtrain=t32tr-t80tr; ddev=t32dv-t80dv
        def arm(v,e): return {'mean_bit_accuracy':float(np.mean(v)),'exact_table_n':int(e.sum()),'exact_table_rate':float(e.mean())}
        b_metrics={'train':{'mean_bit_accuracy':float(btr['bit_accuracy'].mean()),'valid_n':int(btr['valid'].sum()),'equivalent_n':int(btr['equivalent'].sum()),'canonical_exact_n':int(btr['canonical_exact'].sum())},
                    'dev':{'mean_bit_accuracy':float(bdv['bit_accuracy'].mean()),'valid_n':int(bdv['valid'].sum()),'equivalent_n':int(bdv['equivalent'].sum()),'canonical_exact_n':int(bdv['canonical_exact'].sum())}}
        result['per_seed'][str(seed)]={'B80':b_metrics,'T80':{'train':arm(t80tr,te80tr),'dev':arm(t80dv,te80dv)},
          'T320':{'train':arm(t32tr,te32tr),'dev':arm(t32dv,te32dv)},
          'T320_minus_T80':{'train_mean':float(dtrain.mean()),'train_ci95':boot_ci(dtrain),'dev_mean':float(ddev.mean()),'dev_ci95':boot_ci(ddev)},
          'n_iter':{'B80':int(bm.n_iter_),'T80':int(t80.n_iter_),'T320':int(t320.n_iter_)},
          'loss':{'B80':float(bm.loss_),'T80':float(t80.loss_),'T320':float(t320.loss_)},
          'warnings':{'B80':bw,'T80':w80,'T320':w320}}
        result['fit_seconds'][str(seed)]={'B80':bt,'T80':t80s,'T320':t320s}
        for name,model in [('B80',bm),('T80',t80),('T320',t320)]:
          path=md/f'{name.lower()}_{seed}.joblib'; joblib.dump(model,path,compress=0)
          result['per_seed'][str(seed)].setdefault('models',{})[name]={'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
        result['per_seed'][str(seed)]['inference_timing_us']={'B80':timed_predict(bm,dev,r110.decode_prediction),
            'T80':timed_predict(t80,dev,lambda z:(z>=.5)),'T320':timed_predict(t320,dev,lambda z:(z>=.5))}
        current=resource.getrusage(resource.RUSAGE_SELF)
        if current.ru_utime+current.ru_stime-(cpu0.ru_utime+cpu0.ru_stime)>1800 or current.ru_maxrss>1024*1024:
            np.savez_compressed(out/'predictions.npz',**outputs); raise SystemExit('resource cap exceeded; completed seed outputs preserved')
    np.savez_compressed(out/'predictions.npz',**outputs)
    usage=resource.getrusage(resource.RUSAGE_SELF); result['process_cpu_seconds']=(usage.ru_utime+usage.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime)
    result['peak_rss_kib']=int(usage.ru_maxrss); result['wall_seconds']=time.perf_counter()-t0
    vals=[v['T320_minus_T80']['train_mean'] for v in result['per_seed'].values()]; cis=[v['T320_minus_T80']['train_ci95'] for v in result['per_seed'].values()]
    dev=[v['T320_minus_T80']['dev_mean'] for v in result['per_seed'].values()]
    if all(x>=.05 and c[0]>0 for x,c in zip(vals,cis)) and all(x>=0 for x in dev): result['disposition']='SUPPORTS_OPTIMIZATION_HEADROOM'
    elif all(c[1]<=.01 for c in cis): result['disposition']='NO_MATERIAL_TRAIN_GAIN'
    else: result['disposition']='UNCERTAIN'
    (out/'dev_results.json').write_text(json.dumps(result,indent=2)+'\n'); return result

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    b=sub.add_parser('build-dev'); b.add_argument('--out',required=True)
    r=sub.add_parser('run-dev'); r.add_argument('--data',required=True); r.add_argument('--out-dir',required=True)
    a=ap.parse_args()
    if a.cmd=='build-dev': print(json.dumps(build_data(a.out),indent=2))
    else: print(json.dumps(run_dev(a.data,a.out_dir),indent=2))
if __name__=='__main__': main()
