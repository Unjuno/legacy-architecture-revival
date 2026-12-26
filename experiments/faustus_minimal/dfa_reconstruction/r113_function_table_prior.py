"""R113: predict finite DFA membership tables and use them to rank classical candidates."""
from __future__ import annotations
import argparse, hashlib, importlib.util, itertools, json, math, os, platform, random, resource, statistics, time, warnings
from pathlib import Path
import joblib, numpy as np, sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
from threadpoolctl import threadpool_info, threadpool_limits

HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R110_PATH=HERE.with_name('r110_family_generalization.py')
R110_EXPECTED_SHA256='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
PROTOCOL=ROOT/'research/R113_DFA_FUNCTION_TABLE_PRIOR_PREREGISTRATION_20261226.md'
spec=importlib.util.spec_from_file_location('r110_r113',R110_PATH); r110=importlib.util.module_from_spec(spec); spec.loader.exec_module(r110)
r110.DATASET_SEED=1132026
SEED=1132026; FIT_SEEDS=(17,23,41); TRAIN_N,DEV_N,TEST_N=4096,512,512; K=8
BOOT_DRAWS=10000; BOOT_SEED=113202612

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def assert_frozen_r110():
    if sha(R110_PATH)!=R110_EXPECTED_SHA256: raise SystemExit('frozen R110 grammar/scorer source hash mismatch')

def groups(catalog):
    n=len(catalog)
    for offset in range(10000):
        selected=random.Random(SEED+offset).sample(range(n),TRAIN_N+DEV_N+TEST_N)
        out={'train':sorted(selected[:TRAIN_N]),'dev':sorted(selected[TRAIN_N:TRAIN_N+DEV_N]),'test':sorted(selected[TRAIN_N+DEV_N:])}
        if all(any(catalog[i][2]==family for i in out[split]) for split in out for family in range(6)):
            return out,offset
    raise RuntimeError('could not draw a family-covered split within 10000 deterministic offsets')

def build_data(stage,out,gate=None):
    assert_frozen_r110()
    out=Path(out)
    if out.exists(): raise SystemExit(f'refusing to overwrite {out}')
    gate_obj=None
    if stage=='test':
        gate_obj=json.loads(Path(gate).read_text())
        if gate_obj.get('authorized_test') is not True or gate_obj.get('wrapper_sha256')!=sha(HERE) or gate_obj.get('protocol_sha256')!=sha(PROTOCOL):
            raise SystemExit('test generation refused: false or stale R113 gate')
        audit_path=Path(gate_obj.get('audit_path',''))
        if not audit_path.is_file(): raise SystemExit('test generation refused: independent audit missing')
        audit_report=json.loads(audit_path.read_text())
        if sha(audit_path)!=gate_obj.get('audit_sha256') or audit_report.get('status')!='PASS_R113_DATA_AND_OUTPUT_AUDIT':
            raise SystemExit('test generation refused: independent audit missing or stale')
    grammar=r110.build_catalog(); split,offset=groups(grammar)
    if len(grammar)!=56014: raise SystemExit('unexpected grammar size')
    if stage=='test':
        payload={'status':'R113_TEST_GATED','stage':'test','dataset_seed':SEED,'catalog_size':len(grammar),
                 'sample_offset':offset,'words':list(r110.WORDS),'rows':[r110.make_row(i,'test',grammar) for i in split['test']],
                 'dev_gate_sha256':sha(gate),'wrapper_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
    else:
        payload={'status':'R113_TRAIN_DEV_ONLY','stage':'development','dataset_seed':SEED,'catalog_size':len(grammar),
                 'sample_offset':offset,'words':list(r110.WORDS),'train':[r110.make_row(i,'train',grammar) for i in split['train']],
                 'dev':[r110.make_row(i,'dev',grammar) for i in split['dev']],
                 'wrapper_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL)}
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(payload,separators=(',',':'))+'\n')
    return {'grammar_size':len(grammar),'sample_offset':offset,'train':len(split['train']),'dev':len(split['dev']),'test':'not written' if stage=='dev' else len(split['test'])}

def table_targets(rows,all_table):
    return all_table[np.asarray([r['catalog_index'] for r in rows],dtype=np.int32)].astype(np.float32,copy=False)

def signature(row): return frozenset((int(q),int(y)) for q,y in row['observations'])

def knn_probs(row,train,train_table,k=K):
    sig=signature(row)
    order=sorted(range(len(train)),key=lambda i:(len(sig ^ signature(train[i])),int(train[i]['catalog_index'])))[:k]
    return np.clip(train_table[order].mean(axis=0,dtype=np.float32),1e-6,1-1e-6).astype(np.float32),order

def rank_candidate(ids,probabilities,table,observations):
    unseen=np.ones(len(r110.WORDS),dtype=bool)
    if observations: unseen[[int(q) for q,_ in observations]]=False
    y=table[ids][:,unseen].astype(np.float32,copy=False)
    p=np.clip(probabilities[unseen],1e-6,1-1e-6)
    scores=-(y*np.log(p)[None,:]+(1-y)*np.log1p(-p)[None,:]).sum(axis=1)
    ix=int(np.argmin(scores)); return int(ids[ix]),float(scores[ix])

def summarize_bools(rows,key): return sum(bool(r[key]) for r in rows)

def evaluate(rows,b_outputs,t_probs,knn_prob_rows,catalog,packed):
    transitions,masks,table,positive,full=packed
    target_ids={item[:2]:i for i,item in enumerate(catalog)}
    outputs=[]; tp=np.asarray(t_probs,dtype=np.float32); kp=np.asarray(knn_prob_rows,dtype=np.float32)
    for j,row in enumerate(rows):
        gold=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
        bits=r110.consistent_bits(row,positive,full); ids=list(r110.candidate_indices(bits));
        if not ids: raise RuntimeError(f'no consistent candidate for {row["id"]}')
        aidx=ids[0]; tid=target_ids[gold]
        bdfa=r110.decode_prediction(b_outputs[j]); b_bits=np.asarray([r110.accepts(*bdfa,w) for w in r110.WORDS],dtype=np.uint8)
        true=table[tid]; tprob=tp[j]; kprob=kp[j]
        tbits=(tprob>=0.5).astype(np.uint8); kbits=(kprob>=0.5).astype(np.uint8)
        ct,ct_score=rank_candidate(ids,tprob,table,row['observations']); ck,ck_score=rank_candidate(ids,kprob,table,row['observations'])
        def struct(i): return {'transitions':[int(v) for v in transitions[i]],'accept_mask':int(masks[i])}
        d={'id':row['id'],'catalog_index':int(row['catalog_index']),'candidate_count':len(ids),
           'target_in_candidates':bool(bits&(1<<tid)),'A_index':aidx,'CT_index':ct,'CK_index':ck,
           'CT_score':ct_score,'CK_score':ck_score,'A':struct(aidx),'CT':struct(ct),'CK':struct(ck),
           'B':{'transitions':list(bdfa[0]),'accept_mask':int(bdfa[1])},
           'B_valid':bool(r110.grammar_valid(*bdfa)), 'B_equivalent':bool(r110.equivalent(bdfa,gold)),
           'B_table_accuracy':float((b_bits==true).mean()), 'B_table_exact':bool(np.array_equal(b_bits,true)),
           'T_table_accuracy':float((tbits==true).mean()),'T_table_exact':bool(np.array_equal(tbits,true)),
           'K_table_accuracy':float((kbits==true).mean()),'K_table_exact':bool(np.array_equal(kbits,true)),
           'A_equivalent':bool(r110.equivalent((tuple(transitions[aidx]),int(masks[aidx])),gold)),
           'CT_equivalent':bool(r110.equivalent((tuple(transitions[ct]),int(masks[ct])),gold)),
           'CK_equivalent':bool(r110.equivalent((tuple(transitions[ck]),int(masks[ck])),gold)),
           'T_brier':float(np.mean((tprob.astype(np.float64)-true)**2)),
           'K_brier':float(np.mean((kprob.astype(np.float64)-true)**2)),
           'T_log_loss':float(-np.mean(true*np.log(tprob)+(1-true)*np.log1p(-tprob))),
           'K_log_loss':float(-np.mean(true*np.log(kprob)+(1-true)*np.log1p(-kprob))),
           'T_probabilities':tprob.tolist(),'K_probabilities':kprob.tolist()}
        outputs.append(d)
    return outputs

def arm_summary(rows,arm):
    if arm=='B':
        return {'n':len(rows),'valid':summarize_bools(rows,'B_valid'),'equivalent':summarize_bools(rows,'B_equivalent'),
                'mean_table_accuracy':float(np.mean([r['B_table_accuracy'] for r in rows])),'table_exact':summarize_bools(rows,'B_table_exact')}
    if arm in ('T','K'):
        return {'n':len(rows),'mean_table_accuracy':float(np.mean([r[f'{arm}_table_accuracy'] for r in rows])),
                'table_exact':summarize_bools(rows,f'{arm}_table_exact'),'brier':float(np.mean([r[f'{arm}_brier'] for r in rows])),
                'log_loss':float(np.mean([r[f'{arm}_log_loss'] for r in rows]))}
    return {'n':len(rows),'equivalent':summarize_bools(rows,f'{arm}_equivalent'),'equivalence_rate':summarize_bools(rows,f'{arm}_equivalent')/len(rows)}

def bootstrap_ci(deltas):
    a=np.asarray(deltas,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT_SEED))
    indices=rng.integers(0,len(a),size=(BOOT_DRAWS,len(a)))
    means=a[indices].mean(axis=1)
    return [float(np.quantile(means,.025)),float(np.quantile(means,.975))]

def add_deltas(block,rows):
    for name,left,right in [('T_minus_B_table_accuracy','T_table_accuracy','B_table_accuracy'),
                            ('CT_minus_CK_equivalent','CT_equivalent','CK_equivalent'),
                            ('CT_minus_A_equivalent','CT_equivalent','A_equivalent')]:
        d=[float(r[left])-float(r[right]) for r in rows]
        block[name]={'mean':float(np.mean(d)),'ci95':bootstrap_ci(d),'deltas':d}

def fit_model(X,Y,seed):
    model=MLPRegressor(hidden_layer_sizes=(128,64),activation='relu',solver='adam',alpha=1e-4,
                       batch_size=128,learning_rate_init=1e-3,max_iter=80,early_stopping=False,
                       tol=1e-5,n_iter_no_change=15,random_state=seed)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always',ConvergenceWarning); t=time.perf_counter(); model.fit(X,Y); elapsed=time.perf_counter()-t
    return model,elapsed,[str(w.message) for w in caught]

def execute_dev(data_path,out_dir):
    assert_frozen_r110()
    out=Path(out_dir)
    if out.exists(): raise SystemExit(f'refusing existing result directory {out}')
    data=json.loads(Path(data_path).read_text())
    if data.get('status')!='R113_TRAIN_DEV_ONLY' or data.get('wrapper_sha256')!=sha(HERE) or data.get('protocol_sha256')!=sha(PROTOCOL): raise SystemExit('stale or invalid R113 development data')
    t0=time.perf_counter(); cpu0=resource.getrusage(resource.RUSAGE_SELF); cat0=time.perf_counter(); catalog=r110.build_catalog(); catalog_s=time.perf_counter()-cat0
    tab0=time.perf_counter(); packed=r110.outcome_table(catalog); outcome_s=time.perf_counter()-tab0
    train,dev=data['train'],data['dev']; Xtr=np.stack([r110.encode_row(r) for r in train]); Xdev=np.stack([r110.encode_row(r) for r in dev])
    Ystruct=np.stack([r110.encode_target(r['target']) for r in train]); Ytable=table_targets(train,packed[2])
    train_tables=packed[2][np.asarray([r['catalog_index'] for r in train])]
    knn_dev=np.asarray([knn_probs(row,train,train_tables)[0] for row in dev],dtype=np.float32)
    out.mkdir(parents=True); models_dir=out/'models'; models_dir.mkdir()
    result={'status':'R113_DEV_SCREEN_COMPLETE','protocol_sha256':sha(PROTOCOL),'runner_sha256':sha(HERE),'data_sha256':sha(data_path),
            'r110_runner_sha256':sha(R110_PATH),'registered_commit':os.environ.get('R113_REGISTERED_COMMIT','UNSET'),
            'catalog_size':len(catalog),'catalog_build_seconds':catalog_s,'outcome_table_build_seconds':outcome_s,
            'outcome_table_bytes':int(packed[2].nbytes),'train_n':len(train),'dev_n':len(dev),'k':K,'fit_seeds':list(FIT_SEEDS),
            'knn_train_input_serialized_bytes':len(json.dumps(train,separators=(',',':')).encode()),
            'float32_input_feature_bytes':int(Xtr.nbytes),'knn_train_table_bytes':int(train_tables.nbytes),
            'mlp_table_target_bytes':int(Ytable.nbytes),'per_seed':{},'fit_wall_seconds':{},'dev_timing':{},
            'python':platform.python_version(),'numpy':np.__version__,'scikit_learn':sklearn.__version__,'platform':platform.platform(),
            'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()}
    with threadpool_limits(limits=1):
        result['threadpool_info']=threadpool_info()
        for seed in FIT_SEEDS:
            b,bt,bw=fit_model(Xtr,Ystruct,seed); t,tt,tw=fit_model(Xtr,Ytable,seed)
            bp=b.predict(Xdev); tp=np.clip(t.predict(Xdev),1e-6,1-1e-6).astype(np.float32)
            rows=evaluate(dev,bp,tp,knn_dev,catalog,packed)
            block={'B':arm_summary(rows,'B'),'T':arm_summary(rows,'T'),'K':arm_summary(rows,'K'),
                   'A':arm_summary(rows,'A'),'CT':arm_summary(rows,'CT'),'CK':arm_summary(rows,'CK'),
                   'B_n_iter':int(b.n_iter_),'T_n_iter':int(t.n_iter_),'B_loss':float(b.loss_),'T_loss':float(t.loss_),
                   'B_coefficient_dtype':str(b.coefs_[0].dtype),'T_coefficient_dtype':str(t.coefs_[0].dtype),
                   'B_convergence_warnings':bw,'T_convergence_warnings':tw,'rows':rows}
            add_deltas(block,rows); result['per_seed'][str(seed)]=block
            result['fit_wall_seconds'][str(seed)]={'B_structure':bt,'T_membership_table':tt}
            result['dev_timing'][str(seed)]=time_routes(dev,b,t,train,train_tables,catalog,packed)
            bpath=models_dir/f'b_seed_{seed}.joblib'; tpath=models_dir/f't_seed_{seed}.joblib'
            joblib.dump(b,bpath,compress=0); joblib.dump(t,tpath,compress=0)
            result['per_seed'][str(seed)]['B_model']={'path':str(bpath),'sha256':sha(bpath),'bytes':bpath.stat().st_size}
            result['per_seed'][str(seed)]['T_model']={'path':str(tpath),'sha256':sha(tpath),'bytes':tpath.stat().st_size}
            (out/f'dev_seed_{seed}.json').write_text(json.dumps(result['per_seed'][str(seed)],separators=(',',':'))+'\n')
            now=resource.getrusage(resource.RUSAGE_SELF)
            if now.ru_utime+now.ru_stime-(cpu0.ru_utime+cpu0.ru_stime)>1800 or now.ru_maxrss>1024*1024:
                raise SystemExit('R113 train/development resource cap exceeded; completed seed outputs preserved')
    u=resource.getrusage(resource.RUSAGE_SELF); result['process_cpu_seconds']=(u.ru_utime+u.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime); result['peak_rss_kib']=int(u.ru_maxrss)
    result['phase_wall_seconds']=time.perf_counter()-t0
    rp=out/'dev_results.json'; rp.write_text(json.dumps(result,indent=2)+'\n')
    return result

def authorize_test(data_path,dev_results_path,audit_path,out_path):
    assert_frozen_r110()
    out=Path(out_path)
    if out.exists(): raise SystemExit(f'refusing to overwrite gate {out}')
    data_path=Path(data_path); dev_results_path=Path(dev_results_path); audit_path=Path(audit_path)
    data=json.loads(data_path.read_text()); result=json.loads(dev_results_path.read_text()); audit=json.loads(audit_path.read_text())
    if audit.get('status')!='PASS_R113_DATA_AND_OUTPUT_AUDIT': raise SystemExit('independent R113 audit did not pass')
    if audit.get('data_sha256')!=sha(data_path) or audit.get('dev_results_sha256')!=sha(dev_results_path) or audit.get('runner_sha256')!=sha(HERE) or audit.get('protocol_sha256')!=sha(PROTOCOL): raise SystemExit('independent audit is stale or bound to different source/data/results')
    if result.get('data_sha256')!=sha(data_path) or result.get('runner_sha256')!=sha(HERE) or result.get('protocol_sha256')!=sha(PROTOCOL) or result.get('r110_runner_sha256')!=R110_EXPECTED_SHA256: raise SystemExit('R113 runner/protocol/data binding mismatch')
    if data.get('wrapper_sha256')!=sha(HERE) or data.get('protocol_sha256')!=sha(PROTOCOL): raise SystemExit('R113 train/dev data binding mismatch')
    means={name:statistics.mean(result['per_seed'][str(s)][name]['equivalence_rate'] for s in FIT_SEEDS) for name in ('CT','CK','A')}
    mean_t=statistics.mean(result['per_seed'][str(s)]['T']['mean_table_accuracy'] for s in FIT_SEEDS)
    all_fit=all(str(s) in result['per_seed'] and result['per_seed'][str(s)]['B_n_iter']>0 and result['per_seed'][str(s)]['T_n_iter']>0 for s in FIT_SEEDS)
    resource_ok=result['process_cpu_seconds']<=1800 and result['peak_rss_kib']<=1024*1024
    authorized=all_fit and resource_ok and mean_t>=.90 and means['CT']>=means['CK']
    gate={'status':'R113_DEV_GATE','authorized_test':authorized,
          'reason':'independent audit passed; all fits complete, resource caps pass, mean T table accuracy >=0.90, and mean C-T equivalence >= C-K' if authorized else 'independent audit passed; fixed development authorization condition not met',
          'wrapper_sha256':sha(HERE),'protocol_sha256':sha(PROTOCOL),'data_sha256':sha(data_path),
          'dev_results_sha256':sha(dev_results_path),'audit_path':str(audit_path.resolve()),'audit_sha256':sha(audit_path),
          'all_fits_complete':all_fit,'resource_caps_pass':resource_ok,'mean_T_table_accuracy':mean_t,
          'mean_CT_equivalence':means['CT'],'mean_CK_equivalence':means['CK']}
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(gate,indent=2)+'\n'); return gate

def execute_test(data_path,gate_path,dev_results_path,out_dir):
    assert_frozen_r110()
    t0=time.perf_counter(); cpu0=resource.getrusage(resource.RUSAGE_SELF)
    out=Path(out_dir)
    if out.exists(): raise SystemExit('refusing existing test result directory')
    gate=json.loads(Path(gate_path).read_text()); dev=json.loads(Path(dev_results_path).read_text()); data=json.loads(Path(data_path).read_text())
    if not gate.get('authorized_test') or gate.get('wrapper_sha256')!=sha(HERE) or gate.get('protocol_sha256')!=sha(PROTOCOL): raise SystemExit('invalid/stale R113 test gate')
    if gate.get('dev_results_sha256')!=sha(dev_results_path) or data.get('dev_gate_sha256')!=sha(gate_path): raise SystemExit('test data not bound to development gate')
    if data.get('wrapper_sha256')!=sha(HERE) or data.get('protocol_sha256')!=sha(PROTOCOL) or data.get('status')!='R113_TEST_GATED': raise SystemExit('stale/invalid R113 test data')
    ap=Path(gate['audit_path']); ar=json.loads(ap.read_text())
    if sha(ap)!=gate.get('audit_sha256') or ar.get('status')!='PASS_R113_DATA_AND_OUTPUT_AUDIT': raise SystemExit('independent audit binding invalid')
    catalog=r110.build_catalog(); packed=r110.outcome_table(catalog); rows=data['rows']; train=json.loads(Path(dev_results_path).parent/'train_dev.json').read_text()['train']
    if sha(Path(dev_results_path).parent/'train_dev.json')!=dev['data_sha256']: raise SystemExit('R113 development training data mismatch')
    X=np.stack([r110.encode_row(r) for r in rows]); alltable=packed[2]; train_tables=alltable[np.asarray([r['catalog_index'] for r in train])]
    out.mkdir(parents=True); result={'status':'R113_TEST_SCORED','data_sha256':sha(data_path),'gate_sha256':sha(gate_path),
            'runner_sha256':sha(HERE),'r110_runner_sha256':R110_EXPECTED_SHA256,'protocol_sha256':sha(PROTOCOL),'dev_results_sha256':sha(dev_results_path),'n':len(rows),'per_seed':{},'timing':{},
            'python':platform.python_version(),'numpy':np.__version__,'scikit_learn':sklearn.__version__,'platform':platform.platform(),
            'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count()}
    with threadpool_limits(limits=1):
        for seed in FIT_SEEDS:
            bp=Path(dev_results_path).parent/'models'/f'b_seed_{seed}.joblib'; tp_path=Path(dev_results_path).parent/'models'/f't_seed_{seed}.joblib'
            if sha(bp)!=dev['per_seed'][str(seed)]['B_model']['sha256'] or sha(tp_path)!=dev['per_seed'][str(seed)]['T_model']['sha256']: raise SystemExit('R113 model file hash mismatch')
            b=joblib.load(bp); t=joblib.load(tp_path)
            tp=np.clip(t.predict(X),1e-6,1-1e-6).astype(np.float32)
            kp=np.asarray([knn_probs(row,train,train_tables)[0] for row in rows],dtype=np.float32)
            outputs=evaluate(rows,b.predict(X),tp,kp,catalog,packed); block={'rows':outputs}
            for arm in ('B','T','K','A','CT','CK'): block[arm]=arm_summary(outputs,arm)
            add_deltas(block,outputs); result['per_seed'][str(seed)]=block
            result['timing'][str(seed)]=time_routes(rows,b,t,train,train_tables,catalog,packed)
            (out/f'test_seed_{seed}.json').write_text(json.dumps({'rows':outputs,'timing':result['timing'][str(seed)]},separators=(',',':'))+'\n')
            now=resource.getrusage(resource.RUSAGE_SELF)
            if now.ru_utime+now.ru_stime-(cpu0.ru_utime+cpu0.ru_stime)>1800 or now.ru_maxrss>1024*1024:
                raise SystemExit('R113 test resource cap exceeded; completed seed outputs preserved')
    u=resource.getrusage(resource.RUSAGE_SELF); result['peak_rss_kib']=int(u.ru_maxrss)
    result['process_cpu_seconds']=(u.ru_utime+u.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime); result['phase_wall_seconds']=time.perf_counter()-t0
    p=out/'test_metrics.json'; p.write_text(json.dumps(result,indent=2)+'\n'); return result

def time_routes(rows,b,t,train,train_tables,catalog,packed,rounds=5):
    transitions,masks,table,positive,full=packed
    def a_route(row):
        bits=r110.consistent_bits(row,positive,full); idx=(bits&-bits).bit_length()-1; return idx
    def b_route(row):
        pred=b.predict(r110.encode_row(row)[None,:])[0]; dfa=r110.decode_prediction(pred); return dfa
    def t_route(row): return np.clip(t.predict(r110.encode_row(row)[None,:])[0],1e-6,1-1e-6)
    def k_route(row): return knn_probs(row,train,train_tables)[0]
    def c_route(row,probs):
        ids=list(r110.candidate_indices(r110.consistent_bits(row,positive,full)))
        return rank_candidate(ids,probs,table,row['observations'])[0]
    funcs={'A_candidate':lambda row:a_route(row),'B_structure':lambda row:b_route(row),
           'T_table':lambda row:t_route(row),'K_table':lambda row:k_route(row),
           'CT_table_candidate':lambda row:c_route(row,t_route(row)),
           'CK_knn_candidate':lambda row:c_route(row,k_route(row))}
    raw={name:[] for name in funcs}
    for row in rows[:20]:
        for fn in funcs.values(): fn(row)
    for _ in range(rounds):
        for row in rows:
            for name,fn in funcs.items():
                t0=time.perf_counter_ns(); fn(row); raw[name].append(time.perf_counter_ns()-t0)
    summary={}
    for name,vals in raw.items():
        arr=np.asarray(vals,dtype=np.float64); summary[name]={'samples':len(vals),'median_us':float(np.median(arr)/1000),
            'p95_us':float(np.quantile(arr,.95)/1000),'throughput_per_second':float(1e9/np.mean(arr)),'raw_nanoseconds':vals}
    return summary

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('build-dev'); q.add_argument('--out',required=True)
    q=sub.add_parser('build-test'); q.add_argument('--gate',required=True); q.add_argument('--out',required=True)
    q=sub.add_parser('run-dev'); q.add_argument('--data',required=True); q.add_argument('--out-dir',required=True)
    q=sub.add_parser('authorize-test'); q.add_argument('--data',required=True); q.add_argument('--dev-results',required=True); q.add_argument('--audit',required=True); q.add_argument('--out',required=True)
    q=sub.add_parser('run-test'); q.add_argument('--data',required=True); q.add_argument('--gate',required=True); q.add_argument('--dev-results',required=True); q.add_argument('--out-dir',required=True)
    a=p.parse_args()
    if a.cmd=='build-dev': print(json.dumps(build_data('dev',a.out),indent=2))
    elif a.cmd=='build-test': print(json.dumps(build_data('test',a.out,a.gate),indent=2))
    elif a.cmd=='run-dev':
        result=execute_dev(a.data,a.out_dir); print(json.dumps({'status':result['status'],'dev_results_sha256':sha(Path(a.out_dir)/'dev_results.json')},indent=2))
    elif a.cmd=='authorize-test': print(json.dumps(authorize_test(a.data,a.dev_results,a.audit,a.out),indent=2))
    else:
        result=execute_test(a.data,a.gate,a.dev_results,a.out_dir); print(json.dumps({'status':result['status'],'n':result['n']},indent=2))
if __name__=='__main__': main()
