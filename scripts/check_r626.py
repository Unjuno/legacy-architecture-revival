"""Validate review choices and independently replay every query by DFS."""
import json
import random
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from check_r621 import follows
from r626 import base, frame, gold, keys, seeds, stories


def audit(root):
    def load(file):
        return [json.loads(x) for x in (root/file).read_text().splitlines()]
    probes = load('probes.jsonl')
    assert [p['seed'] for p in probes]==[0,*seeds]
    initial = probes[0]['table']
    lexical = {}
    for k in keys:
        def distance(r):
            a,b = frame.grams(k),frame.grams(r)
            return -len(a&b)/len(a|b),r
        lexical[k] = base[min(base,key=distance)]
    truth = [True,False]*24
    results = {}
    uniform = []
    errors = [k for k in keys if gold[k]!=initial[k]]
    for seed,p,row in zip(seeds,probes[1:],load('rows.jsonl'),strict=True):
        assert row['seed']==seed
        alt = p['table']
        order = keys.copy()
        random.Random(seed+20000).shuffle(order)
        def choose(labels):
            different = [k for k in order if initial[k]!=labels[k]]
            return (different+[k for k in order if k not in different])[:2]
        expected = dict(raw=[],random=order[:2],target=choose(alt),lexical=choose(lexical),
                        author=keys,agreed_errors=[k for k in errors if initial[k]==alt[k]])
        cases = list(stories(seed))
        def replay(selected):
            mapping = {k:gold[k] if k in selected else initial[k] for k in keys}
            return [follows(s,[mapping[frame.key(f)] for f in s['facts']],q)
                    for s in cases for q in s['queries']]
        def hits(answers):
            return [a==b for a,b in zip(answers,truth,strict=True)]
        baseline = hits(replay([]))
        assert replay(keys)==truth
        for name,selected in expected.items():
            arm = row['rows'][name]
            assert selected==arm['review'] and replay(selected)==arm['answers']
            h = hits(arm['answers'])
            results.setdefault(name,[]).append([sum(h),sum(a and not b for a,b in zip(h,baseline)),
                sum(b and not a for a,b in zip(h,baseline)),len(set(selected)&set(errors)),
                arm['selection_ns'],arm['update_ns'],arm['run_ns']])
        counts = [sum(hits(replay(pair))) for pair in combinations(keys,2)]
        assert counts==row['uniform']
        uniform.append(np.mean(counts)/48)
    report = dict(errors=errors,uniform_mean=np.mean(uniform),
                  probe_ms=np.percentile([p['probe_ns']/1e6 for p in probes[1:]],[0,50,100]).tolist())
    for name,rows in results.items():
        x = np.array(rows)
        report[name] = dict(accuracy=x[:,0].mean()/48,gains=int(x[:,1].sum()),losses=int(x[:,2].sum()),
                            corrected=int(x[:,3].sum()),time_ns=np.percentile(x[:,4:],[0,50,100],axis=0).tolist())
    d = np.array(results['target'])[:,0]/48-uniform
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    report['primary'] = dict(delta=d.mean(),interval=[lo,hi],seeds=d.tolist(),
        status='UNCERTAIN' if radius==0 else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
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
    for k,v in report.items():
        print(k,v)
