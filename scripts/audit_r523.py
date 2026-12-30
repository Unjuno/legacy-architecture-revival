"""Replay all outputs with an independent positional byte-key evaluator."""
from pathlib import Path
import json
import random
import sys


def validate(seed,raw):
    rng = random.Random(seed)
    ptr = 0
    for width in (8,16,32,64):
        for _ in range(128):
            rule = [2*i+rng.getrandbits(1) for i in rng.sample(range(width),width)]
            base = 0
            toggles = [0]*width
            for i,b in enumerate(rule):
                v = 1<<(width-1-i)
                toggles[b//2] = v
                if b%2==0:
                    base += v
            tables = []
            for start in range(0,width,8):
                t = [0]
                for v in toggles[start:start+8]:
                    t += [x+v for x in t]
                tables.append(t)
            for j in range(8):
                group = [rng.getrandbits(width) for _ in range(64)]
                scores = [base ^ sum(t[x] for t,x in zip(tables,v.to_bytes(width//8,'little')))
                          for v in group]
                assert scores.index(max(scores))==raw[ptr+j]
                scores = [v&((1<<(width//2))-1) for v in scores]
                assert scores.index(max(scores))==raw[ptr+j+8]
            ptr += 16
    assert ptr==len(raw)


def audit(n):
    root = Path(f'results/r{n}')
    rows = [json.loads(s) for s in (root/'blocks.jsonl').read_text().splitlines()]
    assert len(rows)==31
    data = (root/'winners.bin').read_bytes()
    assert len(data)==31*8192
    report = json.loads((root/'report.json').read_text())
    collected = {}
    for i,row in enumerate(rows):
        seed = n*100+i+1
        assert seed==row['seed']
        raw = data[i*8192:(i+1)*8192]
        validate(seed,raw)
        for block,w,m,s,u,ns,total in row['jobs']:
            assert block==seed
            offset = (8,16,32,64).index(w)*2048
            assert total==4*sum(x for j,x in enumerate(raw[offset:offset+2048]) if 8*s<=j%16<8*s+u)
            collected.setdefault((w,m,s,u),[]).append(ns)
    def stats(v):
        v = sorted(v)
        assert len(v)==31
        return [v[i] for i in (0,8,15,22,30)]
    gates = []
    for key,cell in report['cells'].items():
        w,s,u = map(int,key.split('-'))
        times = [collected[w,m,s,u] for m in range(3+(w==8)+(n in (523,527)))]
        assert cell['ns']==[stats(x/512 for x in t) for t in times]
        for label,a,b in [('early_table',1,2),('table_mask',2,-1),('vector_mask',3,-1)]:
            if label in cell:
                assert cell[label]==stats(x/y for x,y in zip(times[a],times[b]))
        if w>8 and s==0 and u==8:
            gates.append(cell['early_table' if n==522 else 'table_mask'])
    assert len(gates)==3
    if n==527:
        gates = [report["cells"]["8-0-8"]["vector_mask"]]
    assert report['status']==('FAIL' if min(g[3] for g in gates)<2 else
                              'PASS' if min(g[1] for g in gates)>=2 else 'UNCERTAIN')
    print(n,len(data),report['status'],flush=True)


for run in sys.argv[1:]:
    audit(int(run))
