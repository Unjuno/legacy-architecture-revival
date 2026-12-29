"""Audit the matched solver and compare sets by first subject."""
import json
from pathlib import Path
import sys
import numpy as np
from check_r660 import compare,stats


def save(path,data):
    if path.exists():
        assert json.loads(path.read_text())==data
    else:
        with path.open('x') as f:
            print(json.dumps(data,indent=2),file=f)


def audit(path):
    rows = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    gold = [set(r['gold']) for r in rows]
    groups = [r['group'] for r in rows]
    run = json.loads((path/'runs.json').read_text())
    assert len(rows)==535 and len(run['errors'])==6
    for row in run['errors']:
        assert row['dual']<1e-7 and max(row['scores'],row['sequential'])<1e-8
    pred = {}
    for name,v in run['arms'].items():
        assert len(v['ids'])==535
        assert all(sorted(set(p))==p and 0<=min(p)<=max(p)<217 for p in v['ids'])
        pred[name] = list(map(set,v['ids']))
    assert pred['direct']==pred['student']
    for r,p in zip(rows,pred['direct']):
        assert p==set(np.argsort(-np.array(r['scores']),kind='stable')[:r['counts']['multi']])
    report = {k:stats(v,gold,range(535)) for k,v in pred.items()}
    report['primary'] = compare(pred['student'],pred['fusion'],gold,groups,-.01)
    save(path/'report.json',report)
    print(report)


if __name__=='__main__':
    audit(Path(sys.argv[1]))
