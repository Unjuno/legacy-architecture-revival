"""Replay with packed mismatch buckets and integer likelihood sums."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
table,positive,full = m.outcome_table(cat)[2:]
groups = {}
for i,c in enumerate(cat):
    groups.setdefault(c[0],[]).append(i)
assert max(map(len,groups.values()))<=16
report = {}
bounds = []
for seed in range(15001,15004):
    src = list(map(json.loads,Path(f'results/r150/{seed}.jsonl').read_text().splitlines()))
    data = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(src)==len(data)==256
    block = report[seed] = {}
    for arm in ('continue','graph','known'):
        graph,language = [],[]
        for r,d in zip(src,data):
            assert r['key']==d['key'] and r['target']==d['target']
            levels = [full]
            for q,y in r[arm]['trace']:
                wrong = full^positive[q] if y else positive[q]
                levels = [(u & ~wrong)|(v & wrong) for u,v in zip(levels+[0],[0]+levels)]
            best = next(filter(bool,levels))
            ties = list(m.candidate_indices(best))
            candidates = {cat[k][0] for k in ties}
            q,y = np.array(r[arm]['trace']).T
            def score(t):
                return sum(19**int(np.count_nonzero(table[k,q]==y)) for k in groups[t])
            winner = max(sorted(candidates),key=score)
            first = ties[0]
            chosen = next(k for k in ties if cat[k][0]==winner)
            v = d[arm]
            assert first==r[arm]['chosen']==v['first'] and chosen==v['chosen']
            assert len(candidates)==v['graphs'] and len(ties)==v['masks']
            gold = r['target']
            graph.append([cat[k][0]==cat[gold][0] for k in (first,chosen)])
            language.append([gold==k for k in (first,chosen)])
        stats = block[arm] = dict(changed=sum(d[arm]['first']!=d[arm]['chosen'] for d in data),
                                 multiple=sum(d[arm]['graphs']>1 for d in data),
                                 us=np.quantile([[d[arm]['extra_ns']/1e3,d[arm]['total_ns']/1e3]
                                                 for d in data],[0,.5,1],axis=0).tolist())
        for name,pairs in [('graph',graph),('language',language)]:
            a,b = np.array(pairs,dtype=int).T
            delta = b-a
            ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,256)).mean(1),[.025,.975])
            stats[name] = [int(a.sum()),int(b.sum()),delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
            if arm=='continue' and name=='graph':
                bounds.append(ci)
report['decision'] = 'UNCERTAIN' if any(l==u for l,u in bounds) else (
    'PASS' if min(l for l,u in bounds)>=.02 else
    'FAIL' if max(u for l,u in bounds)<.02 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
