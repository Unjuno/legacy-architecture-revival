"""Optimistic ordered-prefix bound on archived R462 costs."""
from itertools import combinations
import json
from pathlib import Path
import sys
import numpy as np
from mix462 import mixtures


def earliest(bits):
    totals = bits.cumsum(axis=1,dtype=np.uint8)
    second = totals>=2
    return np.where(second[:,-1],second.argmax(axis=1)+1,
                    79+(totals[:,78]>0).astype(int))


def scalar(bits):
    counts = [0,0]
    for i,b in enumerate(bits,1):
        counts[b] += 1
        if counts[0]==79 or counts[1]==2:
            return i
    raise AssertionError


def check(bits):
    assert earliest(bits).tolist()==[scalar(row) for row in bits]


def run():
    cases = [()] + [(i,) for i in range(80)] + list(combinations(range(80),2))
    tests = np.zeros((len(cases),80),'u1')
    for i,cols in enumerate(cases):
        tests[i,list(cols)] = 1
    check(tests)
    src = Path('results/r462')
    groups = json.loads((src/'summary.json').read_text())['units']
    assert [g['seed'] for g in groups]==list(range(46201,46225))
    records = []
    for g in groups:
        seed = g['seed']
        with np.load(src/f'{seed}.npz') as archive:
            for k,x,bits in mixtures(seed):
                check(bits[:100])
                n,r,y = archive[f'A{k}trace'].astype(int).T
                stop = earliest(bits)
                assert ((stop<=n)&(n<=80)&(1<=r)&(r<=n)).all()
                assert np.array_equal(y,bits.sum(axis=1)>=2)
                assert (r<=stop).all()
                a = g[str(k)]['A']
                weight = x[:,2]/10
                work = (n+r*weight).sum()
                assert abs(work-a['actual'])<1e-6
                floor = (stop+weight).sum()
                cpu = max(a['cpu'])
                gap = 2*floor-work
                records.append(dict(seed=seed,k=k,cpu_ns=cpu,work=work,floor=floor,
                                    limit=(cpu/40000+work)/floor,
                                    threshold_ns=cpu/gap if gap>0 else None))
    assert len(records)==72
    result = dict(status='FAIL' if max(v['limit'] for v in records)<2 else 'UNCERTAIN',
                  revision=__import__('subprocess').getoutput('git rev-parse HEAD'),
                  records=records)
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)


if __name__=='__main__':
    run()
