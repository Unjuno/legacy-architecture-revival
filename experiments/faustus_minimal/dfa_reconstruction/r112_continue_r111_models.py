"""Exploratory fixed-budget continuation of already-fitted R111 DFA models."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, os, platform, resource, time
from pathlib import Path
import joblib, numpy as np, sklearn
from threadpoolctl import threadpool_info, threadpool_limits

HERE=Path(__file__).resolve(); ROOT=HERE.parents[3]
R110=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py'
spec=importlib.util.spec_from_file_location('r110_r112',R110); r110=importlib.util.module_from_spec(spec); spec.loader.exec_module(r110)
SEEDS=(17,23,41); CHECKPOINTS=(0,20,40,60,80)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()

def metrics(rows, predictions):
    out=[]
    for row, pred in zip(rows,predictions):
        dfa=r110.decode_prediction(pred); gold=(tuple(row['target']['transitions']),row['target']['accept_mask'])
        fit=all(r110.accepts(*dfa,r110.WORDS[int(q)])==y for q,y in row['observations'])
        out.append({'id':row['id'],'transitions':list(dfa[0]),'accept_mask':int(dfa[1]),
                    'valid':bool(r110.grammar_valid(*dfa)),'observed_fit':bool(fit),
                    'equivalent':bool(r110.equivalent(dfa,gold))})
    return {'n':len(out),'valid':sum(x['valid'] for x in out),'observed_fit':sum(x['observed_fit'] for x in out),
            'equivalent':sum(x['equivalent'] for x in out),'rows':out}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--attempt',type=Path,required=True); p.add_argument('--out-dir',type=Path,required=True); a=p.parse_args()
    out=a.out_dir
    if out.exists(): raise SystemExit(f'refusing to overwrite existing directory: {out}')
    if not (a.attempt/'dev_gate.json').exists() or not (a.attempt/'train_dev.json').exists(): raise SystemExit('incomplete R111 attempt')
    manifest=a.attempt/'SHA256SUMS'
    for line in manifest.read_text().splitlines():
        digest, rel=line.split(maxsplit=1); path=ROOT/rel.strip()
        if not path.is_file() or sha(path)!=digest: raise SystemExit(f'R111 archive checksum mismatch: {rel}')
    data_path=a.attempt/'train_dev.json'; dev_path=a.attempt/'dev_results.json'
    data=json.loads(data_path.read_text()); train=data['train']; dev=data['dev']
    dev_results=json.loads(dev_path.read_text())
    if dev_results['data_sha256']!=sha(data_path): raise SystemExit('R111 dev result is not bound to selected task data')
    words=len(data['words']); Xtr=np.stack([r110.encode_row(row) for row in train]); Ytr=np.stack([r110.encode_target(row['target']) for row in train])
    Xdev=np.stack([r110.encode_row(row) for row in dev])
    out.mkdir(parents=True); process0=resource.getrusage(resource.RUSAGE_SELF); t0=time.perf_counter()
    records={'status':'R112_EXPLORATORY_CONTINUATION','test_data_accessed':False,
             'registered_commit':os.environ.get('R112_REGISTERED_COMMIT','UNSET'),'r111_data_sha256':sha(data_path),
             'r111_dev_results_sha256':sha(dev_path),'r112_protocol_sha256':sha(ROOT/'research/R112_R111_MLP_CONTINUATION_DIAGNOSTIC_20261226.md'),
             'runner_sha256':sha(HERE),'r110_runner_sha256':sha(R110),'checkpoints':list(CHECKPOINTS),'per_seed':{},
             'python':platform.python_version(),'numpy':np.__version__,'scikit_learn':sklearn.__version__,
             'platform':platform.platform(),'cpu_model':r110.cpu_model_name(),'visible_cpu_count':os.cpu_count(),
             'checkpoint_wall_seconds':{},'threadpool_info':None}
    with threadpool_limits(limits=1):
        records['threadpool_info']=threadpool_info()
        for seed in SEEDS:
            model_path=a.attempt/'models'/f'seed_{seed}.joblib'; model=joblib.load(model_path)
            source_dev=dev_results['per_seed'][str(seed)]['rows']
            candidate_count={row['id']:row['candidate_count'] for row in source_dev}
            unique_ids={ident for ident,count in candidate_count.items() if count==1}
            block={'initial_model_sha256':sha(model_path),'epochs':{},'original_n_iter':int(model.n_iter_)}
            for step in CHECKPOINTS:
                start=time.perf_counter()
                if step:
                    for _ in range(20): model.partial_fit(Xtr,Ytr)
                records['checkpoint_wall_seconds'].setdefault(str(seed),{})[str(step)]=time.perf_counter()-start
                tr_pred=model.predict(Xtr); dev_pred=model.predict(Xdev)
                tr=metrics(train,tr_pred); dv=metrics(dev,dev_pred)
                block['epochs'][str(step)]={'additional_epochs':step,'total_epochs':int(block['original_n_iter']+step),
                    'samples_seen':int(model.t_),'loss':float(model.loss_),'train':tr,'dev':dv}
                block['epochs'][str(step)]['dev']['unique_candidate_n']=len(unique_ids)
                block['epochs'][str(step)]['dev']['unique_candidate_observed_fit']=sum(x['observed_fit'] for x in dv['rows'] if x['id'] in unique_ids)
                block['epochs'][str(step)]['dev']['unique_candidate_equivalent']=sum(x['equivalent'] for x in dv['rows'] if x['id'] in unique_ids)
            records['per_seed'][str(seed)]=block
    u1=resource.getrusage(resource.RUSAGE_SELF)
    records['wall_seconds']=time.perf_counter()-t0
    records['process_cpu_seconds']=(u1.ru_utime+u1.ru_stime)-(process0.ru_utime+process0.ru_stime)
    records['peak_rss_kib']=int(u1.ru_maxrss)
    (out/'continuation.json').write_text(json.dumps(records,indent=2)+'\n')
    print(json.dumps({'status':records['status'],'wall_seconds':records['wall_seconds'],'process_cpu_seconds':records['process_cpu_seconds'],
                      'per_seed':{s:{e:{k:v for k,v in b['epochs'][e]['dev'].items() if k in ('n','valid','observed_fit','equivalent','unique_candidate_n','unique_candidate_observed_fit','unique_candidate_equivalent')} for e in map(str,CHECKPOINTS)} for s,b in records['per_seed'].items()}},indent=2))

if __name__=='__main__': main()
