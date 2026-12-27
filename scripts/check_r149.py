"""Verify mask likelihoods by endpoint counts and catalog membership."""
import sys
import json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
legal = {z[:2] for z in cat}
report = {}
bounds = []
for seed in range(14701,14704):
    prior = list(map(json.loads,Path(f'results/r147/{seed}.jsonl').read_text().splitlines()))
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(prior)==len(rows)==256
    block = report[seed] = {}
    for name in ('T','A'):
        stats = block[name] = dict(unvisited=0,tied=0,missed_minimum=0,unique_truth=0)
        for r,d in zip(prior,rows):
            assert r['target']==d['target']
            gold = cat[d['target']][:2]
            t = gold[0] if name=='T' else tuple(r['A']['machine'][0])
            counts = [[0,0] for _ in range(4)]
            reach = [0]
            for i in range(255):
                reach.extend(t[2*reach[i]:2*reach[i]+2])
            for q,y in r['trace']:
                counts[reach[q]][y] += 1
            stats['unvisited'] += [0,0] in counts
            stats['tied'] += any(a==b for a,b in counts)
            v = d[name]
            loss = [sum(c[1-((a>>i)&1)] for i,c in enumerate(counts)) for a in range(16)]
            assert v['loss']==loss
            if name=='T':
                stats['missed_minimum'] += loss[gold[1]]>min(loss)
                stats['unique_truth'] += loss[gold[1]]==min(loss) and loss.count(min(loss))==1
            else:
                assert loss[r['A']['machine'][1]]==min(loss)
            hint = r['D']['machine'][1]
            def majority(tie):
                return sum(1<<i for i,(a,b) in enumerate(counts) if b>a or (a==b and tie>>i&1))
            valid = [a for a in range(16) if (t,a) in legal]
            assert v['choices']==dict(direct=hint,zero=majority(0),guided=majority(hint),
                                      minimal=min(valid,key=lambda a:(loss[a],a)))
            for k,a in v['choices'].items():
                assert v['exact'][k]==((t,a)==gold)
        if name=='A':
            del stats['missed_minimum'],stats['unique_truth']
        for k in ('direct','zero','guided','minimal'):
            stats[k] = sum(r[name]['exact'][k] for r in rows)
        for left,right in [('zero','direct'),('guided','zero'),('minimal','zero')]:
            delta = np.array([int(r[name]['exact'][left])-int(r[name]['exact'][right]) for r in rows])
            ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,256)).mean(1),[.025,.975])
            stats[left+'-'+right] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
            if name=='T' and left=='zero':
                bounds.append(ci)
report['decision'] = 'UNCERTAIN' if any(l==u for l,u in bounds) else (
    'PASS' if min(l for l,u in bounds)>=.20 else
    'FAIL' if max(u for l,u in bounds)<.20 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
