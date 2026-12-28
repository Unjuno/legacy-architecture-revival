"""Matched acquisition budgets, per-task medians and historical offline charges."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root,cycle=377):
    meta = json.loads((root/'meta.json').read_text())
    fits = json.loads(Path('results/r339/meta.json').read_text())['fits']
    prior = sum(z[k] for z in fits for k in ('data','prep','fit'))
    assert len(fits)==len(meta['load'])==3
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    assert len(rows)==384
    cal = np.array([r.get('cal',0) for r in rows])
    ix = np.random.default_rng(cycle).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8

    def boot(v):
        return v.reshape(24,16).sum(1)[ix].sum((1,2))

    stats,draws,acc,exact = {},{},{},{}
    for a in {377:'MBNH',378:'MNJST',379:'MCTL'}[cycle]:
        group = [r[a] for r in rows]
        setup = meta['binding_ns']
        if a in 'MBCL':
            setup += meta['catalogue_ns']
        if a in 'NJSL':
            setup += sum(meta['load'])
        if cycle in (378,379) and a!='M':
            setup += sum(meta['length_ns'])
        if a in 'JST':
            setup += sum(meta['templates_ns'])
        offline = prior if a in 'NJSL' else 0
        if a=='T':
            offline = sum(z['data'] for z in fits)
        trials = {k:np.array([[z[k] for z in r['samples']] for r in group])
                  for k in ('total','supply','build','execute')}
        waits = np.array([[sum(z['wait_ns']) for z in r['samples']] for r in group])
        exact[a] = np.array([int(z['exact']) for z in group])
        acc[a] = np.array([z['correct'] for z in group])/128
        local = np.median(trials['total'],axis=1)+cal
        total = local.sum()+setup
        draws[a] = boot(local)+setup
        by_seed = [dict(seed=cycle*100+1+i,exact=int(e.sum()),accuracy=u.mean(),local_ns=t.sum())
                   for i,(e,u,t) in enumerate(zip(*(np.split(v,3) for v in (exact[a],acc[a],local))))]
        stats[a] = dict(exact=int(exact[a].sum()),accuracy=acc[a].mean(),by_seed=by_seed,
            reuse_ns=total,prior_ns=offline,full_ns=total+offline,setup_ns=setup,
            residual_ns=np.median(trials['total']-waits,axis=1).sum()+cal.sum()+setup,
            supply_less_wait_ns=np.median(trials['supply']-waits,axis=1).sum(),
            solver_ns=np.median(trials['build'],axis=1).sum(),
            execution_ns=np.median(trials['execute'],axis=1).sum(),
            long_queries=sum(q>=127 for r in group for q,y in r['trace'][36:]),
            trials_ns_min_median_max=np.percentile(trials['total'],[0,50,100]).tolist(),
            replicate_total_ns=(trials['total'].sum(0)+cal.sum()+setup).tolist())

    def decide(point,samples,margin):
        lo,hi = np.quantile(samples,[.006,.994] if cycle in (377,379) else [.005,.995])
        status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                  'FAIL' if hi<margin else 'UNCERTAIN')
        return dict(point=point,lo=lo,hi=hi,status=status)

    tests = {}
    if cycle==379:
        switches = {}
        for a,b in ('CT','LC','LM'):
            diff = exact[a]-exact[b]
            switches[a+'-'+b] = dict(gains=int(sum(diff>0)),losses=int(sum(diff<0)),unchanged=int(sum(diff==0)))
            if b!='M':
                tests['exact_'+a+'-'+b] = decide(diff.mean(),boot(diff)/384,.05)
        diff = acc['L']-acc['M']
        tests['accuracy_L-M'] = decide(diff.mean(),boot(diff)/384,-.01)
        tests['reuse_savings'] = decide(1-stats['L']['reuse_ns']/stats['M']['reuse_ns'],
                                        1-draws['L']/draws['M'],.10)
        return dict(arms=stats,tests=tests,exact_changes=switches)
    if cycle==378:
        switches = {}
        for a in 'STNM':
            diff = exact['J']-exact[a]
            switches[a] = dict(gains=int(sum(diff>0)),losses=int(sum(diff<0)),unchanged=int(sum(diff==0)))
            if a!='M':
                tests['exact_J-'+a] = decide(diff.mean(),boot(diff)/384,.05)
        diff = acc['J']-acc['M']
        tests['accuracy_J-M'] = decide(diff.mean(),boot(diff)/384,-.01)
        tests['reuse_savings'] = decide(1-stats['J']['reuse_ns']/stats['M']['reuse_ns'],
                                        1-draws['J']/draws['M'],.10)
        return dict(arms=stats,tests=tests,joint_pattern_exact_changes=switches)
    for name,x,baseline,margin in [('exact',exact,'H',.05),('accuracy',acc,'M',-.01)]:
        diff = x['N']-x[baseline]
        tests[name] = decide(diff.mean(),boot(diff)/384,margin)
    for name,charge,margin in [('reuse',0,.10),('full',prior,0)]:
        tests[name] = decide(1-(stats['N']['reuse_ns']+charge)/stats['M']['reuse_ns'],
                             1-(draws['N']+charge)/draws['M'],margin)
    switches = {}
    for a in 'MBH':
        e = exact['N']-exact[a]
        switches[a] = dict(gains=int(sum(e>0)),losses=int(sum(e<0)),unchanged=int(sum(e==0)))
    return dict(arms=stats,tests=tests,neural_exact_changes=switches)


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
