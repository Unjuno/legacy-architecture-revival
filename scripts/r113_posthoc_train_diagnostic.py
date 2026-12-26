#!/usr/bin/env python3
"""Post-hoc R113 train-only diagnostic; never opens confirmation data."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, time
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / 'experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py'
spec = importlib.util.spec_from_file_location('r113_train_diag', RUNNER)
r113 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r113)

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--data',required=True,type=Path)
    ap.add_argument('--models',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    if args.out.exists(): raise SystemExit(f'refusing existing output {args.out}')
    data=json.loads(args.data.read_text())
    if data.get('status')!='R113_TRAIN_DEV_ONLY': raise SystemExit('expected train/dev only payload')
    train,dev=data['train'],data['dev']
    t0=time.perf_counter(); catalog=r113.r110.build_catalog(); packed=r113.r110.outcome_table(catalog)
    train_targets=r113.table_targets(train,packed[2]).astype(bool)
    dev_targets=r113.table_targets(dev,packed[2]).astype(bool)
    majority=(train_targets.mean(axis=0)>=.5)
    seeds={}
    X=np.stack([r113.r110.encode_row(row) for row in train])
    with threadpool_limits(limits=1):
        for seed in r113.FIT_SEEDS:
            bpath=args.models/f'b_seed_{seed}.joblib'; tpath=args.models/f't_seed_{seed}.joblib'
            record={'model_sha256':{'B':sha(bpath),'T':sha(tpath)}}
            b=joblib.load(bpath); t=joblib.load(tpath)
            bp=b.predict(X); tp=np.clip(t.predict(X),1e-6,1-1e-6)
            bvalid=beq=bexact=0; bacc=[]; tacc=[]; texact=0
            for i,(row,pred,truth) in enumerate(zip(train,bp,train_targets)):
                dfa=r113.r110.decode_prediction(pred)
                target=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
                bvalid+=int(r113.r110.grammar_valid(*dfa))
                beq+=int(r113.r110.equivalent(dfa,target))
                bexact+=int(dfa==target)
                bacc.append(float(np.mean([r113.r110.accepts(*dfa,w)==r113.r110.accepts(*target,w) for w in r113.r110.WORDS])))
                bits=tp[i]>=.5
                tacc.append(float(np.mean(bits==truth)))
                texact+=int(np.array_equal(bits,truth))
            record.update({'n':len(train),'B_valid_n':bvalid,'B_equivalent_n':beq,'B_canonical_exact_n':bexact,
                           'B_membership_accuracy':float(np.mean(bacc)),'T_membership_accuracy':float(np.mean(tacc)),
                           'T_exact_table_n':texact})
            seeds[str(seed)]=record
    output={'status':'POSTHOC_TRAIN_RESUBSTITUTION_AND_MAJORITY_DIAGNOSTIC',
            'scope':'R113 training rows used to fit the saved B/T models; per-string majority is fitted on train and scored on viewed dev',
            'data_sha256':sha(args.data),'runner_sha256':sha(RUNNER),'train_n':len(train),'dev_n':len(dev),
            'seeds':seeds,
            'per_word_majority':{'train_resub_accuracy':float(np.mean(majority==train_targets)),
                                 'dev_accuracy':float(np.mean(majority==dev_targets)),
                                 'train_positive_bit_rate':float(train_targets.mean()),
                                 'dev_positive_bit_rate':float(dev_targets.mean()),
                                 'per_word_train_rate_range':[float(train_targets.mean(axis=0).min()),float(train_targets.mean(axis=0).max())]},
            'elapsed_seconds':time.perf_counter()-t0,
            'limits':['post-hoc, not preregistered','training numbers are resubstitution, not held-out evidence','development set was already viewed','no test data accessed','no model retraining, tuning, or threshold selection']}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))
if __name__=='__main__': main()
