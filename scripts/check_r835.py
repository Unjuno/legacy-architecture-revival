"""Reconstruct all versions and compare with independent path enumeration."""
from r835 import Path,sys,json,case,stage,Snapshot,table,arms
from check_r798 import independent_accepts, independent_collisions, np, median
from experiments.faustus_minimal.column_queries import immutable_columns


def expected(g,o,q):
    hits = independent_collisions(independent_accepts(g,o))
    pairs = {(v,name) for v,_,_,name in hits}
    return [x in pairs for x in q]


def replay(seed,i,n,source=case):
    g,o,q,e = source(seed,i)
    h,d = stage(g,e[:n])
    ref = {u:list(row) for u,row in g.items()}
    for u,j,edge in e[:n]:
        ref[u][j] = edge
    assert ref==h
    p = Snapshot(g,table)
    before,after = expected(g,o,q),expected(h,o,q)
    assert p.run(o,q)==before
    index = immutable_columns(h,'hybrid')[0]
    for clone in (True,False):
        child = p.patch(d,clone)
        assert child._channels==index and child.run(o,q)==after
    assert p._channels==immutable_columns(g,'hybrid')[0] and p.run(o,q)==before
    return [before,after]


def describe(x):
    return np.percentile(x,[0,50,100]).tolist()


def contrast(a,b,rss=False):
    ids = np.random.default_rng(836 if rss else 835).integers(16,size=(10000,16))
    x,y = np.array(a),np.array(b)
    def metric(x,y):
        return 1-y/x if rss else x/y
    point = metric(x.mean(),y.mean())
    lo,hi = np.percentile(metric(x[ids].mean(1),y[ids].mean(1)),[2.5,97.5])
    target = .10 if rss else 2
    return [point,lo,hi,'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']


def check(root):
    out = dict(numpy=np.__version__)
    rows = list(map(json.loads,(root/'r835.jsonl').read_text().splitlines()))
    keys = [(s,i,n) for s in range(83501,83517) for i in range(3) for n in (1,32,512)]
    for r,key in zip(rows,keys,strict=True):
        assert (r['seed'],r['i'],r['n'])==key
        before,after = replay(*key)
        assert r['before']==before and r['answers']==dict.fromkeys(arms,after)
        assert all(len(r['ns'][a])==5 and min(r['ns'][a])>0 for a in arms)
    for n in (1,32,512):
        group = [r for r in rows if r['n']==n]
        t = {a:np.array([median(r['ns'][a]) for r in group]).reshape(16,3) for a in arms}
        setup = np.array([r['setup_ns'] for r in group]).reshape(16,3)
        out[n] = dict(ns={a:describe(x) for a,x in t.items()},
                      mean_ns={a:x.mean() for a,x in t.items()},
                      ratio=contrast(t['full'],t['cow']),
                      with_setup=(setup+t['full']).mean()/(setup+t['cow']).mean(),
                      flips=sum(x!=y for r in group for x,y in zip(r['before'],r['answers']['cow'])))
    rows = list(map(json.loads,(root/'r836.jsonl').read_text().splitlines()))
    by = {(r['seed'],r['arm']):r for r in rows}
    assert len(by)==len(rows)==32
    seeds = range(83601,83617)
    for seed in seeds:
        actual = [replay(seed,i,32) for i in range(32)]
        for a in ('full','cow'):
            assert by[seed,a]['answers']==actual
    for key in ('rss_kib','hwm_kib'):
        mem = {a:np.array([[v[key] for v in by[s,a]['samples']] for s in seeds])
               for a in ('full','cow')}
        out[key] = {a:dict(mean=x.mean(0).tolist(),overlap=describe(x[:,2])) for a,x in mem.items()}
        if key=='rss_kib':
            out['saving'] = contrast(mem['full'][:,2],mem['cow'][:,2],True)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
