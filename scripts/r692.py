"""Replay independent pair programs and measure calibration coverage."""
from itertools import combinations_with_replacement
from pathlib import Path
import sys
from time import perf_counter_ns as now
from r595 import fixture, tape, collect, compile_table, acquire, known, propose_collisions
from verify_faustus_marker_graph_parity import PAIR_CLASSES, PATHS
from r665 import save


def study():
    table = tuple((a,b,labels) for (a,b),labels in PAIR_CLASSES.items())
    assert table==known()==acquire()
    for i,(a,b,_) in enumerate(table):
        def impaired(inputs):
            return [r for r in propose_collisions(inputs) if (r['shape_a'],r['shape_b'])!=(a,b)]
        assert acquire(impaired)==table[:i]+table[i+1:]
    clean = compile_table(table)
    pairs = list(PAIR_CLASSES)+[p for p in combinations_with_replacement(sorted(PATHS),2)
                              if p not in PAIR_CLASSES]
    assert len(pairs)==15
    # One-label programs factor out label multiplicity, including for absent pairs.
    probes = [compile_table(((a,b,('probe',)),)) for a,b in pairs]
    rows = []
    for seed in range(69201,69217):
        for j in (0,1):
            for kind,make in [('copies',fixture),('dense',tape)]:
                start = now()
                cases = make(seed,j,3) if kind=='copies' else make(seed,j,64,32)
                ref = collect(cases,'stock')[0]
                mid = now()
                batches = []
                for items,expected in ref:
                    accepted = dict(items)
                    assert clean(accepted)==expected
                    counts = [len(fn(accepted)) for fn in probes]
                    labels = [[] for _ in pairs]
                    for r in expected:
                        idx = pairs.index((r['shape_a'],r['shape_b']))
                        label = r['suggestion_class']
                        if label not in labels[idx]:
                            labels[idx].append(label)
                    assert len(expected)==sum(n*len(ls) for n,ls in zip(counts,labels))
                    batches.append([counts,labels])
                rows.append(dict(seed=seed,j=j,kind=kind,batches=batches,ns=[mid-start,now()-mid]))
    return dict(pairs=list(map(list,pairs)),labels=list(map(list,PAIR_CLASSES.values())),rows=rows)


if __name__=='__main__':
    save(Path(sys.argv[1]),study())
