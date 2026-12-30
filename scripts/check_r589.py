"""Replay all graph versions and check nesting plus independent semantics of shapes."""
from pathlib import Path
import json,sys
from r589 import arms,degrees,tape,collect,factory,summary
from r585 import prepare
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions,signature


def audit(root,number=589,methods=arms,controls=('delayed',),target='patch',build=factory,fixture=tape,levels=degrees,streams=8,graphs=8,rounds=3):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert sorted((r['seed'],r['j'],r['degree']) for r in rows)==[
        (s,j,d) for s in range(number*100+1,number*100+1+streams) for j in range(graphs) for d in levels]
    for row in rows:
        seed,j,d = row['seed'],row['j'],row['degree']
        inputs = fixture(seed,j,d)
        edges,batches,changes = inputs
        graph = prepare(edges)
        all_edges,origins,full = fixture(seed,j,64)
        large = prepare(all_edges)
        assert batches==origins and len(batches)==len(changes)==16
        assert len(graph)==8 and all(graph[u]==large[u][:d] for u in range(8))
        baseline = collect(inputs,'stock')[0]
        for m in methods:
            outputs,_,sizes = collect(inputs,m,True,build)
            assert outputs==baseline and sizes==row['sizes'][m]
            assert len(row['times'][m])==rounds and all(0<i+u<t for t,i,u in row['times'][m])
        for k,(start,edits,(items,proposals)) in enumerate(zip(batches,changes,baseline,strict=True)):
            assert edits==[x for x in full[k] if x[1]<d]
            if k:
                assert len({u for u,_,_ in edits})==4
                assert len({(u,i//8) for u,i,_ in edits})==len(edits)==d//2
            for u,i,value in edits:
                assert value!=graph[u][i]
                graph[u][i] = value
            expected = independent_accepts(graph,start)
            assert expected=={(m,u,s) for u,entries in items for m,s,_ in entries}
            assert independent_collisions(expected)==set(map(signature,proposals))
            assert row['counts'][k]==[len(expected),len(proposals)]
    assert summary(rows,methods,controls,target)==json.loads((root/'report.json').read_text())
    print(len(rows)*16,'batches verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
