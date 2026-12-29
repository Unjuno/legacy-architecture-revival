"""Canonicalize a winner partition and reorient pair tests."""
from itertools import permutations
from pathlib import Path
from time import perf_counter_ns as now
import os,sys,json,random,subprocess
import numpy as np
from scipy.stats import t
from r560 import orders,pairs
from r563 import labels,partition,generate,execute,exact,instantiate,tasks


def maps():
    index = {o:k for k,o in enumerate(orders)}
    result = []
    for p in permutations(range(3)):
        f = [2*p[i//2]+i%2 for i in range(6)]
        indices = [index[tuple(f[i] for i in o)] for o in orders]
        tests = [(pairs.index(tuple(sorted((f[i],f[j])))),f[i]>f[j]) for i,j in pairs]
        result.append((indices,tests))
    return result


def encode(y,transforms):
    if transforms is None:
        return (*partition(y),None)
    return min(((*partition([y[i] for i in idx]),tests) for idx,tests in transforms),
               key=lambda v:v[0])


def restore(tree,slots,tests):
    if tests is None:
        return instantiate(tree,slots)
    if type(tree) is int:
        return slots[tree]
    q,a,b = tree
    k,flip = tests[q]
    if flip:
        a,b = b,a
    return [k,restore(a,slots,tests),restore(b,slots,tests)]


def build(g,method,libs,encoder=labels):
    y = encoder(g)
    if method=='entropy':
        return generate(y),False
    lib,transforms = libs[method]
    key,slots,tests = encode(y,transforms)
    if key in lib:
        return restore(lib[key],slots,tests),True
    return generate(y),False


def groups(run=564):
    seen = {tuple(sorted(r['group'])) for r in tasks()}
    for n in [560]+list(range(563,run)):
        seen.update(tuple(sorted(json.loads(line)['group'])) for line in
                    Path(f'results/r{n}/runs.jsonl').read_text().splitlines())
    for seed in range(run*100+1,run*100+5):
        rng = random.Random(seed)
        for j in range(128):
            g = rng.sample(range(64),8)
            while tuple(sorted(g)) in seen:
                g = rng.sample(range(64),8)
            seen.add(tuple(sorted(g)))
            yield seed,j,g


def report(rows,meta,methods,delay=0):
    assert len(rows)==512
    stats = {}
    total = {}
    for m in methods:
        jobs = [r['jobs'][m] for r in rows]
        stats[m] = dict(hits=sum(j['hit'] for j in jobs),calls=np.mean([j['calls']/90 for j in jobs]))
        for k in ('build_ns','run90_ns'):
            a = [j[k] for j in jobs]
            stats[m][k] = [min(a),float(np.median(a)),max(a),np.mean(a)]
        total[m] = np.array([j['build_ns']+j['run90_ns']+delay*j['calls'] for j in jobs])+meta.get(m,{}).get('ns',0)/10000
        stats[m]['total_ns'] = total[m].mean()
    a,b = methods[:2]
    delta = .95*total[a]-total[b]
    rad = t.ppf(.975,511)*delta.std(ddof=1)/np.sqrt(512)
    jobs = [r['jobs'] for r in rows]
    lost = sum(j[b]['calls']>j[a]['calls'] for j in jobs)
    return dict(stats=stats,interval_ns=[delta.mean()-rad,delta.mean(),delta.mean()+rad],
                extra_nontrivial=sum(j[b]['hit'] and not j[a]['hit'] and j[b]['calls']>0 for j in jobs),
                improved=sum(j[b]['calls']<j[a]['calls'] for j in jobs),lost=lost,
                status='FAIL' if lost or delta.mean()+rad<0 else 'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')


def run(out,number=564,prepare=None):
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    training = [json.loads(line)['group'] for line in Path('results/r560/runs.jsonl').read_text().splitlines()]
    libs = {}
    methods = ['direct','canonical','entropy']
    encoders = dict.fromkeys(methods,labels)
    if prepare:
        methods = ['entropy','canonical','scalar']
        start = now()
        packed = prepare()
        elapsed = now()-start
        meta['entropy'] = dict(ns=elapsed)
        meta['table_ns'] = elapsed
        encoders = dict(entropy=packed,canonical=packed,scalar=labels)
    if number==566:
        methods = ['greedy','canonical','entropy']
        encoders['greedy'] = packed
    for m in methods:
        if m=='entropy':
            continue
        start = now()
        transforms = maps() if m!='direct' else None
        lib = {}
        for g in training:
            key,_,_ = encode(encoders[m](g),transforms)
            if key not in lib:
                lib[key] = generate(key) if m=='greedy' else exact(key)
        elapsed = now()-start
        if m in ('canonical','greedy') and prepare:
            elapsed += meta['table_ns']
        blob = json.dumps({k.hex():v for k,v in lib.items()},separators=(',',':')).encode()
        meta[m] = dict(ns=elapsed,size=len(lib),bytes=len(blob))
        (out/(m+'.json')).write_bytes(blob)
        libs[m] = lib,transforms
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for seed,j,g in groups(number):
            jobs = {}
            for m in random.Random(f'{seed}:{j}').sample(methods,len(methods)):
                start = now()
                tree,hit = build(g,m,libs,encoders[m])
                mid = now()
                answers = [execute(tree,k) for k in range(90)]
                end = now()
                jobs[m] = dict(tree=tree,hit=hit,calls=sum(v for _,v in answers),build_ns=mid-start,run90_ns=end-mid)
            rows.append(dict(seed=seed,j=j,group=g,jobs=jobs))
            print(json.dumps(rows[-1]),file=f)
    result = report(rows,meta,methods)
    if number==566:
        result = dict(local=result,primary=report(rows,meta,methods,1000000))
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
