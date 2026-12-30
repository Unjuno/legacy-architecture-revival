"""Check compiled artifacts independently and summarize paired task gains."""
import json
from pathlib import Path
import random
import sys
import numpy as np


def classify(table,word):
    state = 0
    for b in word:
        state = table[2*state+b]
    return (table[10]>>state)&1


def check(r,task,ref):
    assert r['key']==task['key']==ref['key']
    rng = random.Random(r['key']+500000000)
    bits = rng.choices([0,1],k=64*70)
    words = [bits[j:j+70] for j in range(0,len(bits),70)]
    target = task['gold'][0]+[task['gold'][1]]
    truth = bytes(classify(target,w) for w in words)
    assert truth.hex()==ref['truth']
    teacher = bytes.fromhex(ref['1024']['labels'])
    last = None
    for cap in ('16','64','256','1024'):
        arm = r[cap]
        table = arm['table']
        assert len(table)==11 and min(table)>=0 and max(table[:10])<5 and table[10]<32
        labels = bytes(classify(table,w) for w in words)
        assert labels.hex()==arm['labels'] and arm['exact']==(target==table)
        assert sum(x==y for x,y in zip(labels,truth))==arm['correct']
        assert sum(x!=y for x,y in zip(labels,teacher))==arm['test']
        assert 0<=arm['index']<int(cap)
        if last is not None:
            assert arm==last or arm['probe']<last['probe']
        last = arm


root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert [r['key'] for r in rows]==[s*1000+i for s in range(24201,24204) for i in range(256)]
with open('results/r242/runs.jsonl') as a, open('results/r245/runs.jsonl') as b:
    for r,t,ref in zip(rows,map(json.loads,a),map(json.loads,b),strict=True):
        check(r,t,ref)

report = {}
for cap in ('16','64','256','1024'):
    stats = report[cap] = {k:sum(r[cap][k] for r in rows) for k in ('probe','test','correct','exact')}
    stats.update(included=sum((r['rank'] or 1025)<=int(cap) for r in rows),
                 switched=sum(r[cap]['index']!=r['16']['index'] for r in rows),
                 better=sum(r[cap]['correct']>r['16']['correct'] for r in rows),
                 worse=sum(r[cap]['correct']<r['16']['correct'] for r in rows))
added = [r for r in rows if r['rank'] and r['rank']>16]
report['added'] = dict(n=len(added),majority=sum(r['majority'] for r in added),
                       selected=sum(r['1024']['exact'] for r in added),
                       tied=sum(r['target_error']==r['1024']['probe'] for r in added),
                       worse=sum(r['target_error']>r['1024']['probe'] for r in added))
blocks = report['blocks'] = []
for seed in range(24201,24204):
    group = [r for r in rows if r['key']//1000==seed]
    diff = np.array([r['1024']['correct']-r['16']['correct'] for r in group])/64
    draws = np.random.default_rng(seed).choice(diff,(10000,len(diff))).mean(1)
    blocks.append(dict(seed=seed,delta=float(diff.mean()),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.001<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.001 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(json.dumps(report))
