"""Measure cold index projection and verify exactly preserved adjacency lists."""
from r810 import Path,sys,json,np,measure,stream as mixed
from r798 import random,gc,now,answer,acquire,sizes
from check_r802 import replay,median
from experiments.faustus_minimal.reverse_queries import (
    incoming,filtered_incoming,reverse,TRANSITIONS)

arms = ('selected','full','filtered')
indexes = {'full':incoming,'filtered':filtered_incoming}


def stream():
    return mixed(81201,96)


def execute(m,g,o,q,table):
    rules = acquire()
    if m=='selected':
        return answer(g,o,q,rules,m)
    return reverse(indexes[m](g),o,q,rules)


def projection(g):
    full = incoming(g)
    filtered = filtered_incoming(g)
    allowed = {edge for _,edge in TRANSITIONS}
    assert filtered=={key:v for key,v in full.items() if key[1:] in allowed}
    return [sum(map(len,x.values())) for x in (full,filtered)]


def profile(root):
    rng = random.Random(812)
    with (root/'indexes.jsonl').open('x') as f:
        for key,g,_,_ in stream():
            row = dict(key=key,edges=projection(g),full=[],filtered=[])
            gc.disable()
            try:
                for _ in range(5):
                    for m in rng.sample(list(indexes),2):
                        start = now()
                        indexes[m](g)
                        row[m].append(now()-start)
            finally:
                gc.enable()
            print(json.dumps(row),file=f)


def check(root):
    records = replay(root,dict,stream,execute,None,arms)
    rows = list(map(json.loads,(root/'indexes.jsonl').read_text().splitlines()))
    for r,(key,g,_,_) in zip(rows,stream(),strict=True):
        assert r['key']==list(key) and r['edges']==projection(g)
        assert all(len(r[m])==5 and min(r[m])>0 for m in indexes)
    assert len(rows)==256 and len(records)==1024
    times = np.asarray([r[1] for r in records])
    ix = np.random.default_rng(812).integers(16,size=(10000,16))
    draws = times.reshape(16,64,3).mean(1)[ix].mean(1)
    lo,hi = np.quantile(draws[:,2]/draws[:,1],[.025,.975])
    edges = np.sum([r['edges'] for r in rows],axis=0)
    return dict(status='PASS' if hi<=.9 else 'FAIL' if lo>.9 else 'UNCERTAIN',
                ci=[lo,hi],ratio=times[:,2].mean()/times[:,1].mean(),
                mean_us=dict(zip(arms,times.mean(0))),median_us=dict(zip(arms,np.median(times,0))),
                range_us=dict(zip(arms,[[min(x),max(x)] for x in times.T])),
                prefix_us={k:dict(zip(arms,times[i::4].mean(0))) for i,k in enumerate(sizes)},
                index_us={m:np.mean([median(r[m]) for r in rows])/1000 for m in indexes},
                edge_counts=edges.tolist(),retained=edges[1]/edges[0])


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = check(root)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,dict,stream,execute,arms,812)
        profile(root)
