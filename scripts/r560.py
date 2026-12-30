"""Expected exact decision cost over uniformly interleaved chains."""
from itertools import permutations,combinations
from functools import cache
from pathlib import Path
import json,random,sys,subprocess,os,time
import numpy as np
from scipy.stats import t

orders = [o for o in permutations(range(6)) if all(o.index(i)<o.index(i+1) for i in (0,2,4))]
pairs = [(i,j) for i,j in combinations(range(6),2) if i//2!=j//2]
masks = [sum(1<<k for k,o in enumerate(orders) if o.index(i)<o.index(j)) for i,j in pairs]
root = (1<<90)-1


@cache
def branches(state):
    return [(q,state&m,state&~m) for q,m in enumerate(masks) if state&m and state&~m]


@cache
def closure(state):
    pred = [0,1,0,4,0,16]
    succ = [2,0,8,0,32,0]
    for (i,j),m in zip(pairs,masks):
        if state&m and state&~m:
            continue
        a,b = (i,j) if state&m else (j,i)
        pred[b] |= 1<<a
        succ[a] |= 1<<b
    return pred,sorted(range(6),key=lambda i:(pred[i].bit_count(),-succ[i].bit_count()))


def action(group,order,pred):
    w = max(group,key=lambda x:tuple(x>>i&1 for i in order))
    for i in order:
        if w>>i&1:
            continue
        for x in group:
            if x>>i&1 and not (x^w)&pred[i]:
                j = next(k for k in order if (x^w)>>k&1)
                assert w>>j&1
                return pairs.index(tuple(sorted((i,j))))


def evaluate(group):
    labels = [max(group,key=lambda x:tuple(x>>i&1 for i in o)) for o in orders]
    leaves = {x:sum(1<<k for k,v in enumerate(labels) if v==x) for x in group}

    def terminal(s):
        return not s&~leaves[labels[(s&-s).bit_length()-1]]

    @cache
    def cost(s):
        if terminal(s):
            return 0
        return s.bit_count()+min(cost(a)+cost(b) for _,a,b in branches(s))

    def repeat(s):
        p,o = closure(s)
        q = action(group,o,p)
        assert (q is None)==terminal(s)
        if q is None:
            return 0
        assert s&masks[q] and s&~masks[q]
        return s.bit_count()+repeat(s&masks[q])+repeat(s&~masks[q])

    p,o = closure(root)
    q = action(group,o,p)
    allowed = sorted({action(group,e,p) for e in orders}) if q is not None else []
    costs = [90+cost(m)+cost(root^m) for m in masks] if allowed else []
    result = dict(group=group,q=q,allowed=allowed,costs=costs,repeat=repeat(root),
                  first=costs[q] if allowed else 0,best=min((costs[k] for k in allowed),default=0),
                  opt=cost(root))
    cost.cache_clear()
    return result


def summary(rows):
    assert len(rows)==512
    means = {k:np.mean([r[k] for r in rows])/90 for k in ['repeat','first','best','opt']}
    delta = np.array([(r['first']-r['best'])/90 for r in rows])
    rad = t.ppf(.975,511)*delta.std(ddof=1)/np.sqrt(512)
    return dict(means=means,improved=int(sum(delta>0)),interval=[delta.mean()-rad,delta.mean()+rad],
                status='PASS' if delta.mean()-rad>=.05 else 'FAIL' if delta.mean()+rad<.05 else 'UNCERTAIN')


if __name__=='__main__':
    out = Path(sys.argv[1])
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for seed in range(56001,56005):
            rng = random.Random(seed)
            for j in range(128):
                r = dict(seed=seed,j=j,**evaluate(rng.sample(range(64),8)))
                rows.append(r)
                print(json.dumps(r),file=f)
    report = summary(rows)
    print(report)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'meta.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
        revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
        cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo")),indent=2)+'\n')
