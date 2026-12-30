"""Verify calibrated decisions and propagate evaluation and panel sampling variation."""
from fractions import Fraction
import json
from pathlib import Path
import sys

import numpy as np
from dfa_five import m


def index(t,a):
    loops = sum(t[2*i:2*i+2].count(i) for i in range(5))
    return 2*(loops%2)+bin(a).count('1')%2


def estimate(labels):
    return [Fraction(labels.count(j)+1,b+1) for j,b in enumerate(prior['available'])]


def evaluate(task,log,choices,score,policies):
    key = task['key']
    assert key==log['key']==score['key'] and set(choices)==set(policies)
    bank = bytes.fromhex(log['bank'])
    candidates = [(list(bank[j:j+10]),bank[j+10]) for j in range(2,len(bank),19)]
    tied = [t for t,e in zip(candidates,log['errors']) if e==min(log['errors'])]
    cells = [index(*c) for c in tied]
    correct = [int(m.equivalent(c,task['gold'])) for c in tied]
    assert sum(correct)<=1 and correct[0]==score['D_exact']
    row = dict(key=key,cells=cells,correct=correct,D=correct[0],O=sum(correct))
    for name,values in policies.items():
        scores = [values[j] for j in cells]
        ids = [i for i,x in enumerate(scores) if x==max(scores)]
        log_entry = choices[name]
        assert log_entry['key']==key and log_entry['cells']==cells and log_entry['indices']==ids
        row[name] = sum(correct[i] for i in ids)/len(ids)
    return row


def bootstrap(batch,labels,seed):
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    panels = np.random.default_rng(seed+900000000).choice(labels,size=(10000,64))
    ratios = np.column_stack([(panels==j).sum(1)+1 for j in range(4)])/(1+np.array(prior['available']))
    fixed = np.array([r['L64'] for r in batch])
    joint = np.broadcast_to(fixed,(len(ix),len(batch))).copy()
    for i,r in enumerate(batch):
        if not r['O'] or len(r['cells'])==1:
            continue
        values = ratios[:,r['cells']]
        selected = values==values.max(axis=1,keepdims=True)
        joint[:,i] = selected[:,r['correct'].index(1)]/selected.sum(1)
    sampled = np.take_along_axis(joint,ix,axis=1)
    summary = {}
    checks = []
    for arm,cut in [('F',.01),('R',0)]:
        ref = np.array([r[arm] for r in batch])
        lo,hi = np.quantile((fixed-ref)[ix].mean(1),[.0125,.9875])
        sensitivity = np.quantile((sampled-ref[ix]).mean(1),[.0125,.9875])
        passed = lo>=cut if arm=='F' else lo>cut
        failed = hi<cut if arm=='F' else hi<=cut
        checks.append(1 if passed and lo<hi else -1 if failed else 0)
        summary[arm] = dict(gain=(fixed-ref).mean(),ci=[lo,hi],joint=sensitivity.tolist(),
                            improved=int(sum(fixed>ref)),worse=int(sum(fixed<ref)))
    return summary,checks


root = Path(sys.argv[1])
prior = json.loads(Path('results/r202/prior.json').read_text())
inputs = [list(map(json.loads,(root/f'{name}.jsonl').open()))
          for name in ('tasks','acquired','choices','scores')]
assert all(len(data)==768 for data in inputs)
rows,flags,report = [],[],{}
for i in range(3):
    seed = 20301+i
    gold = json.loads((root/f'{seed}.panel').read_text())['gold']
    labels = [index(*t) for t in gold]
    policies = dict(F=prior['ratios'],R=[1]*4,K=[9,3,3,1])
    for n in (8,16,64):
        policies[f'L{n}'] = estimate(labels[:n])
    batch = [evaluate(*args,policies) for args in zip(*(data[i*256:(i+1)*256] for data in inputs))]
    assert [r['key'] for r in batch]==list(range(seed*1000,seed*1000+256))
    summary,checks = bootstrap(batch,labels,seed)
    report[seed] = summary
    flags.append(checks)
    rows.extend(batch)
report['totals'] = {k:sum(r[k] for r in rows) for k in ['D','O',*policies]}
report['ties'] = sum(len(r['cells'])>1 for r in rows)
report['selection_ns'] = {k:sum(r[k]['selection_ns'] for r in inputs[2]) for k in policies}
report['checks'] = flags
flags = np.array(flags)
report['decision'] = ('PASS' if np.all(flags==1) else
                      'FAIL' if np.any(np.all(flags==-1,axis=0)) else 'UNCERTAIN')
with (root/'prior_scores.jsonl').open('x') as f:
    for row in rows:
        print(json.dumps(row),file=f)
with (root/'audit.json').open('x') as f:
    json.dump(report,f,indent=2)
