"""Paired task intervals conditional on archived fits and measured setup."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
history = json.loads(Path('results/r181/meta.json').read_text())
out = dict(blocks=[],pooled={},numpy=np.__version__)
arms = 'PRELD'
all_rows = {a:[] for a in arms}


def describe(group):
    acc = np.array([r['correct']/128 for r in group])
    total = np.array([r['total_ms'] for r in group])
    summary = dict(accuracy=acc.mean(),exact=sum(r['exact'] for r in group),
                   mean_ms=total.mean(),min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
                   peak_KiB=max(r['peak'] for r in group),
                   charged_ms=np.mean([r['charged_ms'] for r in group]),
                   constant_masks=sum(bytes.fromhex(r['model'])[-1] in (0,31) for r in group))
    for field in ['setup','observe','construct','active','execute']:
        summary[field+'_ms'] = np.mean([r[field] for r in group])/1e6
    return summary,acc,total


for block in range(30001,30004):
    record = dict(block=block)
    acc,times = {},{}
    for a in arms:
        group = list(map(json.loads,(root/f'{block}{a}.jsonl').read_text().splitlines()))
        offline = history['data_ns'] if a in 'ELD' else 0
        if a in 'LD':
            offline += history['fits'][str(block-11900)]['ns']
        for r in group:
            r['total_ms'] = (r['setup']/128+r['observe']+r['construct']+r['execute'])/1e6
            r['charged_ms'] = r['total_ms']+offline/128e6
        record[a],acc[a],times[a] = describe(group)
        record[a]['historical_ns'] = offline
        all_rows[a].extend(group)
    idx = np.random.default_rng(block).integers(128,size=(10000,128))
    def ci(x):
        return np.quantile(x,[.005,.995]).tolist()
    record['diff'] = ci((acc['L']-acc['P'])[idx].mean(1))
    record['ratio'] = ci(times['L'][idx].mean(1)/times['P'][idx].mean(1))
    out['blocks'].append(record)
for a in arms:
    out['pooled'][a] = describe(all_rows[a])[0]
    delta = [x['correct']-y['correct'] for x,y in zip(all_rows[a],all_rows['P'])]
    out['pooled'][a]['better_equal_worse_than_P'] = [
        sum(x>0 for x in delta),delta.count(0),sum(x<0 for x in delta)]
blocks = out['blocks']
out['decision'] = 'UNCERTAIN'
if all(r['diff'][0]>-.01 and r['ratio'][1]<1 for r in blocks):
    out['decision'] = 'PASS'
elif all(r['diff'][1]<-.01 for r in blocks) or all(r['ratio'][0]>1 for r in blocks):
    out['decision'] = 'FAIL'
print(json.dumps(out,indent=2))
