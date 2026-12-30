"""Paired effects of prefix interventions on archived R327 trajectories."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
old = list(map(json.loads,Path('results/r327_retry/tasks.jsonl').read_text().splitlines()))
assert len(rows)==len(old)==1344
truth = []
for r in old:
    rng = random.Random(r['key']+900000000)
    t,b = r['gold']
    truth.append([run(t+[b],rng.choices('ab',k=70)) for _ in range(128)])
pred = np.array([list(bytes.fromhex(r['labels'])) for r in rows])
word = (pred==truth).mean(1)
base = np.array([r['P']['correct']/128 for r in old])
target = np.array([r['gold'][0] for r in old])
hits = {a:np.array([r[a] for r in rows])==target for a in ('GG','GT','TG','TT')}
hits['blank'] = np.array([list(bytes.fromhex(r['blank'])[:10]) for r in rows])==target
out = dict(blank_word=word.mean(),P_word=base.mean(),blank_exact=sum(r['exact'] for r in rows))
for a,h in hits.items():
    out[a] = dict(edge=h.mean(),gains=int((h&~hits['GG']).sum()),
                  losses=int((~h&hits['GG']).sum()),slots=h.mean(0).tolist())
out['interaction'] = out['TT']['edge']-out['GT']['edge']-out['TG']['edge']+out['GG']['edge']
for name,delta,threshold in [('classifier',hits['TG'].mean(1)-hits['GG'].mean(1),.02),
                             ('grammar',hits['GT'].mean(1)-hits['GG'].mean(1),.02),
                             ('blank',word-base,.01)]:
    intervals = []
    for j,block in enumerate(delta.reshape(3,448)):
        idx = np.random.default_rng(32801+j).integers(448,size=(10000,448))
        intervals.append(np.quantile(block[idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in intervals):
        if all(l>threshold for l,u in intervals):
            status = 'PASS'
        elif all(u<threshold for l,u in intervals):
            status = 'FAIL'
    out['test_'+name] = dict(mean=delta.mean(),intervals=intervals,status=status)
print(json.dumps(out,indent=2))
