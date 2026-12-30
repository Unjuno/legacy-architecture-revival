"""Match reverse and forward relation buckets."""
from r800 import (Path,sys,json,random,gc,now,acquire,cases,truth,sizes,answer,
                  incoming,reverse,independent_collisions,independent_accepts,analyze)
from experiments.faustus_minimal.indexed_forward import outgoing,forward

arms = ['selected','reverse','forward','cold_r','cold_f']


def run(root,checking):
    rng = random.Random(801)
    rows = []
    with (root/'runs.jsonl').open('r' if checking else 'x') as f:
        for key,g,o,q in cases(range(80101,80117)):
            expected = truth(g,o,q)
            back,ahead = incoming(g),outgoing(g)
            methods = dict(selected=lambda:answer(g,o,inputs,acquire(),'selected'),
                           reverse=lambda:reverse(back,o,inputs,acquire()),
                           forward=lambda:forward(ahead,o,inputs,acquire()),
                           cold_r=lambda:reverse(incoming(g),o,inputs,acquire()),
                           cold_f=lambda:forward(outgoing(g),o,inputs,acquire()))
            if checking:
                row = json.loads(next(f))
                assert row['key']==list(key) and row['queries']==list(map(list,q))
                assert row['origins']=={str(i):x for i,x in o.items()}
                hits = independent_collisions(independent_accepts(g,o))
                labels = {(t,l) for t,_,_,l in hits}
                assert row['expected']==expected==[x in labels for x in q]
                for k in sizes:
                    inputs = q[:k]
                    for m in arms:
                        assert methods[m]()==expected[:k]
                        assert len(row[str(k)][m])==5 and min(row[str(k)][m])>0
                rows.append(row)
                continue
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
                            out = methods[m]()
                            dt = now()-start
                        finally:
                            gc.enable()
                        assert out==expected[:k]
                        row[k][m].append(dt)
                        del out
            print(json.dumps(row),file=f,flush=True)
        if checking:
            assert not f.read()
            report = analyze(rows,arms,'forward',801)
            lo,hi = report[1]['arms']['reverse']['ci']
            report['status'] = 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'
            with (root/'summary.json').open('x') as output:
                print(json.dumps(report,indent=2),file=output)


if __name__=='__main__':
    run(Path(sys.argv[1]),'--check' in sys.argv)
