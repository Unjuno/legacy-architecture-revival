"""Summarize paired medians with setup charged once per seed."""
from math import ceil
import json
from pathlib import Path
import sys
import numpy as np
from r665 import save

root = Path(sys.argv[1])
rows = []
for seed in range(71001,71006):
    data = json.loads((root/f'{seed}.json').read_text())
    assert (data['entries'],data['payload'])==(441,52920)
    t = np.array(data['times'])
    assert t.shape==(150,2,3) and t.min()>0
    a,b = np.median(t,axis=2).mean(0)
    cost = data['setup']
    rows.append(dict(seed=seed,dense=a,cached=b,setup=cost,ratio=a/(b+cost/150),
                     parity=ceil(cost/(a-b)) if a>b else None))
ratios = [row['ratio'] for row in rows]
status = 'PASS' if min(ratios)>=2 else 'FAIL' if max(ratios)<2 else 'UNCERTAIN'
print(status,rows)
save(root/'report.json',dict(status=status,rows=rows))
