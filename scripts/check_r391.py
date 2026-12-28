"""Compare all replays to the exhaustively verified R390 baseline."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r384 import audit


def read(root):
    with gzip.open(root/'tasks.jsonl.gz') as src:
        return list(map(json.loads,src))


def check(root):
    rows = read(root)
    stats = audit(root,fresh=True,first_seed=39001,shared=48)
    for row,old in zip(rows,read(Path('results/r390')),strict=True):
        assert all(row[k]==old[k] for k in ('key','gold','w','pool'))
        ref = {z['arm']:z for z in old['runs']}
        for z in row['runs']:
            assert all(z[k]==ref['B'][k] for k in
                       ('model','trace','cost','labels','correct','exact','index','upper'))
            if z['arm']=='H':
                assert z['visits']<=ref['H']['visits']
                assert bool(z['visits'])==bool(ref['H']['visits'])
            else:
                assert z['visits']==ref[{'S':'B','B':'H'}[z['arm']]]['visits']
    runs = json.loads((root/'meta.json').read_text())['runs']
    assert len(runs)==27 and {(r['seed'],r['arm'],r['rep']) for r in runs}=={
        (seed,a,i) for seed in range(39001,39004) for a in 'BHS' for i in range(3)}
    ix = np.random.default_rng(391).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    draws = {}
    for a,s in stats.items():
        workers = sorted((w for w in runs if w['arm']==a),key=lambda w:(w['seed'],w['rep']))
        setup = np.array([w['setup_ns'] for w in workers]).reshape(3,3)
        base = np.median(setup,axis=1).sum()
        trials = [[z for z in r['runs'] if z['arm']==a] for r in rows]
        times = {k:np.array([[z[k] for z in group] for group in trials])
                 for k in ('total','visits','build','retrieval','selection','execute')}
        med = {k:np.median(v,axis=1) for k,v in times.items()}
        s.update(peak_kib=[w['peak_kib'] for w in workers],setup_ns=base,
                 searches=int(np.count_nonzero(med['visits'])),
                 replica_ns=(times['total'].sum(0)+setup.sum(0)).tolist(),
                 stage_ns_or_counts={k:v.sum() for k,v in med.items()})
        for k in ('total','visits'):
            overhead = base if k=='total' else 0
            s[k] = med[k].sum()+overhead
            draws[a,k] = med[k].reshape(24,16).sum(1)[ix].sum((1,2))+overhead
    result = dict(arms=stats,equivalence='PASS')
    for k,target in [('total',.05),('visits',.10)]:
        assert draws['B',k].min()>0
        lo,hi = np.quantile(1-draws['H',k]/draws['B',k],[.0125,.9875])
        result[k] = dict(saving=1-stats['H'][k]/stats['B'][k],lo=lo,hi=hi,
                         status='UNCERTAIN' if lo==hi else 'PASS' if lo>=target else
                                'FAIL' if hi<target else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(result,indent=2),file=out)
