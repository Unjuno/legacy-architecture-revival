"""Reconstruct model bytes and all vote outputs from R298 observations."""
from collections import Counter
import json
from pathlib import Path
import random
import sys
from test_r250 import student

root = Path(sys.argv[1])
words = ['']
for i in range(255):
    words.extend([words[i]+'a',words[i]+'b'])


def accept(t,x):
    s = 0
    for ch in x:
        s = t[2*s+int(ch=='b')]
    return (t[10]>>s)&1


def read(path):
    return list(map(json.loads,path.read_text().splitlines()))


why = Counter()
duration = Counter()
changed = Counter()
summary = json.loads((root/'summary.json').read_text())
rows = read(root/'inputs.jsonl')
runs = [read(root/f'run{i}.jsonl') for i in (0,1)]
assert len(rows)==384
for i,(src,r) in enumerate(zip(read(Path('results/r298/tasks.jsonl')),rows,strict=True)):
    key = r['key']
    assert key==src['key']+10100000
    a = src['data']['C']
    trace = src['trace']+[(s['q'],s['y']) for s in a['steps']]
    raw = bytes.fromhex(a['body'])
    pool = [raw[j:j+11] for j in range(0,len(raw),11)]
    def errors(t):
        return sum(accept(t,words[q])!=y for q,y in trace)
    top = sorted(pool,key=errors)[:16]
    target = bytes(src['gold'][0]+[src['gold'][1]])
    reason = ('absent' if target not in pool else 'exact' if target==top[0]
              else 'strict' if errors(target)>errors(top[0]) else 'tie')
    assert reason==r['reason'] and (target in top)==r['target_in_cap']
    why[reason]+=1
    weights = [19**(errors(top[-1])-errors(t)) for t in top]
    total = sum(weights)
    collapsed = 2*weights[0]>total
    bank = (bytes(2)+top[0] if collapsed else
            len(top).to_bytes(2,'little')+total.to_bytes(8,'little')+
            b''.join(t+w.to_bytes(8,'little') for t,w in zip(top,weights)))
    table = student(key,bank)
    assert r['model']==dict(j=bank.hex(),c=table.hex(),d=top[0].hex())
    changed['fixed' if table==target and top[0]!=target else
            'broken' if table!=target and top[0]==target else 'unchanged']+=1
    rng = random.Random(key+500000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(64)]
    assert bytes(accept(target,x) for x in test).hex()==r['truth']
    def label(x):
        margin = sum(w*(2*accept(t,x)-1) for w,t in zip(weights,top))
        return int(margin>0) if margin else accept(top[0],x)
    assert bytes(label(x) for x in test).hex()==r['labels']['j']
    for k,t in [('d',top[0]),('c',table)]:
        assert bytes(accept(t,x) for x in test).hex()==r['labels'][k]
    fastest = summary['narrow']['blocks'][i//128]['fastest']
    for run in runs:
        for arm,ns in run[i]['samples']:
            if arm==fastest:
                duration['teacher']+=ns
                if collapsed:
                    duration['teacher_single']+=ns
            if arm=='c':
                duration['student']+=ns
                if collapsed:
                    duration['student_single']+=ns

assert abs(duration['teacher']/duration['student']-summary['narrow']['speed'])<1e-10
print(json.dumps(dict(reasons=why,exact_changes=changed,group_ns=duration,
    observed_ceiling=duration['teacher']/duration['student_single'],
    equal_kernel_ceiling=duration['teacher']/duration['teacher_single'],
    target_in_cap=sum(r['target_in_cap'] for r in rows),
    mean_us={k:sum(r[k+'_ns'] for r in rows)/384000 for k in ('pack','compile','build')}),indent=2))
