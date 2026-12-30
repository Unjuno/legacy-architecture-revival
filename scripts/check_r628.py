"""Exhaustively verify constrained optima and independently traverse every path."""
from itertools import permutations
import json
import math
from pathlib import Path
import random
import sys
import numpy as np
from scipy.stats import t
from r628 import frame, inventories, r626
from check_r621 import follows


def audit(root):
    def read(file):
        return list(map(json.loads,(root/file).read_text().splitlines()))
    probes = read('probes.jsonl')
    assert len(probes)==16
    assignments = set(permutations([0,0,1,1,2,2,3,3]))
    summaries = []
    times = {}
    for i,(spec,obj) in enumerate(zip(inventories(),read('rows.jsonl'),strict=True)):
        seed,forms,gold = spec
        assert obj['seed']==seed
        keys = sorted(gold)
        p,q = probes[2*i:2*i+2]
        for nonce,record in enumerate((p,q)):
            assert record['seed']==seed and record['nonce']==bool(nonce)
            assert sorted(record['scores'])==keys
            for v in record['scores'].values():
                assert len(v)==4 and min(v)>0 and abs(sum(v)-1)<1e-5
        scores = p['scores']
        def top(d):
            return {k:v.index(max(v)) for k,v in d.items()}
        initial,alt = top(scores),top(q['scores'])
        order = keys.copy()
        random.Random(seed+20000).shuffle(order)
        diff = [k for k in order if initial[k]!=alt[k]]
        stable = [k for k in keys if initial[k]==alt[k]!=gold[k]]
        gaps = {k:max(v)-sorted(v)[2] for k,v in scores.items()}
        expected = dict(raw=[],nonce=[],balanced=[],author=keys,shared=stable,
                        disagree=(diff or order)[:1],gap=sorted(order,key=gaps.get)[:1])
        expected.update({f'u{j}':[k] for j,k in enumerate(keys)})
        cases = list(r626.stories(seed,forms,gold,48))
        rows = obj['rows']
        truth = [True,False]*48
        assert rows['author']['answers']==truth and set(rows)==set(expected)
        summary = dict(seed=seed,stable=stable,arms={})
        for name,chosen in expected.items():
            r = rows[name]
            table = r['table']
            assert r['chosen']==chosen
            if name=='balanced':
                sol = tuple(table[k] for k in keys)
                def score(a):
                    return sum(math.log(scores[k][y]) for k,y in zip(keys,a))
                assert sol in assignments and abs(score(sol)-max(map(score,assignments)))<1e-9
            else:
                assert table==(alt if name=='nonce' else initial)|{k:gold[k] for k in chosen}
            answers = [follows(s,[table[frame.key(f)] for f in s['facts']],query)
                       for s in cases for query in s['queries']]
            assert answers==r['answers']
            delta = [int(a==y)-int(b==y) for a,b,y in zip(answers,rows['raw']['answers'],truth)]
            summary['arms'][name] = [sum(a==b for a,b in zip(answers,truth)),
                sum(table[k]!=gold[k] for k in keys),delta.count(1),delta.count(-1)]
            times.setdefault(name,[]).append(r['ns'])
        summaries.append(summary)
    assert len(summaries)==8
    counts = {k:np.array([s['arms'][k] for s in summaries]) for k in times}
    counts['uniform'] = np.mean([counts[f'u{j}'] for j in range(8)],axis=0)
    d = (counts['gap'][:,0]-counts['uniform'][:,0])/96
    radius = t.ppf(.975,7)*np.std(d,ddof=1)/np.sqrt(8)
    lo,hi = d.mean()-radius,d.mean()+radius
    return dict(blocks=summaries,totals={k:v.sum(axis=0).tolist() for k,v in counts.items()},
                probe_ms=[np.percentile([r['ns']/1e6 for r in probes[j::2]],[0,50,100]).tolist() for j in range(2)],
                ns={k:np.percentile(v,[0,50,100],axis=0).tolist() for k,v in times.items()},
                primary=dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if not radius else
                             'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'))


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        with path.open('x') as out:
            print(json.dumps(report,indent=2),file=out)
    print(report['totals'],report['primary'],report['probe_ms'],report['ns']['gap'])
    print([b['stable'] for b in report['blocks']])
