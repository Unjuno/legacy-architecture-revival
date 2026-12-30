"""Scale R549 construction on disjoint precedence chains."""
from functools import cache
from itertools import combinations
from pathlib import Path
import json
import math
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t

methods = ('guided','dp','kahn','shuffle')


def chains(n,edges):
    nxt = dict(edges)
    roots = sorted(set(range(n))-set(nxt.values()))
    out = []
    for i in roots:
        row = [i]
        while row[-1] in nxt:
            row.append(nxt[row[-1]])
        out.append(row)
    return out


def weave(rows,rng):
    labels = [i for i,row in enumerate(rows) for _ in row]
    rng.shuffle(labels)
    counts = [0]*len(rows)
    order = []
    for i in labels:
        order.append(rows[i][counts[i]])
        counts[i] += 1
    return tuple(order)


def generate(n,edges,method,rng,weights):
    if method=='shuffle':
        rows = chains(n,edges)
        return [weave(rows,rng) for _ in range(28)],0,0
    pred = [0]*n
    for a,b in edges:
        pred[b] |= 1<<a
    full = (1<<n)-1
    def options(mask):
        return [i for i,p in enumerate(pred) if not mask>>i&1 and not p&~mask]
    @cache
    def count(mask):
        return 1 if mask==full else sum(count(mask|1<<i) for i in options(mask))
    if method=='guided':
        # R502 features with the dimension replacing 8.
        reach = [set() for _ in pred]
        for i,j in edges:
            reach[i].add(j)
        for k in range(n):
            for row in reach:
                if k in row:
                    row.update(reach[k])
        x = []
        for i in range(n):
            before = [j for j in range(n) if i in reach[j]]
            x.append([pred[i].bit_count(),sum(a==i for a,b in edges),len(before),
                      len(reach[i]),sum(len(reach[j]) for j in before),
                      sum(len(reach[j]) for j in reach[i])])
        a,b,c,d = weights
        y = np.maximum(0,np.array(x)/n@a+c)@b+d
        assert np.isfinite(y).all()
        result = []
        for _ in range(4):
            for scores in zip(*(rng.sample(row,7) for row in y.tolist())):
                mask = 0
                order = []
                while mask!=full:
                    i = min(options(mask),key=scores.__getitem__)
                    mask |= 1<<i
                    order.append(i)
                result.append(tuple(order))
        return result,0,0
    total = count(0) if method=='dp' else 0
    tickets = rng.sample(range(total),min(total,28)) if total else range(28)
    result = []
    for ticket in tickets:
        mask = 0
        order = []
        while mask!=full:
            opts = options(mask)
            if total:
                for i in opts:
                    size = count(mask|1<<i)
                    if ticket<size:
                        break
                    ticket -= size
            else:
                i = rng.choice(opts)
            mask |= 1<<i
            order.append(i)
        result.append(tuple(order))
    states = count.cache_info().currsize
    count.cache_clear()
    return result,total,states


def select(pool,qs):
    if len(pool)<=7:
        return pool
    ranks = np.argsort(pool,axis=1)
    i,j = np.array(qs).T
    x = 2*(ranks[:,i]<ranks[:,j]).astype(np.int64)-1
    dots = x@x.T
    gram = dots+(dots*dots-len(qs))//2
    target = gram.sum(axis=1)
    scores = target.copy()
    chosen = []
    for _ in range(7):
        scores[chosen] = -10**12
        k = int(scores.argmax())
        chosen.append(k)
        scores += target-len(pool)*gram[:,k]
    return [pool[i] for i in sorted(chosen)]


def serve(orders,groups,d,qs,reply):
    n = len(d)
    ranks = np.argsort(orders,axis=1)
    bits = ((groups[:,:,None]>>np.arange(n))&1)*d
    winners = (bits@(1<<(n-1-ranks.T))).argmax(axis=1)
    i,j = np.array(qs).T
    answers = (ranks[:,i]<ranks[:,j]).astype(np.int16)
    # Only positions proposed by an order can win a nonempty vote.
    votes = (winners[:,:,None]==winners[:,None,:]).astype(np.int16)
    yes = votes@answers
    total = votes.sum(axis=2)
    no = total[:,:,None]-yes
    gains = yes.max(axis=1)+no.max(axis=1)
    pick = np.column_stack([total.max(axis=1),gains]).argmax(axis=1)
    idx = np.arange(len(groups))
    q = np.maximum(pick-1,0)
    counts = np.where(reply[q,None],yes[idx,:,q],no[idx,:,q])
    counts = np.where(pick[:,None]==0,total,counts)
    # Empty answer branch is impossible for strictly improving questions.
    assert counts.max(axis=1).min()>0
    pos = np.where(counts==counts.max(axis=1,keepdims=True),winners,64).min(axis=1)
    return pick.tolist(),pos.tolist()


def fixture(seed,n,w,trial):
    rng = random.Random(f'{seed}/{n}/{w}/{trial}')
    perm = rng.sample(range(n),n)
    rows = np.array(perm).reshape(w,-1).tolist()
    edges = [(a,b) for row in rows for a,b in zip(row,row[1:])]
    rng.shuffle(edges)
    hidden = weave(rows,rng)
    d = rng.choices([-1,1],k=n)
    groups = np.array([rng.sample(range(1<<n),64) for _ in range(32)])
    return edges,hidden,d,groups


def run_case(seed,n,w,trial,models):
    edges,hidden,d,groups = fixture(seed,n,w,trial)
    rank = np.argsort(hidden)
    bits = ((groups[:,:,None]>>np.arange(n))&1)*d
    truth = (bits[:, :,hidden]@(1<<np.arange(n-1,-1,-1))).argmax(axis=1)
    fit = 54801+(trial+seed)%3
    rng = random.Random(f'jobs/{seed}/{n}/{w}/{trial}')
    results = {}
    for method in rng.sample(methods,len(methods)):
        draw = random.Random(f'{method}/{seed}/{n}/{w}/{trial}')
        start = now()
        orders,total,states = generate(n,edges,method,draw,models[fit])
        pool = sorted(set(orders))
        cid = {i:k for k,row in enumerate(chains(n,edges)) for i in row}
        qs = [(i,j) for i,j in combinations(range(n),2) if cid[i]!=cid[j]]
        chosen = select(pool,qs)
        assert all(sorted(o)==list(range(n)) and all(o.index(i)<o.index(j) for i,j in edges) for o in pool)
        build = now()-start
        if method=='dp':
            assert states==(n//w+1)**w and total==math.factorial(n)//math.factorial(n//w)**w
        reply = np.array([rank[i]<rank[j] for i,j in qs])
        start = now()
        picks,pos = serve(chosen,groups,d,qs,reply)
        elapsed = now()-start
        results[method] = dict(build=build,service=elapsed,states=states,total=total,
                               distinct=len(pool),orders=chosen,picks=picks,pos=pos,
                               hits=int((truth==pos).sum()))
    return dict(seed=seed,n=n,w=w,trial=trial,fit=fit,truth=truth.tolist(),jobs=results)


def summarize(rows):
    cells = {}
    for n in [8,16,24]:
        for w in [2,4,8]:
            jobs = [r['jobs'] for r in rows if r['n']==n and r['w']==w]
            assert len(jobs)==128
            cell = {}
            for name in methods:
                def values(key):
                    return np.array([j[name][key] for j in jobs])
                delta = (values('hits')-np.array([j['guided']['hits'] for j in jobs]))/-32
                radius = t.ppf(.99375,127)*delta.std(ddof=1)/math.sqrt(128)
                ratios = sorted(j[name]['build']/j['guided']['build'] for j in jobs)
                cell[name] = dict(acc=values('hits').mean()/32,distinct=values('distinct').mean(),
                                  build=np.quantile(values('build'),[0,.5,1]).tolist(),
                                  service=np.quantile(values('service'),[0,.5,1]).tolist(),
                                  gap=[delta.mean()-radius,delta.mean(),delta.mean()+radius],
                                  ratio=[ratios[49],np.median(ratios),ratios[78]])
            cells[f'{n}-{w}'] = cell
    gates = {}
    for name in ['dp','shuffle']:
        c = cells['24-8'][name]
        a,b = c['gap'],c['ratio']
        gates[name] = ('PASS' if a[0]>=-.01 and b[0]>=2 else
                       'FAIL' if a[2]<-.01 or b[2]<2 else 'UNCERTAIN')
    return dict(gates=gates,cells=cells)


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    models = {}
    for fit in range(54801,54804):
        with np.load(f'results/r548/{fit}.npz') as f:
            models[fit] = [f[k] for k in f.files]
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(55001,55005):
            for n in [8,16,24]:
                for w in [2,4,8]:
                    for trial in range(32):
                        r = run_case(seed,n,w,trial,models)
                        rows.append(r)
                        print(json.dumps(r,separators=(',',':')),file=f,flush=True)
    report = summarize(rows)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['gates'])


if __name__=='__main__':
    main(Path(sys.argv[1]))
