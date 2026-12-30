"""Exhaust finite rule sets via additive per-pair response vectors."""
from r784 import PAIRS, bags, tables, combinations, compile_rules, facts, json, sys, Path
import numpy as np


def census(n,root):
    columns = np.array([[b.count(x)*b.count(y) if x!=y else b.count(x)*(b.count(x)-1)//2
                         for b in bags[n]] for x,y in PAIRS],dtype=np.uint8)
    rows = np.zeros((32768,len(bags[n])),dtype=np.uint8)
    for j in range(15):
        rows[1<<j:2<<j] = rows[:1<<j]+columns[j]
    archived = json.loads(Path(f'results/r784/counts{n}.json').read_text())
    assert rows[[sum(1<<j for j in t) for t in tables]].tolist()==archived
    out = {}
    for cap in ([1,2,10] if n==5 else [1]):
        reps = [{} for _ in range(16)]
        pooled = {}
        witnesses = {}
        group = []
        for k,r in enumerate(np.minimum(cap,rows)):
            d = k.bit_count()
            sig = r.tobytes()
            first = reps[d].setdefault(sig,k)
            pooled.setdefault(sig,k)
            group.append(first)
            if first!=k and d not in witnesses:
                witnesses[d] = [first,k]
                for mask in (first,k):
                    fn = compile_rules([j for j in range(15) if mask>>j&1])
                    assert [len(fn(facts(b))) for b in bags[n]]==rows[mask].tolist()
        out[cap] = dict(classes=list(map(len,reps)),pooled=len(pooled),witnesses=witnesses)
        with (root/f'classes{n}_{cap}.json').open('x') as f:
            print(json.dumps(group,separators=(',',':')),file=f)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = {n:census(n,root) for n in bags}
    for n,arms in result.items():
        for cap,v in arms.items():
            print(n,cap,v['classes'],v['pooled'],next(iter(v['witnesses'].items()),None))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
