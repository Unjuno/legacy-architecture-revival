"""Complete noiseless signature census for five R694 pair slots."""
from itertools import combinations, combinations_with_replacement
from collections import Counter, defaultdict
import json
from r694 import Path, sys, facts, compile_table, SHAPES, PAIRS
from verify_faustus_marker_graph_parity import PAIR_CLASSES, PATHS

tables = list(combinations(range(15),5))
bags = {n:list(combinations_with_replacement(range(5),n)) for n in range(2,6)}


def compile_rules(ids):
    return compile_table(tuple((SHAPES[PAIRS[i][0]],SHAPES[PAIRS[i][1]],('event',)) for i in ids))


def analyze(rows):
    groups = defaultdict(list)
    for j,r in enumerate(rows):
        groups[bytes(r)].append(j)
    true = tuple(i for i,(x,y) in enumerate(PAIRS) if (SHAPES[x],SHAPES[y]) in PAIR_CLASSES)
    assert len(true)==5
    return dict(classes=len(groups),hist=dict(Counter(map(len,groups.values()))),
                historical=tables.index(true),mates=groups[bytes(rows[tables.index(true)])],
                example=next((v[:2] for v in groups.values() if len(v)>1),None),
                status='PASS' if len(groups)==len(tables) else 'FAIL')


def run(root):
    assert sorted(PATHS)==SHAPES
    report = {}
    for n,inputs in bags.items():
        counts = [Counter(combinations(b,2)) for b in inputs]
        accepted = list(map(facts,inputs))
        rows = []
        for ids in tables:
            execute = compile_rules(ids)
            values = [len(execute(a)) for a in accepted]
            assert values==[sum(c[PAIRS[i]] for i in ids) for c in counts]
            rows.append(values)
        with (root/f'counts{n}.json').open('x') as f:
            print(json.dumps(rows,separators=(',',':')),file=f)
        for cap in ([1,2,10] if n==5 else [1]):
            report[f'{n}_{cap}'] = analyze([[min(cap,v) for v in row] for row in rows])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
    for k,v in report.items():
        print(k,v['classes'],v['hist'],len(v['mates']),v['example'])


if __name__=='__main__':
    run(Path(sys.argv[1]))
