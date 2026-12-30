"""Independent firing and shortlist audit, conditional paired intervals."""
from itertools import combinations,combinations_with_replacement
import json
import math
from pathlib import Path
import sys
import numpy as np
from r665 import save

PAIRS = list(combinations_with_replacement(range(5),2))


def check(runs,k,truth,reverse):
    stats = {a:[] for a in ('match','learned','fitted','oracle','shift')}
    for run in runs:
        fit = run['fits'][k]
        def channel(p):
            m,f = p
            return list(map(math.log,[1-m,m,f,1-f]))
        w = dict(match=[1,0,0,1],learned=fit['learned'],fitted=channel(fit['estimates']),
                 oracle=channel(truth),shift=channel(run['fits'][reverse]['estimates']))
        for j,(target,obs,priority,arms) in enumerate(run['data'][k]):
            other = run['data']['symmetric'][j]
            assert target==other[0] and priority==other[2] and sorted(priority)==list(range(15))
            assert [b for b,y in obs]==[b for b,y in other[1]]
            assert PAIRS[target]==(j//100,j//100)
            active = [set(combinations(bag,2)) for bag,y in obs]
            cells = []
            for pair in PAIRS:
                idx = [3-2*(pair in a)-y for a,(_,y) in zip(active,obs)]
                cells.append([idx.count(i) for i in range(4)])
            for a,weights in w.items():
                top,pick,ns = arms[a]
                scores = [round(sum(v*c for v,c in zip(weights,row)),10) for row in cells]
                assert top==sorted(priority,key=lambda i:-scores[i])[:4]
                assert pick==(top[0] if target==top[0] else top[1])
                stats[a].append([int(target in top[:n]) for n in (1,2,4)]+[ns])
    arrays = {a:np.array(v) for a,v in stats.items()}
    result = {a:dict(hits=v[:,:3].sum(0).tolist(),ns=np.percentile(v[:,3],[0,50,100]).tolist())
              for a,v in arrays.items()}
    if k!='symmetric':
        for a,threshold in [('match',.02),('fitted',-.01)]:
            d = (arrays['learned'][:,1]-arrays[a][:,1]).reshape(25,100)
            rng = np.random.default_rng(69699)
            samples = []
            for _ in range(100):
                idx = rng.integers(100,size=(100,25,100))
                samples.extend(d[np.arange(25)[:,None],idx].mean((1,2)))
            lo,hi = np.percentile(samples,[.625,99.375])
            status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=threshold else
                      'FAIL' if hi<threshold else 'UNCERTAIN')
            result['vs_'+a] = dict(delta=d.mean(),interval=[lo,hi],status=status,
                                   gains=int((d>0).sum()),losses=int((d<0).sum()))
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [json.loads((root/f'{s}.json').read_text()) for s in range(69601,69606)]
    result = {}
    for k,p,rev in [('miss',(.35,.05),'alarm'),('alarm',(.05,.35),'miss'),
                    ('symmetric',(.1,.1),'symmetric')]:
        result[k] = check(runs,k,p,rev)
        print(k,{a:v.get('hits',v) for a,v in result[k].items()})
    save(root/'report.json',result)
