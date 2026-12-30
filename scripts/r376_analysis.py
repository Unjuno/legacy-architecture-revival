"""R376 paired accuracy and construction latency, including setup."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    setup = json.loads((root/'meta.json').read_text())['setup']
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    assert len(rows)==384
    ix = np.random.default_rng(376).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    cal = np.array([r.get('cal',0) for r in rows])
    stats = {}
    times,acc,exact = {},{},{}
    for a in 'AM':
        group = [r[a] for r in rows]
        trials = np.array([[z['total'] for z in r['samples']] for r in group])
        waits = np.array([[sum(z['wait_ns']) for z in r['samples']] for r in group])
        rounds = [w for r in group for z in r['samples'] for w in z['wait_ns']]
        exact[a] = np.array([int(z['exact']) for z in group])
        acc[a] = np.array([z['correct'] for z in group])/128
        times[a] = np.median(trials,axis=1)+cal
        residual = np.median(trials-waits,axis=1)+cal
        by_seed = [dict(seed=37601+i,exact=int(e.sum()),accuracy=u.mean(),local_ns=t.sum())
                   for i,(e,u,t) in enumerate(zip(*(np.split(v,3) for v in (exact[a],acc[a],times[a]))))]
        stats[a] = dict(exact=int(exact[a].sum()),accuracy=acc[a].mean(),by_seed=by_seed,
            total_ns=times[a].sum()+setup,residual_ns=residual.sum()+setup,
            trials_ns_min_median_max=np.percentile(trials,[0,50,100]).tolist(),
            rounds_ns_min_median_max=np.percentile(rounds,[0,50,100]).tolist(),
            replicate_total_ns=(trials.sum(0)+cal.sum()+setup).tolist())

    def boot(v):
        return v.reshape(24,16).sum(1)[ix].sum((1,2))

    def decide(point,draws,margin):
        lo,hi = np.quantile(draws,[.0125,.9875])
        status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                  'FAIL' if hi<margin else 'UNCERTAIN')
        return dict(point=point,lo=lo,hi=hi,status=status)

    diff = acc['M']-acc['A']
    e = exact['M']-exact['A']
    tests = dict(accuracy=decide(diff.mean(),boot(diff)/384,-.01),
                 speed=decide(stats['A']['total_ns']/stats['M']['total_ns'],
                              (boot(times['A'])+setup)/(boot(times['M'])+setup),2))
    states = {x['status'] for x in tests.values()}
    return dict(arms=stats,tests=tests,exact_gains=int(sum(e>0)),exact_losses=int(sum(e<0)),
                exact_same=int(sum(e==0)),joint='FAIL' if 'FAIL' in states else
                'PASS' if states=={'PASS'} else 'UNCERTAIN')


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
