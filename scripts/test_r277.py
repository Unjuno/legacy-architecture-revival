"""Independent scalar replay of evidence, eligibility, banks and results."""
import random
import sys
from pathlib import Path
from test_r250 import student
from test_r266 import records, run, count

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import excluded, five_targets


def check(r,extension=None,weights_file=None,w=None):
    key = r['key']
    e = r['evidence']
    target = bytes((*r['gold'][0],r['gold'][1]))
    raw = bytes.fromhex(e['final'])
    assert len(raw)==192
    tables = [raw[i+1:i+12] for i in range(0,192,12)]
    assert len(set(tables))==16
    costs = [0]*16
    assert 48<=len(e['trace'])<=52
    for phase,offset in [('trace',0),('extra',600000000)]:
        rng = random.Random(key+offset)
        if phase=='extra':
            assert costs==sorted(costs)==list(raw[::12])
            assert len(e[phase])==(4 if costs[0]==costs[1] else 0)
        for q,y in e[phase]:
            assert 0<=q<511
            word = bin(q+1)[3:]
            assert run(target,word)^int(rng.random()<.05)==y
            if phase=='extra':
                weights = [19**(max(costs)-c) for c in costs]
                def margin(i):
                    bits = bin(i+1)[3:]
                    return abs(sum(w*(2*run(t,bits)-1) for t,w in zip(tables,weights)))
                assert q==min(range(511),key=margin)
            costs = [c+int(run(t,word)!=y) for t,c in zip(tables,costs)]
    assert costs==e['loss']
    ids = sorted(range(16),key=costs.__getitem__)
    ids = [i for i in ids if costs[i]<=min(costs)+12]
    weights = [19**(costs[ids[-1]]-costs[i]) for i in ids]
    first = tables[ids[0]]
    if 2*weights[0]>sum(weights):
        bank = bytes(2)+first
    else:
        bank = len(ids).to_bytes(2,'little')+sum(weights).to_bytes(8,'little')
        bank += b''.join(tables[i]+w.to_bytes(8,'little') for i,w in zip(ids,weights))
    compiled = student(key,bank)
    assert bank.hex()==r['bank'] and compiled.hex()==r['table']
    assert len(r['ns'])==4 and min(r['ns'])>=0
    assert first.hex()==r['arms']['first']['table']
    if weights_file.exists():
        z = w[-1].copy()
        for q,y in e['trace']+e['extra']:
            z += w[q] if y else -w[q]
        dest = [max(range(5),key=lambda j:z[5*i+j]) for i in range(10)]
        mask = sum(2**i for i in range(5) if z[50+i]>=.5)
        gen = bytes(dest+[mask])
        x = r['arms']['generate']
        assert gen.hex()==x['table']
        reach = {0}
        for _ in range(4):
            reach |= {gen[2*i+b] for i in reach for b in (0,1)}
        assert x['reachable']==(len(reach)==5)
        def score(t):
            return sum(z[5*i+t[i]] for i in range(10))+sum(
                (z[50+i]-.5)*(1 if t[10]&(1<<i) else -1) for i in range(5))
        tied = [t for t,c in zip(tables,costs) if c==min(costs)]
        assert max(tied,key=score).hex()==r['arms']['assist']['table']


        if extension:
            extension(r,tables,costs,score)


def audit(seed0=27701,prior=(),extension=None):
    import numpy as np
    weights_file = Path(sys.argv[1])/'weights.npy'
    if weights_file.exists():
        w = np.load(weights_file,allow_pickle=False)
        assert w.shape==(512,55) and np.isfinite(w).all()
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263','r273','r276',*prior):
        seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
    for name in ('r265','r267','r269','r270'):
        seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/screen.jsonl'))
    rows = records(Path(sys.argv[1])/'runs.jsonl')
    for seed in range(seed0,seed0+3):
        stream = five_targets(seed,seen)
        for i in range(512):
            t,mask = next(stream)
            r = next(rows)
            assert r['key']==seed*10000+i and r['gold']==[list(t),mask]
            check(r,extension,weights_file,w)
    assert next(rows,None) is None
    print('Verified all 1536 builds')


if __name__=='__main__':
    audit()
