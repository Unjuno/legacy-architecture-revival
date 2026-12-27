"""Recompute selector scores and check product equivalence before aggregation."""
import json
import random
import sys
from pathlib import Path
import numpy as np
from dfa_five import m

root = Path(sys.argv[1])
beta = json.loads((root/'selector.json').read_text())['beta']
inputs = [map(json.loads,(root/f'{name}.jsonl').open())
          for name in ('tasks','acquired','selected','scores')]
rows = []
for task,log,record,check in zip(*inputs,strict=True):
    key = task['key']
    assert key==log['key']==record['key']==check['key']
    bank = bytes.fromhex(log['bank'])
    candidates = []
    scores = []
    for j,error in enumerate(log['errors']):
        if error!=min(log['errors']):
            continue
        start = 2+19*j
        t = list(bank[start:start+10])
        mask = bank[start+10]
        candidates.append((t,mask))
        # Derive initial loss by subtracting adaptive errors from the final loss.
        extra = sum(m.accepts(t,mask,m.WORDS[q])!=y for q,y in log['trace'])
        features = [log['ranks'][j]/1024, error-extra,
                    sum(t[2*h:2*h+2].count(h) for h in range(5)),
                    len(set(t)),bin(mask).count('1'),
                    log['mismatch'][j]/256 if log['mismatch'] else 0]
        scores.append(sum(a*b for a,b in zip(features,beta)))
    n = len(candidates)
    if n==1:
        scores = [0.]
    np.testing.assert_allclose(scores,record['scores'],atol=1e-12)
    pick = record['chosen']
    assert scores[pick]>=max(scores)-1e-12
    assert pick==int(np.argmax(record['scores']))
    table = record['table']
    assert candidates[pick]==(table[:10],table[10])
    correct = [int(m.equivalent(c,task['gold'])) for c in candidates]
    assert sum(correct)<=1 and correct[0]==check['D_exact']
    raw = ''.join(random.Random(key+500000000).choices('ab',k=64*70))
    words = [raw[j:j+70] for j in range(0,len(raw),70)]
    truth = [m.accepts(*task['gold'],w) for w in words]
    def hits(c):
        return sum(m.accepts(*c,w)==y for w,y in zip(words,truth))
    assert hits(candidates[0])==64*check['D'][0]
    rows.append(dict(key=key,n=n,D=correct[0],E=correct[pick],C=check['C_exact'],
                     R=sum(correct)/n,O=sum(correct),changed=int(pick!=0),
                     D_hits=hits(candidates[0]),E_hits=hits(candidates[pick]),
                     C_hits=int(64*check['C'][0]),selection_ns=record['selection_ns'],
                     direct_ns=log['total_ns'],bank_ns=log['teacher_ns'],
                     probe_ns=log['compile_ns']))
assert len(rows)==768


def summarize(group):
    totals = {k:sum(r[k] for r in group) for k in group[0] if k not in ('key','n')}
    totals.update(ties=sum(r['n']>1 for r in group),
                  fixed=sum(r['E']>r['D'] for r in group),
                  broken=sum(r['E']<r['D'] for r in group))
    return totals


report = {'overall':summarize(rows)}
bounds = []
for i in range(3):
    seed = 20101+i
    batch = rows[256*i:256*(i+1)]
    assert [r['key'] for r in batch]==list(range(seed*1000,seed*1000+256))
    delta = [r['E']-r['D'] for r in batch]
    draws = np.random.default_rng(seed).choice(delta,size=(10000,256))
    ci = np.quantile(draws.mean(1),[.025,.975]).tolist()
    bounds.append(ci)
    report[seed] = dict(ci=ci,**summarize(batch))
report['decision'] = ('PASS' if all(.01<=l<h for l,h in bounds) else
                      'FAIL' if all(h<.01 for l,h in bounds) else 'UNCERTAIN')
with (root/'equivalence.jsonl').open('x') as out:
    for r in rows:
        print(json.dumps(r),file=out)
with (root/'audit.json').open('x') as out:
    json.dump(report,out,indent=2)
