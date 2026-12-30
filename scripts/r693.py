"""Exhaustive one-check selection. Only the evaluator knows the missing key."""
from itertools import combinations_with_replacement,permutations
from fractions import Fraction
from pathlib import Path
import sys
import json
from r665 import save


def select(candidates,check,abstain):
    a,b = candidates
    return a if check(a) else None if abstain else b


def control(shapes,retained):
    return list(permutations([p for p in combinations_with_replacement(sorted(shapes),2)
                              if p not in retained],2))


def study():
    data = json.loads(Path('results/r692/run.json').read_text())
    keys = list(map(tuple,data['pairs']))
    totals = {p:sum(c[i] for r in data['rows'] if r['j']==1 for c,_ in r['batches'])
              for i,p in enumerate(keys)}
    shapes = set().union(*map(set,keys))
    report = {}
    for arm in ['control','complete','shuffled','miss']:
        for abstain in [False,True]:
            rows = []
            for i,true in enumerate(keys[:5]):
                retained = set(keys[:5])-{true}
                pool = control(shapes,retained)
                assert len(pool)==110
                if arm=='complete':
                    pool = [p for p in pool if true in p]
                elif arm=='miss':
                    pool = [p for p in pool if true not in p]
                elif arm=='shuffled':
                    # Permute the eleven absent names uniformly on a two-entry list.
                    pool = list(permutations(sorted(set(keys)-retained),2))
                decisions = []
                for pair in pool:
                    calls = []
                    def verify(p):
                        calls.append(p)
                        return p==true
                    result = select(pair,verify,abstain)
                    assert len(calls)==1
                    decisions.append(result)
                n = len(pool)
                rate = Fraction(decisions.count(true),n)
                mult = len(data['labels'][i])
                false = Fraction(sum(totals[p]*mult for p in decisions if p and p!=true),n)
                rows.append(dict(pair=list(true),exact=str(rate),restored=str(rate*totals[true]*mult),
                                 false=str(false),orders=n))
            report[arm+('_abstain' if abstain else '')] = rows
    assert report['control']==report['shuffled']
    gain = min(Fraction(a['exact'])-Fraction(b['exact']) for a,b in zip(report['complete'],report['control']))
    report['status'] = 'PASS' if gain>=Fraction(1,2) and all(not Fraction(r['false']) for r in report['complete']) else 'FAIL'
    return report


if __name__=='__main__':
    result = study()
    save(Path(sys.argv[1]),result)
    for k,v in result.items():
        if isinstance(v,list):
            print(k,v[0]['exact'],sum(Fraction(r['false']) for r in v))
    print(result['status'])
