"""Replay labels, constrained decisions and final minimum loss."""
import json
import random
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

folder = Path(sys.argv[1])
catalog = m.build_catalog()
table = m.outcome_table(catalog)[2]
cols = table.T.copy()
arms = ['first','uniform','learned','teacher']
excluded = {json.loads(x)['target'] for x in open('results/r122/tasks.jsonl')}
pool = sorted(set(range(len(table))) - excluded)
report = {}
for seed in (12301,12302,12303):
    train, labels = json.loads((folder/f'{seed}.fit').read_text())
    counts = np.bincount(labels,minlength=511)
    rows = list(map(json.loads,open(folder/f'{seed}.jsonl')))
    sample = random.Random(seed).sample(pool,2304)
    assert train == sample[:2048] and len(rows)==512
    for i,r in enumerate(rows):
        key = seed*10000+2048+i//2
        assert r['target']==sample[2048+i//2] and key==r['key'] and r['noise']==(i%2)*.05
        for arm in arms:
            chosen, ns, trace = r[arm]
            flip = random.Random(key+900000000)
            rng = random.Random(key)
            initial = rng.sample(range(511),12)
            loss = np.zeros(len(table),np.uint8)
            assert len(trace)==24 and ns>0
            for j,(q,y) in enumerate(trace):
                assert y == (int(table[r['target'],q]) ^ (flip.random()<r['noise']))
                if j < 12:
                    assert q == initial[j]
                else:
                    ids = np.argsort(loss,kind='stable')[:128]
                    choices = np.where(table[ids[0]] != table[ids[1]])[0]
                    if arm=='teacher':
                        p = table[ids][:,choices].mean(axis=0)
                        expected = choices[(p*(1-p)).argmax()]
                    elif arm=='learned':
                        expected = choices[counts[choices].argmax()]
                    elif arm=='uniform':
                        expected = rng.choice(choices)
                    else:
                        expected = choices[0]
                    assert q==expected
                loss += cols[q] ^ y
            assert chosen==np.flatnonzero(loss==loss.min())[0]
    for noise in (0,.05):
        cases = [r for r in rows if r['noise']==noise]
        hits = np.array([[int(r[a][0]==r['target']) for a in arms] for r in cases])
        delta = hits[:,2]-hits[:,0]
        means = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
        report[f'{seed}/{noise}'] = dict(correct=hits.sum(0).tolist(),
            median_us=(np.median([[r[a][1] for a in arms] for r in cases],axis=0)/1000).tolist(),
            gains=int(sum(delta>0)), losses=int(sum(delta<0)),
            difference=delta.mean(),ci=np.quantile(means,[.025,.975]).tolist())
print(json.dumps(report,indent=2))
