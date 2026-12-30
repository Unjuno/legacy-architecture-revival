"""Separate logical object accounting from traced session checkpoints."""
import gc
import inspect
import tracemalloc
from r826 import Path,sys,json,builder,panel
from check_r820 import np,truth,independent_collisions,independent_accepts


def objects(run):
    env = inspect.getclosurevars(run).nonlocals
    sources = inspect.getclosurevars(env['sources']).nonlocals
    previous,cache = sources['previous'],env['cache']
    assert cache is sources['cache']
    seen = set()

    def containers(obj):
        if not isinstance(obj,(dict,list,tuple)) or obj==() or id(obj) in seen:
            return 0
        seen.add(id(obj))
        items = obj.values() if isinstance(obj,dict) else obj
        return sys.getsizeof(obj)+sum(map(containers,items))

    index = containers(previous)
    masks = {id(x):x for x in cache.values()}
    keys = sum(map(sys.getsizeof,cache))
    values = sum(map(sys.getsizeof,masks.values()))
    return dict(index=index,cache=sys.getsizeof(cache)+keys+values,keys=keys,
                masks=values,entries=len(cache))


def profile(g,jobs,expected,m):
    gc.collect()
    gc.disable()
    tracemalloc.start()
    try:
        run = builder(g,m)
        built,build_peak = tracemalloc.get_traced_memory()
        excess = 0
        for (o,q),answer in zip(jobs,expected,strict=True):
            before = tracemalloc.get_traced_memory()[0]
            tracemalloc.reset_peak()
            assert run(o,q)==answer
            after,peak = tracemalloc.get_traced_memory()
            excess = max(excess,peak-max(before,after))
    finally:
        tracemalloc.stop()
        gc.enable()
    return dict(built=built,build_peak=build_peak,end=after,excess=excess,**objects(run))


def measure(root):
    with (root/'runs.jsonl').open('x') as f:
        for key,g,jobs in panel(82701):
            expected = []
            for o,q in jobs:
                hits = independent_collisions(independent_accepts(g,o))
                labels = {(t,l) for t,_,_,l in hits}
                expected.append([x in labels for x in q])
                assert expected[-1]==truth(g,o,q)
            row = dict(key=key,jobs=jobs,expected=expected)
            for m in ('unlimited','24'):
                row[m] = profile(g,jobs,expected,m)
            assert row['24']['entries']<=24
            assert row['24']['index']==row['unlimited']['index']
            print(json.dumps(row),file=f,flush=True)


def analyze(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert [r['key'][0] for r in rows]==np.repeat(np.arange(82701,82717),8).tolist()
    ix = np.random.default_rng(827).integers(16,size=(10000,16))
    report = {}
    for m in ('24','unlimited'):
        a = np.array([[r[m]['index'],r[m]['cache']] for r in rows])
        draws = a.reshape(16,8,2).mean(1)[ix].mean(1)
        lo,hi = np.quantile(draws[:,0]/draws.sum(1),[.025,.975])
        report[m] = dict(index_fraction=a[:,0].sum()/a.sum(),ci=[lo,hi],
                         means={k:np.mean([r[m][k] for r in rows]) for k in rows[0][m]})
    report['status'] = 'PASS' if lo>=.7 else 'FAIL' if hi<.7 else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(analyze(root),indent=2),file=f)
