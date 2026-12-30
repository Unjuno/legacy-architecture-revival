"""Reconstruct every coverage arm, independently traverse edges and test H2 quality."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from scipy.stats import t
from r624 import base, controls, follows, forms, frame, gen, gold, keys, stories


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    votes = meta['votes']
    assert sorted(votes)==keys and votes==json.loads((root/'probes.json').read_text())['votes']
    records = iter(map(json.loads,(root/'rows.jsonl').read_text().splitlines()))
    metrics = {}
    for seed in range(62401,62413):
        arms = {}
        for n in (0,2,3,4):
            subset = meta['setup'][f'{seed}_{n}'][0]
            assert subset==[k for i,r in enumerate(gen.REL)
                            for k in random.Random(seed+100*i).sample(forms[r],4)[:n]]
            table = base | {k:votes[k] for k in subset}
            arms.update({f'{n}_{k}':v for k,v in controls(table,seed).items()})
            arms[f'{n}_author'] = frame.bind(base | {k:gold[k] for k in subset})
        for s in stories(seed):
            obj = next(records)
            assert obj['id']==s['story_id'] and obj['seed']==seed
            row = obj['row']
            assert set(row)==set(arms)|{'teacher'}
            truth = [gold[frame.key(f)] for f in s['facts']]
            assert [follows(s,truth,q) for q in s['queries']]==[True,False]
            for name,r in row.items():
                if name!='teacher':
                    assert r['labels']==arms[name](s['facts'])
                assert r['answers']==[follows(s,r['labels'],q) for q in s['queries']]
                p,neg = r['answers']
                metrics.setdefault(name,[]).append([p,not neg,r['ns']/1000])
    assert next(records,None) is None
    report = {}
    for k,rows in metrics.items():
        a = np.array(rows)
        wins = a[:,:2]
        d = wins-np.array(metrics['teacher'])[:,:2]
        report[k] = dict(accuracy=wins.mean(),positive=wins[:,0].mean(),negative=wins[:,1].mean(),
                         gain=int((d>0).sum()),loss=int((d<0).sum()),
                         us=np.percentile(a[:,2],[0,50,100]).tolist())
    diff = (np.array(metrics['4_exact'])[:,:2]-np.array(metrics['teacher'])[:,:2]).reshape(12,-1).mean(1)
    radius = t.ppf(.975,11)*diff.std(ddof=1)/np.sqrt(12)
    lo,hi = diff.mean()-radius,diff.mean()+radius
    report['quality'] = dict(delta=diff.mean(),interval=[lo,hi],seeds=diff.tolist(),
                             decision='PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as out:
            print(json.dumps(report,indent=2),file=out)
    for k,r in report.items():
        print(k,r.get('accuracy',r),r.get('us',[0,0])[1])
