#!/usr/bin/env python3
"""R63 structured-graph H3: typed marker passing vs a fixed small MLP."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, time, warnings
from collections import defaultdict
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from threadpoolctl import threadpool_limits

REL=('contains','precedes','assigned_to','derived_from')
RIX={r:i for i,r in enumerate(REL)}
NENT=14
SEEDS=(11,23,37)
TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
CONF_SHA='2b069172fdf041d753719eddd134c29588fe5211a317d56cf4c4515063b3ad2d'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def read_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]

def encode_queries(row):
    ents=sorted(row['entities'])
    ix={e:i for i,e in enumerate(ents)}
    a=np.zeros((4,NENT,NENT),dtype=np.float32)
    for f in row['facts']:
        a[RIX[f['relation']],ix[f['source']],ix[f['target']]]=1.
    base=np.zeros(796,dtype=np.float32)
    base[:784]=a.reshape(-1)
    off=784
    for r in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):
        base[off+RIX[r]]=1.;off+=4
    out=[]
    for q in row['queries']:
        v=np.zeros(828,dtype=np.float32);v[:796]=base
        off=796;v[off+RIX[q['predicate']]]=1.;off+=4
        v[off+ix[q['source']]]=1.;off+=14
        v[off+ix[q['target']]]=1.;out.append(v)
    return out

def dataset(rows):
    X=[];y=[];groups=[]
    for i,row in enumerate(rows):
        for vector,q in zip(encode_queries(row),row['queries']):
            X.append(vector)
            y.append(q['answer']=='TRUE')
            groups.append(i)
    return np.asarray(X,np.float32),np.asarray(y,bool),np.asarray(groups,np.int64)

def marker_answers(row):
    adjacency=defaultdict(set)
    for f in row['facts']:
        adjacency[(f['relation'],f['source'])].add(f['target'])
    b1,b2,head=row['rule']['body1'],row['rule']['body2'],row['rule']['head']
    closure={(head,s,t) for (rel,s),mids in adjacency.items() if rel==b1
             for m in mids for t in adjacency.get((b2,m),())}
    return [(q['predicate'],q['source'],q['target']) in closure for q in row['queries']]

def split_gate(rows):
    cells=defaultdict(list)
    for i,r in enumerate(rows):
        cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(631011);held=set()
    for key in sorted(cells):
        ix=sorted(cells[key]);rng.shuffle(ix);held.update(ix[:50])
    return held

def bootstrap_diff(m,n,seed=631012,rep=10000):
    m=np.asarray(m,float);n=np.asarray(n,float);rng=np.random.default_rng(seed)
    vals=[];k=m.shape[1]
    for _ in range(rep):
        ix=rng.integers(0,k,k);vals.append(float(np.mean(m[:,ix])-np.mean(n[:,ix])))
    return {'mean_delta':float(np.mean(m)-np.mean(n)),
            'ci95_percentile':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],
            'resamples':rep,'seed':seed}

def bootstrap_speed(marker,neural,seed=631014,rep=10000):
    marker=np.asarray(marker,float);neural=np.asarray(neural,float)
    rng=np.random.default_rng(seed);vals=[];k=len(marker)
    for _ in range(rep):
        ix=rng.integers(0,k,k);vals.append(float(np.median(neural[ix])/np.median(marker[ix])))
    return {'ratio':float(np.median(neural)/np.median(marker)),
            'ci95_percentile':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],
            'resamples':rep,'seed':seed}

def cluster_accuracy(pred,gold,rows):
    vals=[];off=0
    for row in rows:
        n=len(row['queries'])
        vals.append(float(np.mean(np.asarray(pred[off:off+n])==np.asarray(gold[off:off+n]))))
        off+=n
    return vals

def make_model(seed):
    from sklearn.neural_network import MLPClassifier
    return MLPClassifier(hidden_layer_sizes=(128,),activation='relu',solver='adam',
        alpha=0.0,batch_size=256,learning_rate_init=0.001,max_iter=100,tol=0.0,
        early_stopping=False,shuffle=True,random_state=seed,n_iter_no_change=1000)

def fit_model(model,X,y):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        t=time.perf_counter();model.fit(X,y);elapsed=time.perf_counter()-t
    return elapsed,[str(w.message) for w in caught]

def worker_main(argv):
    p=argparse.ArgumentParser()
    p.add_argument('--serve-worker',action='store_true')
    p.add_argument('--method',choices=['M','N'],required=True)
    p.add_argument('--seed',default='gold')
    p.add_argument('--pass-index',type=int,required=True)
    p.add_argument('--confirmation',required=True)
    p.add_argument('--model',default='')
    a=p.parse_args(argv)
    if a.method=='N':
        import joblib
        model=joblib.load(a.model)
    else:
        model=None
    lines=Path(a.confirmation).read_bytes().splitlines()
    lat=[]
    with threadpool_limits(limits=1):
        for raw in lines[:200]:
            t=time.perf_counter();row=json.loads(raw)
            if a.method=='M':
                ans=marker_answers(row)
            else:
                XX=np.asarray(encode_queries(row),dtype=np.float32)
                ans=model.predict(XX).astype(bool).tolist()
            _=len(ans);lat.append(time.perf_counter()-t)
    print(json.dumps({'method':a.method,'seed':a.seed,'pass_index':a.pass_index,
                      'latencies_seconds':lat,
                      'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
                     sort_keys=True))

def main(argv=None):
    if argv is None: argv=sys.argv[1:]
    if '--serve-worker' in argv: return worker_main(argv)
    p=argparse.ArgumentParser()
    p.add_argument('--train',required=True)
    p.add_argument('--confirmation',required=True)
    p.add_argument('--output-dir',required=True)
    a=p.parse_args(argv)
    out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    for name in ('predictions.jsonl','metrics.json','run_metadata.json','runtime_samples.json'):
        if (out/name).exists(): raise FileExistsError(out/name)
    train_path=Path(a.train);conf_path=Path(a.confirmation)
    if sha(train_path)!=TRAIN_SHA or sha(conf_path)!=CONF_SHA:
        raise RuntimeError('registered input hash mismatch')
    train=read_jsonl(train_path);conf=read_jsonl(conf_path)
    if len(train)!=12000 or len(conf)!=4800: raise RuntimeError('row count mismatch')
    prep=time.perf_counter();Xt,yt,gt=dataset(train);Xc,yc,gc=dataset(conf)
    prep_s=time.perf_counter()-prep
    held=split_gate(train)
    qfit=~np.isin(gt,np.fromiter(held,dtype=np.int64))
    qgate=np.isin(gt,np.fromiter(held,dtype=np.int64))
    gate_models={};gate_results={};gate_times={};gate_warnings={}
    gate_rows=[r for i,r in enumerate(train) if i in held]
    with threadpool_limits(limits=1):
        for seed in SEEDS:
            m=make_model(seed)
            elapsed,warn=fit_model(m,Xt[qfit],yt[qfit])
            pred=m.predict(Xt[qgate]).astype(bool)
            acc=cluster_accuracy(pred,yt[qgate],gate_rows)
            gate_models[seed]=m
            gate_results[str(seed)]={'query_accuracy':float(np.mean(pred==yt[qgate])),
                'cluster_accuracy_mean':float(np.mean(acc)),
                'cluster_accuracy_min':float(np.min(acc))}
            gate_times[str(seed)]=elapsed;gate_warnings[str(seed)]=warn
    gate_mean=float(np.mean([gate_results[str(s)]['query_accuracy'] for s in SEEDS]))
    gate_min=float(min(gate_results[str(s)]['query_accuracy'] for s in SEEDS))
    adequate=gate_mean>=.95 and gate_min>=.90
    model_dir=out/'models';model_dir.mkdir(parents=True,exist_ok=True)
    import joblib
    artifacts=[]
    for seed,m in gate_models.items():
        path=model_dir/f'gate_seed{seed}.joblib';joblib.dump(m,path)
        artifacts.append({'path':str(path.relative_to(out)),'bytes':path.stat().st_size,'sha256':sha(path)})
    if not adequate:
        metrics={'status':'NOT_RUN_INADEQUATE_MLP',
            'adequacy_gate':{'pass':False,'mean':gate_mean,'min_seed':gate_min,'per_seed':gate_results},
            'evaluation':{'confirmation_scored':False}}
        (out/'predictions.jsonl').write_text('')
        (out/'runtime_samples.json').write_text('[]\n')
        (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
        metadata={'train_sha256':sha(train_path),'confirmation_sha256':sha(conf_path),
            'runner_sha256':sha(Path(__file__)),'python':sys.version,'platform':platform.platform(),
            'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,
            'cpu_count':os.cpu_count(),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'model_artifacts':artifacts,'gate_fit_seconds':gate_times,'gate_warnings':gate_warnings}
        (out/'run_metadata.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'status':metrics['status'],'adequacy_gate':metrics['adequacy_gate']}))
        return
    final_models={};fit_times={};fit_warnings={}
    with threadpool_limits(limits=1):
        for seed in SEEDS:
            m=make_model(seed);elapsed,warn=fit_model(m,Xt,yt)
            path=model_dir/f'mlp_seed{seed}.joblib';joblib.dump(m,path)
            final_models[seed]=m;fit_times[str(seed)]=elapsed;fit_warnings[str(seed)]=warn
            artifacts.append({'path':str(path.relative_to(out)),'bytes':path.stat().st_size,'sha256':sha(path)})
    M=[];N={s:[] for s in SEEDS};records=[];offset=0
    for row in conf:
        n=len(row['queries']);mp=marker_answers(row);M.extend(mp)
        item={'cluster_id':row['cluster_id'],
              'gold_answers':[q['answer']=='TRUE' for q in row['queries']],
              'systems':{'M':{'answers':mp},'N':{}}}
        XX=Xc[offset:offset+n]
        for seed,m in final_models.items():
            ans=m.predict(XX).astype(bool).tolist();N[seed].extend(ans)
            item['systems']['N'][str(seed)]={'answers':ans}
        records.append(item);offset+=n
    with (out/'predictions.jsonl').open('x') as f:
        for r in records:f.write(json.dumps(r,sort_keys=True)+'\n')
    order=[]
    for pass_ix in range(7):
        cells=[('M','gold')]+[('N',str(s)) for s in SEEDS]
        random.Random(631013+pass_ix).shuffle(cells)
        order.extend((pass_ix,m,s) for m,s in cells)
    samples=[]
    for pass_ix,method,seed in order:
        model=str(model_dir/f'mlp_seed{seed}.joblib') if method=='N' else ''
        cmd=[sys.executable,str(Path(__file__).resolve()),'--serve-worker',
             '--method',method,'--seed',seed,'--pass-index',str(pass_ix),
             '--confirmation',str(conf_path),'--model',model]
        rr=subprocess.run(cmd,check=True,capture_output=True,text=True)
        samples.append(json.loads(rr.stdout))
    (out/'runtime_samples.json').write_text(json.dumps(samples,indent=2,sort_keys=True)+'\n')
    by={};runtime={}
    for x in samples:
        key=(x['method'],x['seed'])
        by.setdefault(key,[]).append(np.asarray(x['latencies_seconds'],float))
        runtime.setdefault(f"{x['method']}:{x['seed']}",[]).append({
            'pass_index':x['pass_index'],
            'p50_ms':float(np.percentile(x['latencies_seconds'],50)*1000),
            'p95_ms':float(np.percentile(x['latencies_seconds'],95)*1000),
            'throughput_clusters_per_second':float(200/sum(x['latencies_seconds'])),
            'peak_rss_kib':x['peak_rss_kib']})
    mcluster=np.mean(by[('M','gold')],axis=0)
    ncluster=np.mean([np.mean(by[('N',str(s))],axis=0) for s in SEEDS],axis=0)
    speed=bootstrap_speed(mcluster,ncluster)
    correctness={}
    Mcluster=cluster_accuracy(M,yc.tolist(),conf)
    correctness['M']={'accuracy':float(np.mean(np.asarray(M)==yc)),
                      'cluster_accuracy':Mcluster}
    for seed in SEEDS:
        correctness[f'N:{seed}']={'accuracy':float(np.mean(np.asarray(N[seed])==yc)),
            'cluster_accuracy':cluster_accuracy(N[seed],yc.tolist(),conf)}
    nmat=np.asarray([correctness[f'N:{s}']['cluster_accuracy'] for s in SEEDS])
    delta=bootstrap_diff([Mcluster],nmat)
    marker_rss=max(x['peak_rss_kib'] for x in samples if x['method']=='M')
    neural_rss=max(x['peak_rss_kib'] for x in samples if x['method']=='N')
    gate={'pass':True,'mean':gate_mean,'min_seed':gate_min,'per_seed':gate_results}
    accuracy_pass=delta['ci95_percentile'][0]>-0.01
    accuracy_fail=delta['ci95_percentile'][1]<=-0.01
    speed_pass=speed['ci95_percentile'][0]>2.
    speed_fail=speed['ci95_percentile'][1]<2.
    if float(np.mean(np.asarray(M)==yc))<1.:decision='FAIL'
    elif accuracy_pass and speed_pass and marker_rss<=neural_rss:decision='PASS'
    elif accuracy_fail or speed_fail or marker_rss>neural_rss:decision='FAIL'
    else:decision='UNCERTAIN'
    metrics={'status':'SCORED_NEEDS_INDEPENDENT_REPLAY','adequacy_gate':gate,
        'per_system':correctness,'paired_accuracy_delta_M_minus_N':delta,
        'speed_ratio_N_over_M':speed,'runtime':runtime,
        'runtime_resources':{'marker_peak_rss_kib':marker_rss,'mlp_peak_rss_kib':neural_rss,
            'marker_learned_model_bytes':0,
            'mlp_model_bytes':sum(x['bytes'] for x in artifacts if '/mlp_' in x['path']),
            'marker_code_bytes':Path(__file__).stat().st_size,'energy':'NOT_MEASURED'},
        'offline_seconds':{'feature_build':prep_s,'gate_fit':gate_times,'final_fit':fit_times},
        'training_warnings':{'gate':gate_warnings,'final':fit_warnings},
        'artifacts':artifacts,'decisions':{'H3':decision},
        'evaluation':{'confirmation_clusters':len(conf),'queries':len(yc),
            'seeds':list(SEEDS),'timing_clusters':200,'timing_passes':7,'thread_count':1}}
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
    metadata={'train_sha256':sha(train_path),'confirmation_sha256':sha(conf_path),
        'runner_sha256':sha(Path(__file__)),'python':sys.version,'platform':platform.platform(),
        'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,
        'cpu_count':os.cpu_count(),'cpu_model':platform.processor() or 'NOT_AVAILABLE',
        'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'clock_governor':'NOT_AVAILABLE','energy':'NOT_MEASURED'}
    (out/'run_metadata.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':metrics['status'],'H3':decision,'adequacy_gate':gate,
        'accuracy':{k:v['accuracy'] for k,v in correctness.items()},
        'speed_ratio':speed},sort_keys=True))

if __name__=='__main__':main()
