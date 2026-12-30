"""Dense replay and shortlex witness check."""
from collections import Counter
import json
import random
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
table = m.outcome_table(cat)[2]
cols = table.T.copy()
report = {}
bounds = []
for seed in range(13001,13004):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    base = list(map(json.loads,open(f'results/r130/{seed}.jsonl')))
    prior = np.bincount(json.load(open(f'results/r123/{seed-700}.fit'))[1],minlength=511)
    block = report[seed] = {}
    for arm in ('eight','hybrid','teacher'):
        group = [x for x in rows if x['arm']==arm]
        assert len(group)==len(base)==256
        for x,r in zip(group,base):
            t = r['target']
            z = r[arm]
            assert (x['target'],x['chosen'],x['key'])==(t,z['chosen'],r['key'])
            diff = np.flatnonzero(table[t]!=table[x['chosen']])
            assert x['shortest']==(m.WORDS[diff[0]] if len(diff) else None)
            assert x['perfect64']==(z['agree']==2**64)
            q,y = np.array(z['trace']).T
            valid = np.arange(len(cat))
            repairs = {}
            for j,a in enumerate(q):
                valid = valid[cols[a,valid]==cols[a,t]]
                if y[j]!=cols[a,t]:
                    alt = y.copy()
                    alt[j] ^= 1
                    repairs[str(j)] = int(np.count_nonzero(cols[q]!=alt[:,None],axis=0).argmin())
            assert repairs==x['singles'] and len(valid)==x['consistent'] and valid[0]==x['fixed']
            initial = random.Random(x['key']).sample(range(511),12)
            loss = np.zeros(len(cat),np.uint8)
            assert len(x['trace'])==24
            for j,(a,v) in enumerate(x['trace']):
                if j<12:
                    assert a==initial[j]
                else:
                    ids = loss.argsort(kind='stable')[:128 if arm=='teacher' else 8]
                    opts = np.flatnonzero(table[ids[0]]!=table[ids[1]])
                    p = table[ids][:,opts].mean(axis=0)
                    score = p*(1-p)
                    ties = opts[score==score.max()]
                    assert a==(ties[prior[ties].argmax()] if arm=='hybrid' else ties[0])
                assert v==cols[a,t]
                loss += cols[a]^v
            assert x['adaptive']==loss.argmin()
        fail = [x for x in group if x['chosen']!=x['target']]
        fixed = [x['fixed']==x['target'] for x in fail]
        ci = np.quantile(np.random.default_rng(seed).choice(fixed,(10000,len(fail))).mean(axis=1),[.025,.975])
        if arm=='teacher':
            bounds.append(ci)
        block[arm] = dict(failed=len(fail),lengths=Counter(len(x['shortest']) for x in fail),
            hidden=sum(x['perfect64'] for x in fail),single=sum(x['target'] in x['singles'].values() for x in fail),
            fixed=sum(fixed),ci=ci.tolist(),adaptive=sum(x['adaptive']==x['target'] for x in fail),
            fixed_loss=sum(x['target']==x['chosen']!=x['fixed'] for x in group),
            adaptive_loss=sum(x['target']==x['chosen']!=x['adaptive'] for x in group))
report['decision'] = 'PASS' if min(x[0] for x in bounds)>=.5 else 'FAIL' if max(x[1] for x in bounds)<.5 else 'UNCERTAIN'
print(json.dumps(report,indent=2))
