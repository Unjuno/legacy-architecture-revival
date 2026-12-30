"""Evaluate a fixed lottery on a rational noise grid."""
import json
from pathlib import Path
import sys

audit = json.loads(Path('results/r495/audit.json').read_text())
counts = audit['counts']
assert len(counts)==2048 and all(min(row)>=0 and sum(row)==480000000 for row in counts)
den = 100000


def rates(weights):
    c,e,h = [sum(w*v for w,v in zip(weights,col)) for col in zip(*counts)]
    return dict(correct=c/(c+e+h),error=e/(c+e),margin=c-99*e,
                passes=c>=99*e and 5*c>=3*(c+e+h))


def evaluate(p):
    row = dict(iid=rates([p**m.bit_count()*(den-p)**(11-m.bit_count())
                          for m in range(2048)]))
    for name in ('loss','risk'):
        w = [2*den-11*p]+[0]*2047
        assignment = audit[name]['assignment']
        assert sorted(assignment)==list(range(11))
        for i,j in enumerate(assignment):
            assert i!=j
            w[(1<<i)+(1<<j)] += p
        assert sum(w)==2*den
        row[name] = rates(w)
    return row


grid = {p:evaluate(p) for p in (4990,5000,5001,5010)}
for key,row in grid[5000].items():
    assert all(row[k]==v for k,v in audit[key].items() if k in row)
status = 'PASS' if all(r['passes'] for r in grid[5001].values()) else 'FAIL'
with Path(sys.argv[1]).open('x') as f:
    print(json.dumps(dict(status=status,denominator=den,grid=grid),indent=2),file=f)
print(status,grid[5001])
