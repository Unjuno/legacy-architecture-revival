"""Run R799 or independently check a saved run with --check."""
from r798 import Path,sys,json,random,gc,now,acquire,cases,truth,sizes,label_map
from experiments.faustus_minimal.boolean_queries import ACCEPT,restrict,propagate_bits,collision
from check_r798 import analyze,independent_collisions,independent_accepts

arms = ['shape','combined']


def build(mode):
    rules = label_map(acquire())
    states = {name:s for s,names in ACCEPT.items() for name in names}
    if mode=='shape':
        plans = {x:restrict({x}) for x in states}
    else:
        assert mode=='combined'
        plan = restrict(set(states))

    def run(g,o,q):
        cache = {}
        if mode=='combined':
            shared = propagate_bits(g,o,plan)

        def read(t,x):
            if mode=='combined':
                return shared.get((t,states[x]),0)
            if x not in cache:
                cache[x] = propagate_bits(g,o,plans[x])
            return cache[x].get((t,states[x]),0)

        result = []
        for t,label in q:
            a,b = rules[label]
            result.append(collision(read(t,a),read(t,b)))
        return result
    return run


def stream():
    return cases(range(79901,79917))


def measure(f):
    rng = random.Random(799)
    for key,g,o,q in stream():
        if key[1:]==(0,8,2):
            runners,setup = {},{}
            for m in rng.sample(arms,2):
                start = now()
                runners[m] = build(m)
                setup[m] = now()-start
        expected = truth(g,o,q)
        row = dict(key=key,queries=q,origins=o,expected=expected,setup_ns=setup)
        gc.collect()
        for k in rng.sample(sizes,len(sizes)):
            inputs = q[:k]
            row[k] = {m:[] for m in arms}
            for _ in range(5):
                for m in rng.sample(arms,2):
                    gc.disable()
                    try:
                        start = now()
                        out = runners[m](g,o,inputs)
                        dt = now()-start
                    finally:
                        gc.enable()
                    assert out==expected[:k]
                    row[k][m].append(dt)
                    del out
        print(json.dumps(row),file=f,flush=True)


def check(rows):
    for i,(r,(key,g,o,q)) in enumerate(zip(rows,stream(),strict=True)):
        assert r['key']==list(key) and r['queries']==list(map(list,q))
        assert r['origins']=={str(i):x for i,x in o.items()}
        expected = {(t,l) for t,_,_,l in independent_collisions(independent_accepts(g,o))}
        assert r['expected']==truth(g,o,q)==[x in expected for x in q]
        assert r['setup_ns']==rows[i-i%16]['setup_ns']
        for m in arms:
            run = build(m)
            for k in sizes:
                assert run(g,o,q[:k])==r['expected'][:k]
                assert len(r[str(k)][m])==5 and min(r[str(k)][m])>0
    warm = analyze(rows,arms,'shape',799)
    for r in rows:
        for k in sizes:
            for m in arms:
                r[str(k)][m] = [x+r['setup_ns'][m]/16 for x in r[str(k)][m]]
    lo,hi = warm[6]['arms']['combined']['ci']
    return dict(warm=warm,charged=analyze(rows,arms,'shape',799),
                status='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    raw = root/'runs.jsonl'
    if '--check' in sys.argv:
        report = check(list(map(json.loads,raw.read_text().splitlines())))
        with (root/'summary.json').open('x') as f:
            print(json.dumps(report,indent=2),file=f)
    else:
        with raw.open('x') as f:
            measure(f)
