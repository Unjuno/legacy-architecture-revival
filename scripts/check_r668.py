"""Replay policy choices from probabilities using the archived arms."""
import json
from pathlib import Path
import sys
from check_r660 import compare
from r665 import save


def read(path):
    return json.loads(Path(path).read_text())


def check(data):
    rows = read('results/r660/run.json')['result']['rows']
    gold = [r['gold'] for r in rows]
    groups = [r['group'] for r in rows]
    a = read('results/r661/runs.json')['arms']['direct']['ids']
    b = read('results/r667/run.json')['arms']['co']
    assert len(data['train'])==4055 and set(data['train'])=={-1,0,1}
    report = dict(train_gains=data['train'].count(1),train_losses=data['train'].count(-1),
                  oracle=sum(g in (u,v) for g,u,v in zip(gold,a,b,strict=True)))
    for key,arm in data['arms'].items():
        assert all(0<=p<=1 for p in arm['p'])
        pred = [v if p>.5 else u for u,v,p in zip(a,b,arm['p'],strict=True)]
        assert arm['ids']==pred
        report[key] = dict(exact=sum(g==v for g,v in zip(gold,pred)),
                           changes=sum(u!=v for u,v in zip(a,pred)),
                           gains=sum(u!=g==v for u,v,g in zip(a,pred,gold)),
                           losses=sum(u==g!=v for u,v,g in zip(a,pred,gold)))
    report['primary'] = compare(data['arms']['0']['ids'],a,gold,groups,.01)
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(read(root/'run.json'))
    save(root/'report.json',result)
    print(result)
