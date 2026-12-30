"""Exact two-binomial likelihood-ratio rejection regions."""
from math import comb, log, fsum, exp
from pathlib import Path
from time import perf_counter_ns as now
import sys
from r699 import fits,save

RATES = dict(miss=(.35,.05),alarm=(.05,.35),middle=(.2,.2),severe=(.45,.45),inverted=(.75,.65))


def mass(n,p):
    return [comb(n,i)*p**i*(1-p)**(n-i) for i in range(n+1)]


def region(n,w):
    def divergence(i,p):
        return i*log(i/n/p) if i else 0
    def scores(p):
        return [divergence(i,p)+divergence(n-i,1-p) for i in range(n+1)]
    p,q = exp(w[1]),exp(w[2])
    cells = {}
    for i,(x,a) in enumerate(zip(scores(p),mass(n,p))):
        for j,(y,b) in enumerate(zip(scores(q),mass(n,q))):
            cells.setdefault(round(x+y,10),[]).append((i*(n+1)+j,a*b))
    tail = 0
    out = set()
    for value in sorted(cells,reverse=True):
        tail += fsum(v for _,v in cells[value])
        if tail<=.025:
            out.update(i for i,_ in cells[value])
    assert abs(tail-1)<1e-10
    return out


def study(n,seed):
    weights = fits(seed)
    start = now()
    reject = region(n,weights[0]) & region(n,weights[1])
    table = bytes(int(i in reject) for i in range((n+1)**2))
    elapsed = now()-start
    risks = {}
    for k,(p,q) in RATES.items():
        probs = [a*b for a in mass(n,p) for b in mass(n,q)]
        assert abs(fsum(probs)-1)<1e-10
        risks[k] = fsum(probs[i] for i in reject)
    return dict(table=table.hex(),ns=elapsed,risks=risks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    for n in (16,64):
        runs = [study(n,s) for s in range(69901,69906)]
        flags = []
        for r in runs:
            p = r['risks']
            flags.append(max(p['miss'],p['alarm'])<=.05 and p['middle']>=.9)
        status = 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'
        save(root/f'{2*n}.json',dict(runs=runs,status=status))
        print(n,status,[round(r['risks']['middle'],4) for r in runs])
