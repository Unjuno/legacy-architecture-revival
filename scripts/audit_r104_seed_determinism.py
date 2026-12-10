#!/usr/bin/env python3
"""Audit whether R104's registered logistic-regression seeds produce distinct fits.

Uses only saved fit artifacts, fit reports, repository source, and the installed
scikit-learn implementation. It does not read development/confirmation rows,
fit a model, or alter the R104 protocol.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import joblib
import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression

ROOT=Path(__file__).resolve().parents[1]
SEEDS=(17,29,43)
SYSTEMS=('F','B_mean','B_pair')

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()

def equal_array(a,b):
    return bool(np.array_equal(np.asarray(a),np.asarray(b)))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--fit-dir',type=Path,default=ROOT/'results/r104_fit_generation_20261208_attempt002/head_fit_profile_attempt003')
    ap.add_argument('--out',type=Path,default=ROOT/'results/r104_development_20261208_attempt001/seed_determinism_exploratory_attempt005.json')
    a=ap.parse_args(); fit_dir=a.fit_dir; out=a.out
    profile=json.loads((fit_dir/'fit_profile.json').read_text())
    source=ROOT/'experiments/r104_role_aware_pooling/fit_heads.py'
    if profile.get('script_sha256')!=sha(source): raise RuntimeError('fit source hash differs from saved profile')
    if profile.get('onnxruntime') is None: pass
    pairs={}
    for system in SYSTEMS:
        models={seed:joblib.load(fit_dir/f'{system}_seed{seed}.joblib') for seed in SEEDS}
        for aseed,bseed in ((17,29),(17,43),(29,43)):
            rows={}
            for head in ('relation','source_first'):
                left,right=models[aseed][head],models[bseed][head]
                rows[head]={
                    'solver_left':left.solver,'solver_right':right.solver,
                    'random_state_left':left.random_state,'random_state_right':right.random_state,
                    'coef_exact_equal':equal_array(left.coef_,right.coef_),
                    'intercept_exact_equal':equal_array(left.intercept_,right.intercept_),
                    'classes_equal':equal_array(left.classes_,right.classes_),
                    'n_iter_equal':equal_array(left.n_iter_,right.n_iter_),
                }
            pairs[f'{system}:{aseed}-{bseed}']=rows
    doc=LogisticRegression.__doc__ or ''
    random_state_doc=doc[doc.find('random_state'):] if 'random_state' in doc else ''
    path=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/sklearn/linear_model/_logistic.py')
    if not path.exists(): path=Path(__import__('sklearn.linear_model._logistic',fromlist=['__file__']).__file__)
    source_text=path.read_text()
    fit_heads=source.read_text()
    result={
      'status':'EXPLORATORY_SOURCE_AND_FIT_ARTIFACT_AUDIT',
      'confirmation_read':False,'development_rows_read':False,'model_refit':False,'thresholds_changed':False,
      'H':'R104 seed labels may not induce distinct fits because LogisticRegression uses solver=lbfgs and the documented random_state scope excludes lbfgs.',
      'T':'Inspect the frozen fit loop and installed sklearn 1.8.0 implementation/docs; compare saved coefficient, intercept, class and iteration arrays across seeds for F/B-mean/B-pair and both heads.',
      'D':'This is a design audit, not a performance gate. A seed counts as a distinct stochastic replicate only if a registered stochastic mechanism actually depends on it and saved fits differ for reasons consistent with that mechanism.',
      'C':'Exact artifact parity alone could arise from converged optimization on a strongly identified objective; source-level solver behavior is needed to interpret it.',
      'U':'Does not test predictive performance or generalization; deterministic equality applies to this frozen pipeline/configuration and installed numerical stack.',
      'fit_source_sha256':sha(source),'fit_profile_sha256':sha(fit_dir/'fit_profile.json'),
      'saved_fit_source_sha256':profile['script_sha256'],'fit_sha256':profile['fit_sha256'],
      'scikit_learn_version':sklearn.__version__,'sklearn_logistic_source_sha256':hashlib.sha256(source_text.encode()).hexdigest(),
      'random_state_documentation_excerpt':next((line.strip() for line in random_state_doc.splitlines() if "Used when" in line),None),
      'fit_loop_source_excerpt':'for seed in SEEDS:\n    for name,x in [(\'F\',Xf),(\'B_mean\',Xmean),(\'B_pair\',Xpair)]:\n        pair,times,warns=fit_pair(x,x,yrel,ydir,seed)',
      'fit_helper_source_excerpt':'LogisticRegression(C=1.0,max_iter=2000,class_weight=None,solver=\'lbfgs\',random_state=seed)',
      'scikit_learn_documented_random_state_scope':'sag, saga, or liblinear; not lbfgs',
      'comparisons':pairs,
      'interpretation':'The three registered values are stored on estimator objects, but the configured lbfgs solver does not use random_state to shuffle observations or initialize coefficients. The same fit examples, feature matrices and labels are reused for each value, and this solver path starts from zero coefficients. Exact coefficient/intercept equality is therefore expected under this implementation; the three fits are not independent stochastic replications. Previously observed seed-identical predictions should be described as deterministic pipeline behavior, not a failed seed-diversity event. Cluster-bootstrap uncertainty remains conditional on the single deterministic fitted route and does not represent seed variability.'
    }
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists(): raise FileExistsError(out)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'out':str(out),'sha256':sha(out),'version':sklearn.__version__,'pair_count':len(pairs),'all_estimators_exactly_equal_across_seeds':all(v[h]['coef_exact_equal'] and v[h]['intercept_exact_equal'] for v in pairs.values() for h in ('relation','source_first'))},indent=2))
if __name__=='__main__': main()
