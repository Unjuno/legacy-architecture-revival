"""Independent vote expansion, scalar scoring, DFA execution and paired analysis."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r396 import rows,greedy,votes,minimal,equivalent,run
from check_r397 import inputs
from check_r401 import rank


def verify(root):
    nets = {}
    for seed in range(39701,39704):
        with np.load(f'results/r400/{seed}M-40.npz') as f:
            nets[seed] = tuple(f.values())
    refs = rows(Path('results/r404'))
    graphs = {tuple(r['gold'][0]) for n in (385,388,389,390,392)
              for r in rows(Path(f'results/r{n}'))}
    assert len(graphs)==1920 and graphs.isdisjoint(tuple(r['gold'][0]) for r in refs)
    for r,ref in zip(rows(root),refs,strict=True):
        key = ref['key']
        assert key==r['key'] and len(r['runs'])==36
        h = next(z for z in ref['runs'] if z['arm']=='H')
        bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
        q,y = np.array(h['trace']).T
        w = np.array([ref['w'][int(i+1).bit_length()-1] for i in q])
        loss = w@(votes(bank)[q]!=y[:,None])
        tables = [bytes(t) for t in bank[loss<=loss.min()+max(ref['w'])]]
        gold = bytes(ref['gold'][0]+[ref['gold'][1]])
        _,p = inputs(ref)
        chosen = dict(C=bytes(bank[loss.argmin()]),Q=tables[rank(tables,p)])
        item = dict(key=key,count=len(tables),oracle=int(gold in tables),
                    H=int(equivalent(gold,bytes.fromhex(h['model']))))
        rng = random.Random(key+981000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(run(gold,s) for s in words)
        cache = {}
        for seed,(a,b,c,d) in nets.items():
            x = np.r_[np.zeros(511),np.array(ref['w'])/5000,p]
            prob = 1/(1+np.exp(-(np.maximum(x@a+c,0)@b+d)))
            chosen.update(L=tables[rank(tables,prob)],D=greedy(prob))
            for arm,t in chosen.items():
                trials = [z for z in r['runs'] if z[0]==seed and z[2]==arm]
                assert [z[1] for z in trials]==[0,1,2]
                if t not in cache:
                    cache[t] = bytes(run(t,s) for s in words)
                labels = cache[t]
                assert all(z[3:5]==[t.hex(),labels.hex()] for z in trials),(key,arm,seed)
                item.setdefault(arm,[]).append(dict(exact=int(equivalent(gold,t)),
                    correct=sum(a==b for a,b in zip(labels,truth)),minimal=int(minimal(t)),
                    outside=int(t not in tables),build=int(np.median([z[5] for z in trials])),
                    execute=int(np.median([z[6] for z in trials]))))
        yield item


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open('x') as out:
        for row in verify(root):
            print(json.dumps(row),file=out)
