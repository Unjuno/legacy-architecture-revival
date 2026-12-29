"""Exact intervention bounds, no external dependencies."""
from pathlib import Path
import json
import sys
from collections import Counter


def save(path, data):
    if path.exists():
        assert data == json.loads(path.read_text())
    else:
        with path.open('x') as f:
            print(json.dumps(data), file=f)


def audit():
    rows = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    baseline = json.loads(Path('results/r661/runs.json').read_text())['arms']['direct']['ids']
    cases = []
    for r, base in zip(rows, baseline, strict=True):
        g = set(r['gold'])
        order = sorted(range(217), key=lambda i: -r['scores'][i])
        n = r['counts']['multi']
        assert sorted(order[:n]) == base
        swaps = len(g - set(order[:len(g)]))
        bank = max((order.index(i)+1 if i in order else 218) for i in g)
        kind = ('outside' if bank > 217 else 'ranking' if swaps else
                'count' if n != len(g) else 'correct')
        cases.append(dict(id=r['id'], kind=kind, bank=bank, swaps=swaps, fixed=n == len(g)))
    assert Counter(c['kind'] for c in cases) == dict(outside=30, ranking=132, count=51, correct=322)
    bounds = {}
    for k in (8, 16, 32, 217):
        pool = [c for c in cases if c['kind']=='ranking' and c['bank']<=k]
        bounds[str(k)] = dict(fixed=sum(c['fixed'] for c in pool), relaxed=len(pool),
                              single=sum(c['fixed'] and c['swaps']==1 for c in pool))
    return dict(bounds=bounds, status='PASS' if bounds['16']['fixed']>=66 else 'FAIL', cases=cases)


if __name__=='__main__':
    result = audit()
    save(Path(sys.argv[1]), result)
    print(result['bounds'], result['status'])
