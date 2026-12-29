"""Reconcile replicated programs with the frozen development records."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from r621 import ROOT
from r651 import compare


def read(path):
    return json.loads(path.read_text())


def audit(root):
    ref = read(ROOT/'results/r658/report.json')
    gold = ref['gold']
    result,times,hits = {},{},{}
    for arm in ('sparse','fusion'):
        runs = [read(root/f'{arm}-{j}.json') for j in range(3)]
        outputs = []
        latencies = []
        for j,r in enumerate(runs):
            assert r['arm']==arm and r['seed']==65901+j
            order = list(range(21))
            random.Random(r['seed']).shuffle(order)
            assert order==[b['i'] for b in r['rows']]
            rows = sorted(r['rows'],key=lambda b:b['i'])
            assert [len(b['ids']) for b in rows]==[16]*20+[2]
            outputs.append({k:[v for b in rows for v in b[k]] for k in ('ids','base','size')})
            latencies.append([b['ns'] for b in rows])
        assert outputs[0]==outputs[1]==outputs[2]
        assert len({r['size'] for r in runs})==1
        if arm=='sparse':
            for k,key in [('ids','valid'),('base','base'),('size','valid_size')]:
                assert outputs[0][k]==ref['answers'][key]
        correct = {}
        for k,pred in outputs[0].items():
            assert all(sorted(set(v))==v and 1<=len(v)<=3 and min(v)>=0 and max(v)<190 for v in pred)
            correct[k] = np.array([a==b for a,b in zip(pred,gold,strict=True)],int)
        hits[arm] = correct['ids']
        times[arm] = np.median(latencies,axis=0)
        result[arm] = dict(exact={k:int(v.sum()) for k,v in correct.items()},
                       size=runs[0]['size'],peak=max(r['rss'] for r in runs),
                       init_ms=np.median([r['load'] for r in runs])/1e6,
                       full_batch_ms=np.percentile(np.array(latencies)[:,:20]/1e6,[0,50,100]).tolist(),
                       rate=322e9/times[arm].sum())
    q = compare([hits['sparse']-hits['fusion']],ref['groups'])
    q.pop('status')
    draw = np.random.default_rng(65904).integers(21,size=(10000,21))
    ratios = times['fusion'][draw].sum(axis=1)/times['sparse'][draw].sum(axis=1)
    lo,hi = np.percentile(ratios,[2.5,97.5])
    ok = all(result['sparse'][k]<=result['fusion'][k] for k in ('size','peak'))
    a,b = q['interval']
    status = 'FAIL' if not ok or hi<2 or b<-.01 else 'PASS' if lo>=2 and a>=-.01 else 'UNCERTAIN'
    result.update(quality=q,speed=[lo,times['fusion'].sum()/times['sparse'].sum(),hi],gate=status)
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    path = root/'report.json'
    if path.exists():
        assert read(path)==report
    else:
        with path.open('x') as f:
            print(json.dumps(report,indent=2),file=f)
    print(report)
