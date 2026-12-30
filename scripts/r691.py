"""Controlled pair omissions in the existing FAUSTUS proposal interface."""
from collections import Counter
from pathlib import Path
import sys
from r595 import cases, collect, acquire, known, compile_table, propose_collisions
from r665 import save


def vote(pair,repeat,shared):
    calls = []
    def probe(context):
        def teacher(inputs):
            calls.append(context)
            shifted = {u:[(m+100*context,s,p) for m,s,p in entries] for u,entries in inputs.items()}
            return [row for row in propose_collisions(shifted)
                    if not ((shared or context==0) and (row['shape_a'],row['shape_b'])==pair)]
        return acquire(teacher)
    votes = Counter(probe(0 if repeat else i) for i in range(3))
    table,count = votes.most_common(1)[0]
    assert count>=2 and len(calls)==3
    return table,calls


def study():
    assert acquire()==known()
    programs = {}
    tables = []
    probes = []
    for i,(a,b,_) in enumerate(known()):
        pair = (a,b)
        removed = known()[:i]+known()[i+1:]
        for name,repeat,shared in [('repeat',True,False),('diverse',False,False),('shared',False,True)]:
            table,calls = vote(pair,repeat,shared)
            probes.append(calls)
            assert table==(known() if name=='diverse' else removed)
            tables.append(dict(pair=list(pair),arm=name,correct=table==known(),contexts=calls))
        programs[pair] = compile_table(removed)
    # Identical acquired tables share a single deterministic compiled replay.
    clean = compile_table(acquire())
    rows = []
    for case,inputs in cases():
        ref = collect(inputs,'stock')[0]
        for j,(items,expected) in enumerate(ref):
            accepted = dict(items)
            assert clean(accepted)==expected
            counts = []
            for pair,execute in programs.items():
                output = execute(accepted)
                assert output==[r for r in expected if (r['shape_a'],r['shape_b'])!=pair]
                counts.append(len(expected)-len(output))
            assert sum(counts)==len(expected)
            rows.append([case['seed'],case['j'],case['kind'],j,counts])
    assert all(len(c)==3 for c in probes)
    return dict(tables=tables,rows=rows)


if __name__=='__main__':
    save(Path(sys.argv[1]),study())
