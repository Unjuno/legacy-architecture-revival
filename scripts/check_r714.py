"""Charge common index setup and summarize paired seeds."""
import json
import sys
from pathlib import Path
import numpy as np
from r665 import save

root = Path(sys.argv[1])
rows = []
for seed in range(71301,71306):
    raw = json.loads((root/f'{seed}.json').read_text())
    t = np.array(raw['times'])
    assert t.shape==(150,2,3,2) and t.min()>0
    ns = np.median(t.sum(3),axis=2)+raw['setup']/150
    a,b = ns.mean(0)
    rows.append(dict(seed=seed,analytic=a,neural=b,ratio=b/a,
                     median=np.median(ns,0).tolist(),low=ns.min(0).tolist(),high=ns.max(0).tolist()))
_,n,a = json.loads(Path('results/r713/report.json').read_text())['hits']
loss = (a[0]-n[0])/15000
ratios = [row['ratio'] for row in rows]
status = ('FAIL' if loss>.01 or min(ratios)>.9 else
          'PASS' if max(ratios)<=.9 else 'UNCERTAIN')
print(status,min(ratios),max(ratios),np.mean([[r['analytic'],r['neural']] for r in rows],0))
save(root/'report.json',dict(loss=loss,status=status,rows=rows))
