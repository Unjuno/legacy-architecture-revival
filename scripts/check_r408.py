"""Independent vote expansion, scalar scoring, DFA execution and paired analysis."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r396 import rows,greedy,votes,minimal,equivalent,run




def verify(root):
    nets = {k:np.load(root/f'{k}.npy') for k in range(40801,40804)}
    refs = rows(Path('results/r404'))
    graphs = {tuple(r['gold'][0]) for n in (385,388,389,390,392)
              for r in rows(Path(f'results/r{n}'))}
    assert len(graphs)==1920 and graphs.isdisjoint(tuple(r['gold'][0]) for r in refs)
    for r,ref in zip(rows(root),refs,strict=True):
        key = ref['key']
        assert key==r['key'] and len(r['runs'])==27
        h = next(z for z in ref['runs'] if z['arm']=='H')
        bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
        q,y = np.array(h['trace']).T
        w = np.array([ref['w'][int(i+1).bit_length()-1] for i in q])
        loss = w@(votes(bank)[q]!=y[:,None])
        tables = [bytes(t) for t in bank[loss<=loss.min()+max(ref['w'])]]
        gold = bytes(ref['gold'][0]+[ref['gold'][1]])
        keep = np.flatnonzero(loss<=loss.min()+max(ref['w']))
        errors = votes(bank)[q][:,keep]!=y[:,None]
        features = list(zip(errors[q<127].sum(0),errors[q>=127].sum(0),loss[keep]))
        best = list(keep).index(loss.argmin())
        first = {}
        for i in [best,*range(len(tables))]:
            first.setdefault(features[i],tables[i])
        item = dict(key=key,count=len(tables),oracle=int(gold in tables),
                    reachable=int(gold in first.values()),H=int(equivalent(gold,bytes.fromhex(h['model']))))
        rng = random.Random(key+981000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(run(gold,s) for s in words)
        cache = {}
        for seed,coef in nets.items():
            chosen = dict(C=tables[best])
            for arm,weights in [('P',coef),('N',np.log([1/99,9/91,1]))]:
                scores = [a*weights[0]+b*weights[1]+c*weights[2]/1000 for a,b,c in features]
                order = [best,*range(len(tables))]
                chosen[arm] = tables[next(i for i in order if max(scores)-scores[i]<=1e-10)]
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
