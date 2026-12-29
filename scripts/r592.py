"""Scale marker propagation without changing the per-source slot budget."""
from pathlib import Path
import sys,json
from r589 import run,tape,summary,collect
from r590 import factory,measure
from r585 import prepare
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions,signature

levels = [8,32,128]
methods = ['late','early']


def fixture(seed,j,n):
    return tape(seed,j,64,n)


def replay(root,number=592,axis='vertices',sizes=levels,make=fixture,validate=None):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert sorted((r['seed'],r['j'],r[axis]) for r in rows)==[
        (s,j,n) for s in range(number*100+1,number*100+9) for j in range(2) for n in sizes]
    assert summary(rows,methods,['late'],'early',axis)==json.loads((root/'report.json').read_text())
    for row in rows:
        seed,j,n = row['seed'],row['j'],row[axis]
        inputs = make(seed,j,n)
        edges,origins,changes = inputs
        graph = prepare(edges)
        assert len(changes)==len(origins)==16
        if validate:
            validate(seed,j,n,inputs)
        else:
            assert len(graph)==n and all(len(v)==64 for v in graph.values())
        out = collect(inputs,'stock')[0]
        counts = dict(seed=seed,j=j)
        counts[axis] = n
        for m in methods:
            observed,_,storage = collect(inputs,m,True,factory)
            assert observed==out and storage==row['sizes'][m]
            assert len(row['times'][m])==3 and all(0<i+u<t for t,i,u in row['times'][m])
            counts[m],observed = measure(inputs,m)
            assert observed==out
        for k,(start,updates,(accepted,proposals)) in enumerate(zip(origins,changes,out,strict=True)):
            if k and not validate:
                assert len({u for u,_,_ in updates})==n//2
                assert len({(u,i//8) for u,i,_ in updates})==len(updates)==n*4
            for u,i,v in updates:
                assert graph[u][i]!=v
                graph[u][i] = v
            expected = independent_accepts(graph,start)
            assert expected=={(m,u,s) for u,entries in accepted for m,s,_ in entries}
            assert independent_collisions(expected)==set(map(signature,proposals))
            assert row['counts'][k]==[len(expected),len(proposals)]
            assert counts['late'][k][0]>=counts['early'][k][0]>=len(expected)
        yield counts


def check(root,*args):
    path = root/'queue.jsonl'
    if path.exists():
        assert list(replay(root,*args))==list(map(json.loads,path.read_text().splitlines()))
    else:
        records = list(replay(root,*args))
        with path.open('x') as f:
            for r in records:
                print(json.dumps(r),file=f)
    print('All graph versions verified')


if __name__=='__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        check(root)
    else:
        run(root,592,methods,['late'],'early',factory,fixture,levels,8,2,3,'vertices')
