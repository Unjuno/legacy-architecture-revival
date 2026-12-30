"""Population occupancy laws and hidden-prior transfer."""
from collections import Counter
from itertools import permutations
from math import comb,log
from r856 import (Path,sys,json,random,clock,subprocess,task,grammar,
                  compile_lanes,bind,lanes,infer,acquire,np)

weights = ((1,1,3,4,15,16),(1,1,1,9,10,18))


def laws(w):
    counts = {(0,)*6:1}
    result = {}
    for n in range(1,8):
        step = Counter()
        for c,v in counts.items():
            for j,b in enumerate(w):
                step[c[:j]+(c[j]+1,)+c[j+1:]] += v*b
        counts = step
        grouped = Counter()
        for c,v in counts.items():
            grouped[tuple(sorted(c))] += v
        assert sum(grouped.values())==40**n
        result[n] = grouped
    return result


def draw(rng,f,n):
    w = list(weights[f])
    rng.shuffle(w)
    return rng.choices(range(1,7),weights=w,k=n)


def train(seed,f):
    rng = random.Random(f'{seed}/{f}/train')
    hist = Counter()
    for _ in range(1024):
        y = draw(rng,f,7)
        hist[tuple(sorted(y.count(k) for k in range(1,7)))] += 1
    return hist


def inputs(seed,f):
    rng = random.Random(f'{seed}/{f}/test')
    universe = sorted(grammar(12))
    for _ in range(16):
        ks = draw(rng,f,12)
        z = []
        for k in ks:
            row = [0]*5
            for d in rng.sample(range(1,6),3):
                row[d-1] = 1 if d>=k else -1
            z.append(row)
        x,_,_ = task(rng,12,48)
        yield ks,z,x,rng.sample(universe,175)


def run(root):
    start = clock()
    a,b = map(laws,weights)
    assert all(a[n]==b[n] for n in (1,2,3)) and a[4]!=b[4]
    census = {n:[[key,a[n][key],b[n][key]] for key in sorted(a[n])] for n in a}
    (root/'laws.json').write_text(json.dumps(census,indent=2))
    rates = [sum(i**4 for i in w)/40**4 for w in weights]
    priors = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    base = compile_lanes(grammar(12))
    meta = dict(setup_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                fourth=rates,versions=[sys.version,np.__version__])
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    with (root/'runs.jsonl').open('x') as dest:
        for seed in range(85801,85865):
            for f in range(2):
                hist = train(seed,f)
                start = clock()
                score = sum(v*log(b[7][c]/a[7][c]) for c,v in hist.items())
                fourth = sum(v*sum(comb(i,4) for i in c) for c,v in hist.items())/(1024*35)
                row = dict(seed=seed,f=f,hist=sorted(hist.items()),score=score,
                           likelihood=int(score>0),fourth=min(range(2),key=lambda j:abs(fourth-rates[j])),
                           select_ns=clock()-start,tasks=[])
                for ks,z,x,q in inputs(seed,f):
                    r = dict(ks=ks,z=z,x=x,q=q)
                    for arm in ('A','B','mid'):
                        start = clock()
                        rules = acquire('mid',z,None) if arm=='mid' else infer(z,priors[int(arm=='B')])
                        made = clock()
                        mask = lanes(x,bytes(len(x)),q,bind(base,rules,12))
                        r[arm] = [rules,mask,made-start,clock()-made]
                    row['tasks'].append(r)
                print(json.dumps(row),file=dest)
    # Selected strategies index the precomputed A/B outputs for paired scoring.


if __name__=='__main__':
    run(Path(sys.argv[1]))
