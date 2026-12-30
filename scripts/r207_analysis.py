"""Aggregate verified late-refresh pairs and stage costs."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
scores, runs = [list(map(json.loads,(root/f'{k}.jsonl').read_text().splitlines()))
                for k in ('scores','runs')]
assert len(scores)==len(runs)==384
assert [r['key'] for r in scores]==[r['key'] for r in runs]
blocks = []
for i in range(3):
    seed = 20701+i
    rows = scores[i*128:(i+1)*128]
    assert [r['key'] for r in rows]==list(range(seed*1000,seed*1000+128))
    counts = {k:sum(r[k] for r in rows) for k in
              ('included','admitted','56','canonical','refresh','strict','skip','improved')}
    for old,new in [('included','admitted'),('56','canonical'),('canonical','refresh'),('56','strict')]:
        delta = np.array([r[new]-r[old] for r in rows])
        counts[old+'_'+new] = [int((delta>0).sum()),int((delta<0).sum())]
        if old=='canonical':
            samples = np.random.default_rng(seed).choice(delta,(10000,128)).mean(1)
            counts['ci'] = np.quantile(samples,[.025,.975]).tolist()
    blocks.append(counts)
decision = ('PASS' if all(.01<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<.01 for b in blocks) else 'UNCERTAIN')
base = [r['scan_ns']+r['48']['extend_ns']+r['56']['extend_ns'] for r in runs]
extra = [r['56']['refresh_ns'] for r in runs]
times = {}
for k,values in [('base',base),('extra',extra),('tie',[r['56']['tie_ns'] for r in runs]),
                 ('gated_extra',[0 if s['skip'] else t for s,t in zip(scores,extra)])]:
    times[k] = dict(total=sum(values),median=float(np.median(values)),span=[min(values),max(values)])
result = dict(decision=decision,blocks=blocks,times_ns=times)
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result)

# Post hoc: distinguish ties from a strict empirical disadvantage.
tasks = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
with (root/'misses.jsonl').open('x') as out:
    for task,run,s in zip(tasks,runs,scores,strict=True):
        assert task['key']==s['key']
        if s['refresh']:
            continue
        trace = task['trace']+run['48']['trace']+run['56']['trace']
        def errors(table,mask):
            count = 0
            for word,label in trace:
                state = 0
                for bit in bin(word+1)[3:]:
                    state = table[2*state+int(bit)]
                count += ((mask>>state)&1)!=label
            return count
        model = run['56']['fresh']
        best = errors(model[:10],model[10])
        assert best==run['56']['best']
        gap = errors(*task['gold'])-best
        assert gap>=0
        print(json.dumps(dict(key=s['key'],included=s['included'],gap=gap)),file=out)
