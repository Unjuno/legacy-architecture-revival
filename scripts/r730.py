"""Count answer paths by error type and evaluate frozen policies exactly."""
from collections import Counter
from fractions import Fraction
from itertools import product, combinations
from math import lcm
from r729 import BAGS, SHIFT, Path, sys, save
from r694 import PAIRS
import json

SCALE = lcm(*range(1,16))


def coefficients(nodes,masks):
    counts = Counter()
    for leaf,mask in enumerate(masks):
        for k,pair in enumerate(PAIRS):
            if not mask&(1<<k):
                continue
            cells = [0]*4
            node = 0
            for bit in f'{leaf:08b}':
                actual = pair in set(combinations(BAGS[nodes[node]],2))
                cells[2*actual+int(bit)] += 1
                node = 2*node+1+int(bit)
            counts[tuple(cells)] += SCALE//mask.bit_count()
    assert sum(counts.values())==256*SCALE
    return counts


def accuracy(poly,m,a):
    total = sum(n*(100-a)**tn*a**fp*m**fn*(100-m)**tp
                for (tn,fp,fn,tp),n in poly.items())
    return Fraction(total,15*SCALE*100**8)


def run():
    root = Path('results/r729')
    polys = [coefficients(*p) for p in json.loads((root/'policies.json').read_text())['policies']]
    expected = json.loads((root/'report.json').read_text())['details']
    for poly,(_,rates) in zip(polys,expected,strict=True):
        for (m,a),ref in zip(SHIFT,rates,strict=True):
            assert float(accuracy(poly,round(m*100),round(a*100)))==ref
    rows,near,far,all_gains = [],[],[],[]
    for m,a in product(range(5,46,5),repeat=2):
        scores = [accuracy(p,m,a) for p in polys]
        gain = scores[2]-scores[1]
        rows.append([m,a,*map(float,scores),float(gain)])
        all_gains.append(gain)
        if abs(m-a)<=5:
            near.append(gain)
        if abs(m-a)>=25:
            far.append(gain)
    x,y = sum(near)/len(near),sum(far)/len(far)
    return dict(near=[len(near),float(x)],far=[len(far),float(y)],contrast=str(y-x),
                wins=sum(g>0 for g in all_gains),status='PASS' if y-x>=Fraction(1,50) else 'FAIL',
                rows=rows)


if __name__=='__main__':
    report = run()
    print({k:v for k,v in report.items() if k!='rows'})
    save(Path(sys.argv[1])/'report.json',report)
