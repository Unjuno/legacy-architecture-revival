"""Independent set-of-pairs replay of weak observations and shortlist choices."""
import json
from itertools import combinations, combinations_with_replacement
from pathlib import Path
from statistics import median
import sys
from r665 import save

pairs = list(combinations_with_replacement(range(5),2))


def audit(path):
    raw = json.loads(path.read_text())
    counts = {}
    assert len(raw['tasks'])==500
    for target,rows,arms,_ in raw['tasks']:
        assert pairs[target][0]==pairs[target][1]
        assert len(set(tuple(b) for b,y in rows))==8
        active = [set(combinations(b,2)) for b,y in rows]
        cells = []
        for pair in pairs:
            ids = [3-2*(pair in p)-y for p,(_,y) in zip(active,rows)]
            cells.append([ids.count(i) for i in range(4)])
        for name,(order,pick,a,b) in arms.items():
            assert len(set(order))==4 and all(0<=i<15 for i in order)
            assert pick==(order[0] if order[0]==target else order[1])
            if name!='random':
                weights = raw['coef'] if name=='learned' else [1,0,0,1]
                scores = [sum(x*y for x,y in zip(c,weights)) for c in cells]
                assert all(abs(scores[i]-v)<1e-8 for i,v in zip(order,sorted(scores,reverse=True)))
            counts.setdefault(name,[]).append([target in order[:k] for k in (1,2,4)]+[a+b])
    report = {}
    for name,items in counts.items():
        direct,two,four,ns = zip(*items)
        report[name] = dict(hits=[sum(direct),sum(two),sum(four)],ns=[min(ns),median(ns),max(ns)],
                            total=median(ns)+(sum(raw['offline'])/100 if name=='learned' else 0))
    return report


def status(flags):
    return 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [audit(root/f'{s}.json') for s in range(69401,69406)]
    d = [r['learned']['hits'][1]-r['match']['hits'][1] for r in runs]
    ratios = [r['match']['total']/r['learned']['total'] for r in runs]
    result = dict(runs=runs,ratios=ratios,H08=status([v>=25 for v in d]),
                  H09=status([v>=-5 and t>=2 for v,t in zip(d,ratios)]))
    save(root/'report.json',result)
    for name in runs[0]:
        print(name,[sum(v) for v in zip(*(r[name]['hits'] for r in runs))],median(r[name]['ns'][1] for r in runs))
    print(d,ratios,result['H08'],result['H09'])
