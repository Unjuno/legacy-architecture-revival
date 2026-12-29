"""Rebuild graph versions for independent path and proposal checks."""
from pathlib import Path
import sys,json
from r585 import prepare,tape,collect,arms,policy,describe,bind,propose_collisions
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions,signature


def audit(root,number=585,methods=arms,controls=('stock','clear'),target='local',factory=policy,primary=1,summarize=describe):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert [(r['seed'],r['j'],r['edits']) for r in sorted(rows,key=lambda r:(r['seed'],r['j'],r['edits']))]==[
        (s,j,e) for s in range(number*100+1,number*100+9) for j in range(16) for e in (1,8)]
    failures = {1:0,8:0}
    for r in rows:
        inputs = tape(r['seed'],r['j'],r['edits'])
        edges,batches,changes = inputs
        baseline = collect(inputs,'stock')[0]
        for m in methods:
            out,_,sizes = collect(inputs,m,True,factory)
            assert sizes==r['sizes'][m] and out==baseline
            assert len(r['times'][m])==3
        graph = prepare(edges)
        stale = bind(graph,'lazy')
        for k,(origins,updates,(accepted,proposals)) in enumerate(zip(batches,changes,baseline,strict=True)):
            assert len(updates)==(r['edits'] if k else 0)
            for u,i,value in updates:
                assert graph[u][i]!=value
                graph[u][i] = value
            wanted = independent_accepts(graph,origins)
            assert wanted=={(m,v,s) for v,entries in accepted for m,s,_ in entries}
            assert independent_collisions(wanted)==set(map(signature,proposals))
            assert r['counts'][k]==[len(wanted),len(proposals)]
            old = stale(origins)
            failures[r['edits']] += (list(old.items()),propose_collisions(old))!=(accepted,proposals)
    assert summarize(rows,methods,controls,target,primary)==json.loads((root/'report.json').read_text())
    print('8192 batches verified. Stale mismatches',failures)


if __name__=='__main__':
    audit(Path(sys.argv[1]))
