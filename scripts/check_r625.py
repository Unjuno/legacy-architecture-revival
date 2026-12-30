"""Independent vote reduction and paired answer transitions."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest
from r624 import ROOT, frame, gen, gold, keys, stories, follows


def audit(root):
    cases = [s for seed in range(62401,62413) for s in stories(seed)]
    refs = [json.loads(line) for line in (ROOT/'results/r624/rows.jsonl').read_text().splitlines()]
    rows = iter(map(json.loads,(root/'votes.jsonl').read_text().splitlines()))
    report = {}
    for seed in range(62501,62513):
        votes = {k:Counter() for k in keys}
        ns = 0
        for i in range(1,6):
            row = next(rows)
            assert (row['seed'],row['i'])==(seed,i)
            ns += row['score_ns']+row['update_ns']
            for k,y in zip(keys,row['y'],strict=True):
                assert type(y) is int and y in range(4)
                votes[k][y]+=1
            if i not in (1,5):
                continue
            bank = {k:sorted(c,key=lambda y:(-c[y],y))[0] for k,c in votes.items()}
            assert bank==row['bank']
            execute = frame.executor(bank,gen.REL)
            gains = losses = correct = 0
            for s,ref in zip(cases,refs,strict=True):
                assert s['story_id']==ref['id']
                labels,answers = execute(s)
                assert answers==[follows(s,labels,q) for q in s['queries']]
                for a,b,y in zip(answers,ref['row']['4_exact']['answers'],[True,False],strict=True):
                    correct += a==y
                    gains += a==y and b!=y
                    losses += a!=y and b==y
            report.setdefault(str(i),[]).append(dict(seed=seed,ns=ns,gain=gains,loss=losses,
                accuracy=correct/288,errors=[k for k in keys if bank[k]!=gold[k]]))
    assert next(rows,None) is None
    for i in ('1','5'):
        values = report[i]
        n = sum(not v['errors'] for v in values)
        lo,hi = binomtest(n,12).proportion_ci()
        report[i+'_summary'] = dict(perfect=n,interval=[lo,hi],
            mean_accuracy=np.mean([v['accuracy'] for v in values]),
            ms=np.percentile([v['ns']/1e6 for v in values],[0,50,100]).tolist(),
            status=('PASS' if lo>=.9 else 'FAIL' if hi<.9 else 'UNCERTAIN') if i=='5' else 'control')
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
    print(report['1_summary'],report['5_summary'])
