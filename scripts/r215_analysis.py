"""Paired all-task decision and prespecified pair diagnostics."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
start = scores[0]['key']//1000
size = {21501:128,21601:512}[start]
assert len(scores)==len(runs)==3*size
assert [s['key'] for s in scores]==[r['key'] for r in runs]


def report(rows):
    totals = {a:sum(s[a] for s in rows) for a in ('base','target','random','expected')}
    for a in ('target','random'):
        totals[a+'_gains'] = sum(s[a]>s['base'] for s in rows)
        totals[a+'_losses'] = sum(s[a]<s['base'] for s in rows)
    return dict(n=len(rows),flips=sum(s.get('flip',0) for s in rows),**totals)


blocks = []
for i in range(3):
    seed = start+i
    rows = scores[size*i:size*(i+1)]
    assert [s['key'] for s in rows]==list(range(seed*1000,seed*1000+size))
    delta = [s['target']-s['expected'] for s in rows]
    boot = np.random.default_rng(seed).choice(delta,(10000,size)).mean(1)
    blocks.append(dict(seed=seed,ci=np.quantile(boot,[.025,.975]).tolist(),
                       pairs=sum(s['pair'] for s in rows),**report(rows)))
decision = ('PASS' if all(.01<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<.01 for b in blocks) else 'UNCERTAIN')
times = {}
for arm in ('base','random','target'):
    ns = [r['scan_ns']+r['base_ns']+(r[arm]['ns'] if arm!='base' and r['ties']==2 else 0)
          for r in runs]
    times[arm] = dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)])
pairs = [s for s in scores if s['pair']]
eligible = [s for s in pairs if s['eligible']]
summary = dict(decision=decision,overall=report(scores),pairs=report(pairs),
               eligible=report(eligible),blocks=blocks,times_ns=times,
               random_split_probability=sum(s['separators'] for s in pairs)/(511*len(pairs)))
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print(summary)
