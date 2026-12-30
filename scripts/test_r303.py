"""Independent counts, pair refinement, losses and ordered shortlist checks."""
import json
from math import comb, factorial
from pathlib import Path
import sys

# Subtract labelled machines with a smaller reachable component.
accessible = {}
for n in range(1,7):
    accessible[n] = n**(2*n)-sum(comb(n-1,k-1)*accessible[k]*n**(2*(n-k))
                                  for k in range(1,n))


def check(raw,n,trace):
    width = 2*n+2
    assert len(raw)==1024*width
    prev = b''
    for offset in range(0,len(raw),width):
        row = raw[offset:offset+width]
        assert row>prev
        prev = row
        t,mask = row[1:-1],row[-1]
        seen = [0]
        for i in seen:
            for v in t[2*i:2*i+2]:
                if v not in seen:
                    seen.append(v)
        assert seen==list(range(n)) and 0<mask<(1<<n)-1
        labels = [(mask>>i)&1 for i in seen]
        for _ in range(n-2):
            pairs = [(labels[i],labels[t[2*i]],labels[t[2*i+1]]) for i in seen]
            labels = [pairs.index(x) for x in pairs]
        assert len(set(labels))==n
        errors = 0
        for q,y in trace:
            state = 0
            for bit in bin(q+1)[3:]:
                state = t[2*state+int(bit)]
            errors += ((mask>>state)&1)!=y
        assert errors==row[0]


if __name__=='__main__':
    with open('results/r300/tasks.jsonl') as f:
        traces = {r['key']:r['trace'] for r in map(json.loads,f)}
    checked = {}
    with (Path(sys.argv[1])/'runs.jsonl').open() as src:
        for r in map(json.loads,src):
            key,mode = r['key'],r['mode']
            assert (key,mode) not in checked
            raw = bytes.fromhex(r['rows'])
            n = 5 if mode=='R' else int(mode)
            if mode!='R':
                assert r['graphs']*factorial(n-1)==accessible[n]
            check(raw,n,traces[key])
            checked[key,mode] = raw
    for seed in range(30001,30004):
        for i in range(12):
            k = seed*1000+i
            assert checked[k,'R']==checked[k,'5']
        for mode in '46':
            assert (seed*1000,mode) in checked
    assert len(checked)==78
    print('79872 scored rows checked, 36 identical ordered shortlists')
