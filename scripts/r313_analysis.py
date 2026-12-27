"""Time and accuracy intervals conditional on measured setup and fits."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
history = json.loads(Path('results/r181/meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
out = dict(blocks=[],pooled={})
arms = ('8','16','32','64','I','A')
pooled = {a:[] for a in arms}


def summarize(values):
    acc,exact,build,serving,total,charged = np.array(values).T
    return dict(accuracy=acc.mean(),exact=int(exact.sum()),build_ms=build.mean(),
                execute_ms=serving.mean(),mean_ms=total.mean(),charged_ms=charged.mean(),
                min_median_max_ms=np.quantile(total,[0,.5,1]).tolist())


for i in range(0,384,128):
    block = 31301+i//128
    record = dict(block=block)
    acc,times = {},{}
    for a in arms:
        setup = meta['weights'][str(block)] if a.isdigit() else meta['index']
        offline = history['data_ns']+history['fits'][str(block-13200)]['ns'] if a.isdigit() else 0
        values = []
        for r in rows[i:i+128]:
            s = r['arms'][a]
            total = (r['observe']+s['build']+s['execute']+setup/128)/1e6
            values.append([s['correct']/128,s['exact'],s['build']/1e6,s['execute']/1e6,total,total+offline/128e6])
        record[a] = summarize(values)
        pooled[a].extend(values)
        acc[a],times[a] = np.array(values).T[[0,4]]
    idx = np.random.default_rng(block).integers(128,size=(10000,128))
    def ci(x):
        return np.quantile(x,[.005,.995]).tolist()
    record['gap'] = ci((acc['64']-acc['I'])[idx].mean(1))
    record['ratio'] = ci(times['64'][idx].mean(1)/times['I'][idx].mean(1))
    record['gain'] = ci((acc['64']-acc['16'])[idx].mean(1))
    out['blocks'].append(record)
for a in arms:
    out['pooled'][a] = summarize(pooled[a])
blocks = out['blocks']
out['H09'] = 'UNCERTAIN'
if all(r['gap'][0]>-.01 and r['ratio'][1]<1 for r in blocks):
    out['H09'] = 'PASS'
elif all(r['gap'][1]<-.01 for r in blocks) or all(r['ratio'][0]>1 for r in blocks):
    out['H09'] = 'FAIL'
out['H11'] = ('PASS' if all(r['gain'][0]>.02 for r in blocks) else
              'FAIL' if all(r['gain'][1]<.02 for r in blocks) else 'UNCERTAIN')
print(json.dumps(out,indent=2))
