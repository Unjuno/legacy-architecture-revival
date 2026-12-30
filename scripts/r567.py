"""Four-chain entropy synthesis with exact reusable subproblems."""
from itertools import permutations,combinations
from pathlib import Path
from time import perf_counter_ns as now
import random,math,sys,json,subprocess,os
import numpy as np
from scipy.stats import t

chains = list(permutations(range(4)))
methods = ['whole','partial','fresh']


def setup():
    orders = [o for o in permutations(range(8)) if all(o.index(i)<o.index(i+1) for i in range(0,8,2))]
    pairs = [(i,j) for i,j in combinations(range(8),2) if i//2!=j//2]
    masks = [sum(1<<k for k,o in enumerate(orders) if o.index(i)<o.index(j)) for i,j in pairs]
    universe = (1<<len(orders))-1
    # For each XOR, group worlds by the earliest differing field.
    first = [[]]
    for diff in range(1,256):
        bins = [0]*8
        for k,o in enumerate(orders):
            i = next(i for i in o if diff>>i&1)
            bins[i] |= 1<<k
        first.append([(i,b) for i,b in enumerate(bins) if b])
    wins = [[sum(b for i,b in first[x^v] if x>>i&1) for v in range(256)] for x in range(256)]
    log = [0]+[i*math.log2(i) for i in range(1,len(orders)+1)]
    return orders,pairs,masks,universe,wins,log


def relabel(g,p):
    return [sum(((x>>(2*i))&3)<<(2*p[i]) for i in range(4)) for x in g]


def groups(run=567):
    seen = set()
    for seed in [56700]+list(range(run*100+1,run*100+5)):
        rng = random.Random(seed)
        for j in range(128):
            while True:
                g = rng.sample(range(256),8)
                key = min(tuple(sorted(relabel(g,p))) for p in chains)
                if key not in seen:
                    seen.add(key)
                    break
            yield seed,j,g


def partition(g,ctx):
    _,_,_,full,wins,_ = ctx
    result = {}
    for x in g:
        live = full
        for v in g:
            if x!=v:
                live &= wins[x][v]
        if live:
            result[live] = x
    return result


def translate(tree,mapping):
    if type(tree) is int:
        return mapping[tree]
    q,a,b = tree
    return [q,translate(a,mapping),translate(b,mapping)]


def moves(state,parts,ctx):
    _,_,masks,_,_,log = ctx
    for q,m in enumerate(masks):
        a = state&m
        if not a or a==state:
            continue
        b = state^a
        left = sorted((x&a).bit_count() for x in parts)
        right = sorted((x&b).bit_count() for x in parts)
        score = log[a.bit_count()]-sum(log[k] for k in left)+(
                log[b.bit_count()]-sum(log[k] for k in right))
        yield q,a,b,score,left,right


def greedy(state,parts,ctx):
    return min(moves(state,parts,ctx),key=lambda x:x[3])[:3]


def synth(g,ctx,mode,lib,train=False,choose=greedy):
    hits = [0,0]
    def visit(state,parts):
        if len(parts)==1:
            return next(iter(parts.values()))
        cache = mode=='partial' or (mode=='whole' and state==ctx[3])
        if cache:
            key = tuple(sorted(parts))
            slots = [parts[x] for x in key]
            if key in lib:
                hits[int(state!=ctx[3])] += 1
                return translate(lib[key],slots)
        q,a,b = choose(state,parts,ctx)
        def child(s):
            return visit(s,{x&s:v for x,v in parts.items() if x&s})
        tree = [q,child(a),child(b)]
        if train and cache:
            lib[key] = translate(tree,{x:i for i,x in enumerate(slots)})
        return tree
    return visit(ctx[3],partition(g,ctx)),hits


def execute(tree,k,ctx):
    while type(tree) is list:
        tree = tree[1 if ctx[2][tree[0]]>>k&1 else 2]
    return tree


def calls(tree,state,ctx):
    if type(tree) is int:
        return 0
    q,a,b = tree
    m = ctx[2][q]
    return state.bit_count()+calls(a,state&m,ctx)+calls(b,state&~m,ctx)


def report(rows,meta,arms=methods):
    assert len(rows)==512
    totals,stats = {},{}
    for m in arms:
        js = [r['jobs'][m] for r in rows]
        totals[m] = np.array([j['build_ns']+j['run_ns'] for j in js])+(meta['setup_ns']+meta[m]['ns'])/10000
        v = dict(total_ns=totals[m].mean(),calls=np.mean([j['calls']/2520 for j in js]),
                 hit_tasks=[sum(j['hits'][i]>0 for j in js) for i in range(2)])
        for key in ['build_ns','run_ns']:
            a = [j[key] for j in js]
            v[key] = [min(a),float(np.median(a)),max(a),np.mean(a)]
        stats[m] = v
    delta = .95*totals[arms[0]]-totals[arms[1]]
    rad = t.ppf(.975,511)*delta.std(ddof=1)/np.sqrt(512)
    return dict(stats=stats,interval_ns=[delta.mean()-rad,delta.mean(),delta.mean()+rad],
                status='PASS' if delta.mean()-rad>=0 else 'FAIL' if delta.mean()+rad<0 else 'UNCERTAIN')


def train(data,ctx,m):
    lib = {}
    if m!='fresh':
        for _,_,g in data:
            for p in chains:
                synth(relabel(g,p),ctx,m,lib,True)
    return lib,greedy


def run(out,number=567,arms=methods,trainer=train,draw=groups,summarize=report):
    out.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    data = list(draw(number))
    start = now()
    ctx = setup()
    meta['setup_ns'] = now()-start
    libs = {}
    for m in arms:
        start = now()
        lib,choose = trainer(data[:128],ctx,m)
        meta[m] = dict(ns=now()-start,entries=len(lib))
        if hasattr(choose,"counts"):
            meta[m]["counts"] = choose.counts
        libs[m] = lib,choose
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (out/'runs.jsonl').open('x') as f:
        for seed,j,g in data[128:]:
            rng = random.Random(f'{seed}/{j}')
            ks = rng.sample(range(2520),90)
            jobs = {}
            for m in rng.sample(arms,len(arms)):
                lib,choose = libs[m]
                start = now()
                tree,hits = synth(g,ctx,m,lib,choose=choose)
                mid = now()
                answers = [execute(tree,k,ctx) for k in ks]
                end = now()
                jobs[m] = dict(tree=tree,hits=hits,calls=calls(tree,ctx[3],ctx),build_ns=mid-start,run_ns=end-mid)
                assert len(answers)==90
            rows.append(dict(seed=seed,j=j,group=g,jobs=jobs))
            print(json.dumps(rows[-1]),file=f)
    result = summarize(rows,meta,arms)
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
