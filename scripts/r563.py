"""Retrieve a complete comparison tree by canonical winner partition."""
from functools import cache
from pathlib import Path
from time import perf_counter_ns as now
import json,random,sys,os,subprocess
import numpy as np
from scipy.stats import t
from r561 import labels,generate,execute,ids,branches,root
from r562 import tasks


def partition(y):
    slots = {}
    key = bytes(slots.setdefault(x,len(slots)) for x in y)
    return key,list(slots)


def exact(y):
    @cache
    def solve(s):
        x = y[(s&-s).bit_length()-1]
        if all(y[i]==x for i in ids(s)):
            return 0,x
        def choice(q,a,b):
            u,l = solve(a)
            v,h = solve(b)
            return s.bit_count()+u+v,[q,l,h]
        return min(choice(*m) for m in branches(s))
    tree = solve(root)[1]
    solve.cache_clear()
    return tree


def instantiate(tree,slots):
    if type(tree) is int:
        return slots[tree]
    return [tree[0],instantiate(tree[1],slots),instantiate(tree[2],slots)]


def build(g,method,libs):
    y = labels(g)
    if method=='exact':
        return exact(y)
    if method=='entropy':
        return generate(y)
    key,slots = partition(y)
    if key in libs[method]:
        return instantiate(libs[method][key],slots)
    return generate(y)


def groups():
    seen = {tuple(sorted(r['group'])) for r in tasks()}
    seen.update(tuple(sorted(json.loads(line)['group'])) for line in Path('results/r560/runs.jsonl').read_text().splitlines())
    for seed in range(56301,56305):
        rng = random.Random(seed)
        for j in range(128):
            g = rng.sample(range(64),8)
            while tuple(sorted(g)) in seen:
                g = rng.sample(range(64),8)
            seen.add(tuple(sorted(g)))
            yield seed,j,g


def report(rows):
    assert len(rows)==512
    gap = np.array([(j['entropy']['calls']-j['library']['calls'])/90 for j in (r['jobs'] for r in rows)])
    rad = t.ppf(.975,511)*gap.std(ddof=1)/np.sqrt(512)
    result = dict(interval=[gap.mean()-rad,gap.mean(),gap.mean()+rad],improved=int(sum(gap>0)),
                  status='PASS' if gap.mean()-rad>=.02 else 'FAIL' if gap.mean()+rad<.02 else 'UNCERTAIN')
    for name,subset in [('all',rows),('hits',[r for r in rows if r['hit']]),('miss',[r for r in rows if not r['hit']])]:
        stats = dict(n=len(subset))
        if subset:
            for m in rows[0]['jobs']:
                jobs = [r['jobs'][m] for r in subset]
                stats[m] = dict(mean=np.mean([j['calls']/90 for j in jobs]))
                for k in ('build_ns','run90_ns'):
                    v = [j[k] for j in jobs]
                    stats[m][k] = [min(v),float(np.median(v)),max(v),np.mean(v)]
        result[name] = stats
    return result


def run(out):
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    training = [json.loads(line)['group'] for line in Path('results/r560/runs.jsonl').read_text().splitlines()]
    libs = {}
    for method,fn in [('greedy_cache',generate),('library',exact)]:
        start = now()
        lib = {}
        for g in training:
            key,_ = partition(labels(g))
            if key not in lib:
                lib[key] = fn(key)
        elapsed = now()-start
        blob = json.dumps({k.hex():v for k,v in lib.items()},separators=(',',':')).encode()
        meta[method] = dict(ns=elapsed,size=len(lib),bytes=len(blob))
        (out/(method+'.json')).write_bytes(blob)
        libs[method] = lib
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for seed,j,g in groups():
            jobs = {}
            for m in random.Random(f'{seed}:{j}').sample(['library','entropy','greedy_cache','exact'],4):
                start = now()
                tree = build(g,m,libs)
                mid = now()
                answers = [execute(tree,k) for k in range(90)]
                end = now()
                jobs[m] = dict(tree=tree,calls=sum(v for _,v in answers),build_ns=mid-start,run90_ns=end-mid)
            rows.append(dict(seed=seed,j=j,group=g,hit=partition(labels(g))[0] in libs['library'],jobs=jobs))
            print(json.dumps(rows[-1]),file=f)
    (out/'report.json').write_text(json.dumps(report(rows),indent=2)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
