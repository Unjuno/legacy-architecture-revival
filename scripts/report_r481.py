"""Independent replay including the final guard and per-target checks."""
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, compile_policy, acquire

root = Path(sys.argv[1])
prior = Path('results/r480')
policy = json.loads((root/'policy.json').read_text())
base = json.loads((prior/'p1.json').read_text())
reference = json.loads((prior/'summary.json').read_text())['1']['counts']


def paths(data):
    out = []
    for i,a in enumerate(data['actions']):
        if a>=0:
            b = format(i,'09b')
            signed = [tuple((2*int(b[j])-1)*v for v in data['queries'][b[:j]]) for j in range(9)]
            out.append((a,sorted(signed)))
    return sorted(out)


assert paths(base)==paths(policy)
packed = compile_policy(policy)
adj = {(1<<j)|(1<<((j+1)%10)) for j in range(10)}
raw = [[[0]*3 for o in ORDERS] for _ in range(3)]
with gzip.open(root/'out.gz','xb') as f:
    for i,(p,d) in enumerate(ORDERS):
        for m in range(1024):
            calls = []
            def ask(x):
                y = 1+next(((1 if x[k]*s>0 else -1) for k,s in zip(p,d) if x[k]),0)
                calls.append(x)
                return 2-y if (m>>(len(calls)-1))&1 else y
            chosen = acquire(packed,ask)
            assert len(calls)==10 and calls[-1]==(0,0,0)
            if not m:
                assert chosen==ORDERS[i]
            f.write(bytes([1+ORDERS.index(chosen) if chosen else 0]))
            for j,w in enumerate([19**(10-m.bit_count()),30*int(m==0)+int(m in adj),9**(10-m.bit_count())]):
                raw[j][i][2 if not chosen else int(chosen!=ORDERS[i])] += w
assert raw[0]==reference[0]
assert sum(r[1] for r in raw[1])==policy['adjacent_errors']
report = {}
for name,law,den in zip(['iid','burst','stress'],raw,[20**10,40,10**10]):
    assert all(sum(r)==den for r in law)
    c,e,h = map(sum,zip(*law))
    report[name] = dict(correct=c/(48*den),error=e/(e+c),held=h/(48*den),
                        worst=max(b/(a+b) for a,b,_ in law),
                        over=sum(99*b>a for a,b,_ in law),
                        status='PASS' if 5*c>=3*48*den and 99*e<=c else 'FAIL')
print(report)
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(report=report,counts=raw),indent=2),file=f)
