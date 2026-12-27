"""Post hoc equal-kernel costs and exact length-70 agreement with the target."""
import gzip
import json
from pathlib import Path
import sys
from r251_exact import count

root = Path(sys.argv[1])
report = json.loads((root/'summary.json').read_text())
build = json.loads((root/'cost.json').read_text())['build_ms']
us = report['mean_us']
shared = (us['d']+us['c'])/2
means = dict(d=shared,c=shared,j=us['j'])
assert all(b['fastest']=='j' for b in report['narrow']['blocks'])
totals = {n:{a:build[a]+n*means[a]/1000 for a in means}
          for n in (100,10000,1000000)}
agree = dict(d=0,c=0)
gains = losses = 0
with gzip.open('results/r343/tasks.jsonl.gz','rt') as f,(root/'inputs.jsonl').open() as inputs:
    source = (json.loads(line) for i,line in enumerate(f) if i%1024<256)
    for r,s in zip(map(json.loads,inputs),source,strict=True):
        assert s['key']==r['acquisition_key']
        edges,mask = s['gold']
        values = {}
        for a in agree:
            table = bytes.fromhex(r['model'][a])
            values[a] = count(table,edges+[mask],70)
            agree[a] += values[a]
        gains += values['c']>values['d']
        losses += values['c']<values['d']
print(json.dumps(dict(correct_counts=agree,total=768*2**70,
                      accuracy={a:n/(768*2**70) for a,n in agree.items()},
                      improved_tasks=gains,worse_tasks=losses,
                      common_us=shared,total_ms=totals),indent=2))
