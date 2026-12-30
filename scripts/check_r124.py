"""Independent R124 policy replay with stable sorting."""
import sys
import random
import json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
table = m.outcome_table(cat)[2]
cols = table.T.copy()
pool = set(range(len(cat)))
for path in [Path('results/r122/tasks.jsonl'), *Path('results/r123').glob('*.jsonl')]:
    pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())
for seed in range(12301,12304):
    pool.difference_update(json.loads(Path(f'results/r123/{seed}.fit').read_text())[0])
report = {}
for seed in range(12401,12404):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows] == random.Random(seed).sample(sorted(pool),256)
    prior = np.bincount(json.loads(Path(f'results/r123/{seed-100}.fit').read_text())[1],minlength=511)
    hits = {}
    stats = {}
    for arm,k in [('first',2),('freq',2),('eight',8),('hybrid',8),('teacher',128)]:
        for i,row in enumerate(rows):
            key = seed*1000+i
            noise = random.Random(key+900000000)
            initial = random.Random(key).sample(range(511),12)
            loss = np.zeros(len(cat),np.uint8)
            chosen,ns,trace = row[arm]
            assert len(trace)==24 and ns>0 and key==row['key']
            for j,(q,y) in enumerate(trace):
                assert y == int(cols[q,row['target']]) ^ int(noise.random()<.05)
                if j<12:
                    assert q==initial[j]
                else:
                    ids = loss.argsort(kind='stable')[:k]
                    options = np.where(table[ids[0]] ^ table[ids[1]])[0]
                    p = table[ids][:,options].mean(axis=0)
                    score = p*(1-p)
                    ties = options[score==score.max()]
                    assert q == (ties[prior[ties].argmax()] if arm in ('freq','hybrid') else ties[0])
                loss += cols[q]^y
            assert chosen==np.flatnonzero(loss==loss.min())[0]
            assert m.equivalent(cat[chosen][:2],cat[row['target']][:2])==(chosen==row['target'])
        hits[arm] = np.array([int(r[arm][0]==r['target']) for r in rows])
        stats[arm] = [int(sum(hits[arm])),np.median([r[arm][1] for r in rows])/1e6]
    for other in ['freq','eight']:
        delta = hits['hybrid']-hits[other]
        draws = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
        stats['hybrid-'+other] = [int(sum(delta>0)),int(sum(delta<0)),delta.mean(),*np.quantile(draws,[.0125,.9875])]
    report[seed] = stats
print(json.dumps(report,indent=2))
