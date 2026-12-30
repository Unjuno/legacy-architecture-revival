"""Measure reverse traversal with and without building the incoming index."""
from r798 import Path,sys,json,random,gc,now,acquire,cases,truth,sizes,answer
from experiments.faustus_minimal.reverse_queries import incoming,reverse
from check_r798 import analyze,independent_collisions,independent_accepts,np,median

arms = ['combined','selected','cold','supplied','index']


def stream():
    return cases(range(80001,80017))


def execute(m,g,o,q,index):
    if m=='index':
        return incoming(g)
    table = acquire()
    if m in ('cold','supplied'):
        return reverse(incoming(g) if m=='cold' else index,o,q,table)
    return answer(g,o,q,table,m)


def measure(f):
    rng = random.Random(800)
    for key,g,o,q in stream():
        expected = truth(g,o,q)
        index = incoming(g)
        row = dict(key=key,queries=q,origins=o,expected=expected)
        gc.collect()
        for k in rng.sample(sizes,len(sizes)):
            inputs = q[:k]
            row[k] = {m:[] for m in arms}
            for _ in range(5):
                for m in rng.sample(arms,len(arms)):
                    gc.disable()
                    try:
                        start = now()
                        out = execute(m,g,o,inputs,index)
                        dt = now()-start
                    finally:
                        gc.enable()
                    assert out==(index if m=='index' else expected[:k])
                    row[k][m].append(dt)
                    del out
        print(json.dumps(row),file=f,flush=True)


def check(rows):
    for r,(key,g,o,q) in zip(rows,stream(),strict=True):
        assert r['key']==list(key) and r['queries']==list(map(list,q))
        assert r['origins']=={str(i):x for i,x in o.items()}
        expected = {(t,l) for t,_,_,l in independent_collisions(independent_accepts(g,o))}
        assert r['expected']==truth(g,o,q)==[x in expected for x in q]
        for k in sizes:
            for m in arms:
                assert len(r[str(k)][m])==5 and min(r[str(k)][m])>0
                if m!='index':
                    assert execute(m,g,o,q[:k],incoming(g))==r['expected'][:k]
    report = analyze(rows,arms,'selected',800)
    ix = np.random.default_rng(800).integers(16,size=(10000,16))
    for k in sizes:
        t = np.array([[median(r[str(k)][m]) for r in rows] for m in arms[:3]])
        a,b,c = t.reshape(3,16,16).mean(2)
        ratio = c[ix].mean(1)/np.minimum(a[ix].mean(1),b[ix].mean(1))
        report[k]['cold_best'] = dict(ratio=c.mean()/min(a.mean(),b.mean()),
                                       ci=np.quantile(ratio,[.025,.975]).tolist())
    lo,hi = report[1]['cold_best']['ci']
    report['status'] = 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'
    return report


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
