"""Exhaustive R177 bank and global optimum check for each R390 task."""
import ctypes as ct
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r384 import audit
from r384_analysis import report


def verify(root,library,*,compact=False,integrated=False,panel400=False,panel404=False,panel410=False):
    assert not integrated or compact
    first = 41001 if panel410 else 40401 if panel404 else 40001 if panel400 else 39501 if integrated else 39201 if compact else 39001
    lib = ct.CDLL(library)
    lib.init367.restype = None
    lib.init367()
    lib.check367.argtypes = lib.top381.argtypes = [ct.c_void_p]*3
    keep = np.ones(160675,np.uint8)
    bank = np.empty((1024,12),np.uint8)
    winner = np.empty(11,np.uint8)
    prior = set()
    for n in ([385,388,389,390,392,395,400,404] if panel410 else [385,388,389,390,392,395,400] if panel404 else [385,388,389,390,392,395] if panel400 else [385,388,389,390,392] if integrated else [385,388,389,390] if compact else [385,388,389]):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz') as f:
            prior.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    runs = json.loads((root/'meta.json').read_text())['runs']
    assert len(runs)==27 and {(r['seed'],r['arm'],r['rep']) for r in runs}=={
        (seed,a,i) for seed in range(first,first+3) for a in 'BHS' for i in range(3)}
    stats = audit(root,fresh=True,first_seed=first,shared=48)
    for s in stats.values():
        s.update(skipped=0,equalities=0)
    with gzip.open(root/'tasks.jsonl.gz') as f, (root/'bounds.jsonl').open('x') as out:
        for r in map(json.loads,f):
            assert tuple(r['gold'][0]) not in prior
            ref = next(z for z in r['runs'] if z['arm']=='B')
            trace = np.array(ref['trace'],np.int32)
            weights = np.array([r['w'][(q+1).bit_length()-1] for q,_ in ref['trace']],np.int32)
            assert weights.min()>0
            assert lib.top381(keep.ctypes.data,trace.ctypes.data,bank.ctypes.data)==1024
            assert bank.tobytes().hex()==r['pool']
            cost = lib.check367(trace.ctypes.data,weights.ctypes.data,winner.ctypes.data)
            d = int(bank[-1,0])
            bounds = dict(B=-1,S=d*min(r['w']),H=int(sum(sorted(weights[:36])[:d])))
            assert bounds['H']>=bounds['S']
            if compact:
                bounds['S'] = bounds['H']
                dense = next(t for t in r['runs'] if t['arm']=='S')
            for z in r['runs']:
                a = z['arm']
                assert z['trace']==ref['trace'] and z['labels']==ref['labels']
                assert cost==z['cost'] and winner.tobytes().hex()==z['model']
                skip = bounds[a]>z['upper']
                if compact and a!='B':
                    assert z['visits']==dense['visits']<=ref['visits']
                    assert (z['visits']==0)==skip
                    assert z['leaves']==dense['leaves']
                else:
                    assert z['visits']==(0 if skip else ref['visits'])
                if not z['rep']:
                    stats[a]['skipped']+=skip
                    stats[a]['equalities']+=bounds[a]==z['upper']
            print(json.dumps(dict(key=r['key'],d=d,bounds=bounds,upper=ref['upper'],cost=cost)),file=out)
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = verify(root,sys.argv[2])
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    summary = report(root,seed=390,saving=.5,time_only=True)
    summary['equivalence'] = 'PASS'
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
