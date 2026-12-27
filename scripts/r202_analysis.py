"""Audit frequency estimation and compute paired distribution sensitivity."""
from fractions import Fraction
import json
from pathlib import Path
import random
import sys
import numpy as np
from dfa_five import m


def index(t,mask):
    loops = sum(t[2*s:2*s+2].count(s) for s in range(5))
    return 2*(loops & 1)+(bin(mask).count('1') & 1)


def winners(scores):
    return [i for i,x in enumerate(scores) if x==max(scores)]


def expectation(ids,correct):
    return sum(correct[i] for i in ids)/len(ids)


root = Path(sys.argv[1])
prior = json.loads((root/'prior.json').read_text())
rng = random.Random(20200)
counts = np.zeros((4,2),int)
mass = [1,3,3,9]
for cycle in (196,197,198,200,201):
    with open(f'results/r{cycle}/tasks.jsonl') as f:
        for task in map(json.loads,f):
            j = index(*task['gold'])
            counts[j,0] += 1
            counts[j,1] += 9*rng.random()<mass[j]
assert counts[:,0].tolist()==prior['available'] and counts[:,1].tolist()==prior['retained']
ratios = [Fraction(int(x)+1,int(n)+2) for n,x in counts]
assert list(map(float,ratios))==prior['ratios']

files = [map(json.loads,(root/f'{name}.jsonl').open())
         for name in ('tasks','acquired','choices','scores')]
rows = []
for task,log,choice,score in zip(*files,strict=True):
    assert task['key']==log['key']==choice['key']==score['key']
    bank = bytes.fromhex(log['bank'])
    tables = [(list(bank[j:j+10]),bank[j+10]) for j in range(2,len(bank),19)]
    tied = [t for t,e in zip(tables,log['errors']) if e==min(log['errors'])]
    cells = [index(*t) for t in tied]
    assert cells==choice['cells']
    learned = winners([ratios[i] for i in cells])
    assert learned==choice['indices']
    correct = [int(m.equivalent(t,task['gold'])) for t in tied]
    assert sum(correct)<=1 and correct[0]==score['D_exact']
    forward = [mass[i] for i in cells]
    rows.append(dict(key=task['key'],cell=index(*task['gold']),n=len(cells),
                     D=correct[0],O=sum(correct),R=sum(correct)/len(correct),
                     L=expectation(learned,correct),K=expectation(winners(forward),correct),
                     reverse=expectation(winners([-x for x in forward]),correct),
                     selection_ns=choice['selection_ns']))
assert len(rows)==768


def summarize(group,ix=None):
    result = {}
    for name,weights,policy in [('matched',mass,'K'),('base',[1]*4,'R'),
                                ('reversed',mass[::-1],'reverse')]:
        w = np.array([weights[r['cell']] for r in group],float)
        b = result[name] = dict(ess=w.sum()**2/(w@w))
        for k in 'DRLKO':
            b[k] = np.average([r[k] for r in group],weights=w)
        b['P'] = np.average([r[policy] for r in group],weights=w)
        delta = np.array([r['L']-r['R'] for r in group])
        b['gain'] = np.average(delta,weights=w)
        b['positive_mass'] = np.average(np.maximum(delta,0),weights=w)
        b['negative_mass'] = np.average(np.minimum(delta,0),weights=w)
        if ix is not None:
            draws = (w*delta)[ix].sum(1)/w[ix].sum(1)
            b['ci'] = np.quantile(draws,[.025,.975]).tolist()
    return result


report = dict(overall=summarize(rows),ties=sum(r['n']>1 for r in rows),
              informative=sum(r['L']!=r['R'] for r in rows),
              selection_ns=sum(r['selection_ns'] for r in rows))
bounds = []
for i in range(3):
    seed = 20201+i
    group = rows[256*i:256*(i+1)]
    assert [r['key'] for r in group]==list(range(seed*1000,seed*1000+256))
    report[seed] = summarize(group,np.random.default_rng(seed).integers(256,size=(10000,256)))
    bounds.append(report[seed]['matched']['ci'])
report['decision'] = ('PASS' if all(.01<=l<h for l,h in bounds) else
                      'FAIL' if all(h<.01 for l,h in bounds) else 'UNCERTAIN')
with (root/'prior_scores.jsonl').open('x') as out:
    for r in rows:
        print(json.dumps(r),file=out)
with (root/'audit.json').open('x') as out:
    json.dump(report,out,indent=2)
