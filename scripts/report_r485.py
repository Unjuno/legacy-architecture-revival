"""All 48 targets and 2048 masks. No optimizer required for replay."""
from pathlib import Path
import gzip
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire

adj = {(1<<j)|(1<<((j+1)%11)) for j in range(11)}
laws = dict(iid=20**11,pair=220,matched=200,adjacent=44,stress=10**11)


def weights(m):
    d = m.bit_count()
    return (19**(11-d),165*int(m==0)+int(d==2),145*int(m==0)+int(d==2),
            33*int(m==0)+int(m in adj),9**(11-d))


def run(root,name):
    table = json.loads((root/f'{name}.json').read_text())
    policy = compile_policy(table,depth=10)
    counts = [[[0,0,0] for o in ORDERS] for _ in laws]
    with gzip.open(root/f'{name}.gz','xb') as f:
        for i,(p,d) in enumerate(ORDERS):
            for m in range(2048):
                j = 0
                def ask(x):
                    nonlocal j
                    y = 1+next((x[k]*s for k,s in zip(p,d) if x[k]),0)
                    j += 1
                    return 2-y if m>>(j-1)&1 else y
                o = acquire(policy,ask,depth=10)
                assert j==11
                a = ORDERS.index(o) if o else -1
                f.write(bytes([a+1]))
                for k,w in enumerate(weights(m)):
                    counts[k][i][2 if a<0 else int(a!=i)] += w
    result = {}
    for (key,den),rows in zip(laws.items(),counts):
        assert all(sum(r)==den for r in rows)
        c,e,h = map(sum,zip(*rows))
        result[key] = dict(correct=c/(48*den),error=e/(c+e) if c+e else None,
                           held=h/(48*den),passes=5*c>=3*48*den and 99*e<=c)
    result['status'] = 'PASS' if all(result[k]['passes'] for k in ('iid','pair','matched')) else 'FAIL'
    print(name,result['status'],[(round(result[k]['correct']*100,3),round((result[k]['error'] or 0)*100,3)) for k in laws],flush=True)
    result['counts'] = counts
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    out = {p.stem:run(root,p.stem) for p in sorted(root.glob('*.json')) if p.stem not in ('meta','summary')}
    with (root/'summary.json').open('x') as f:
        print(json.dumps(out,indent=2),file=f)
