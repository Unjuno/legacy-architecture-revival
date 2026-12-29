"""Relaxed tree optimum with state-local split indistinguishability."""
import json,math,random,sys,time,subprocess,os
from pathlib import Path
from functools import cache
import numpy as np
from scipy.stats import t
from r561 import vector,labels,branches,root,masks


def tasks():
    seen = set()
    for run in [560,561]:
        for line in Path(f'results/r{run}/runs.jsonl').read_text().splitlines():
            r = json.loads(line)
            seen.add(tuple(sorted(r['group'])))
            if run==561:
                yield r
    for seed in range(56201,56205):
        rng = random.Random(seed)
        for j in range(128):
            g = rng.sample(range(64),8)
            while tuple(sorted(g)) in seen:
                g = rng.sample(range(64),8)
            seen.add(tuple(sorted(g)))
            yield dict(group=g,seed=seed,j=j)


def solve(r):
    y = labels(r['group'])
    bits = {x:sum(1<<i for i,v in enumerate(y) if v==x) for x in set(y)}
    witness = []

    @cache
    def features(s):
        keys = {x for x,b in bits.items() if s&b}
        counts = sorted((bits[x]&s).bit_count() for x in keys)
        n = s.bit_count()
        return [n,len(keys),n*math.log2(n)-sum(c*math.log2(c) for c in counts),counts[-1]],keys

    @cache
    def dp(s):
        if features(s)[0][1]==1:
            return 0,0,[]
        keep = {}
        free,limited = [],[]
        for q,a,b in branches(s):
            u,v = dp(a),dp(b)
            value = u[0]+v[0]
            free.append(value)
            key = tuple(vector(q,features(a),features(b)))
            if key not in keep:
                keep[key] = (q,value)
                limited.append(u[1]+v[1])
            elif keep[key][1]!=value and not witness:
                witness.append([s,*keep[key],q,value])
        n = s.bit_count()
        return n+min(free),n+min(limited),[q for q,_ in keep.values()]

    def replay(tree,s):
        if type(tree) is list:
            q,l,h = tree
            assert q in dp(s)[2]
            return s.bit_count()+replay(l,s&masks[q])+replay(h,s&~masks[q])
        assert s&~bits[tree]==0
        return 0

    opt,bound,_ = dp(root)
    assert opt<=bound
    if 'jobs' in r:
        assert opt==r['opt']
        for job in r['jobs'].values():
            assert replay(job['tree'],root)==job['calls']>=bound
    dp.cache_clear()
    features.cache_clear()
    return dict(seed=r['seed'],j=r['j'],group=r['group'],opt=opt,bound=bound,witness=witness)


def report(rows):
    assert len(rows)==512
    d = np.array([(r['bound']-r['opt'])/90 for r in rows])
    rad = t.ppf(.975,511)*d.std(ddof=1)/np.sqrt(512)
    lo,hi = (d.mean()-rad,d.mean()+rad) if d.any() else (0,12*(1-.05**(1/512)))
    return dict(interval=[lo,d.mean(),hi],affected=int(sum(d>0)),
                collision=sum(bool(r['witness']) for r in rows),
                status='PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')


if __name__=='__main__':
    out = Path(sys.argv[1])
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for r in tasks():
            rows.append(solve(r))
            print(json.dumps(rows[-1]),file=f)
    result = dict(replay=report(rows[:512]),fresh=report(rows[512:]))
    print(result)
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'meta.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
        revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
        cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo")),indent=2)+'\n')
