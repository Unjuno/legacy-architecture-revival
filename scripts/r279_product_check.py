"""Independent backward recursion for a fixed sample of training and test pairs."""
from r251_exact import count
import json
from pathlib import Path
import sys


def backward(t,u):
    a = [[int(((t[10]>>i)^(u[10]>>j))&1==0) for j in range(5)] for i in range(5)]
    for _ in range(70):
        a = [[a[t[2*i]][u[2*j]]+a[t[2*i+1]][u[2*j+1]] for j in range(5)] for i in range(5)]
    return a[0][0]


for root in [Path('results/r273'),Path('results/r276'),Path(sys.argv[1])]:
    checks = 0
    with (root/'runs.jsonl').open() as src:
        for i,r in enumerate(map(json.loads,src)):
            if i%64:
                continue
            t = bytes([*r['gold'][0],r['gold'][1]])
            pool = bytes.fromhex(r['evidence']['final'])
            for k in range(0,192,12):
                u = pool[k+1:k+12]
                assert backward(t,u)==count(t,u,70)
                checks += 1
    assert checks==384
    print(root,checks,'exact counts checked')
