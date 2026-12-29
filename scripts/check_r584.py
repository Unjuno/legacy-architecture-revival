"""Compare ordered witnesses to stock and sets to independent R1 regex search."""
from pathlib import Path
import json,sys
from r584 import fixture,prepare,collect,summary,arms
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions,signature


def audit(edges,batches):
    graph = prepare(edges)
    outputs,_ = collect(edges,batches,'stock')
    for m in arms[1:]:
        actual,_ = collect(edges,batches,m)
        for (a,p),(b,q) in zip(actual,outputs,strict=True):
            assert list(a.items())==list(b.items()) and p==q
    for origins,(accepted,proposals) in zip(batches,outputs,strict=True):
        wanted = independent_accepts(graph,origins)
        assert wanted=={(m,v,s) for v,entries in accepted.items() for m,s,_ in entries}
        assert independent_collisions(wanted)==set(map(signature,proposals))
    return [[sum(map(len,a.values())),len(p)] for a,p in outputs]


if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert {(r['seed'],r['j'],r['dense']) for r in rows}=={
        (s,j,d) for s in range(58401,58409) for j in range(16) for d in [False,True]}
    for r in rows:
        edges,batches = fixture(r['seed'],r['j'],r['dense'])
        assert len(edges)==r['edges'] and audit(edges,batches)==r['counts']
        assert all(len(r['times'][m])==3 for m in arms)
    assert summary(rows)==json.loads((root/'report.json').read_text())
    print('8192 batches verified')
    from experiments.faustus_minimal.generate_graph_parity_fixtures import make_graph
    for seed in [17,29,43]:
        for j in range(400):
            g = make_graph(seed,j)
            audit(g['edges'],[g['origins']])
    print('1200 regenerated R1 graphs verified')
