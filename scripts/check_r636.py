"""Reconstruct quality and speed intervals from isolated workers."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r636 import arms,ROOT


def interval(x):
    margin = t.ppf(.975,11)*np.std(x,ddof=1)/np.sqrt(12)
    return [np.mean(x)-margin,np.mean(x),np.mean(x)+margin]


def audit(root):
    ref = json.loads((ROOT/'results/r635/report.json').read_text())['report']['rows'][3::4]
    assert len(ref)==12
    report,latency,quality = {},{},{}
    for name in arms:
        runs = [json.loads((root/f'{name}-{i}.json').read_text()) for i in range(3)]
        times = []
        for i,r in enumerate(runs):
            assert r['seed']==63601+i and r['name']==name
            rows = sorted(r['rows'],key=lambda v:v['i'])
            assert [v['i'] for v in rows]==list(range(12))
            for row,base in zip(rows,ref):
                y = row['labels']
                assert y==base['results'][name]['labels']
                hits = [a==b for a,b in zip(y,base['gold'],strict=True)]*2
                assert row['answers']==[all(hits[j:j+d]) for j in range(6) for d in range(1,5)]
                p = sum(hits)/12
                acc = np.mean([(1+p**d-(1-p)*p**(d-1)/3)/2 for d in (2,3,4)])
                assert np.isclose(acc,base['results'][name]['accuracy'])
            times.append([v['ns'] for v in rows])
        latency[name] = np.median(times,axis=0)
        quality[name] = np.array([v['results'][name]['accuracy'] for v in ref])
        assert len({r['bytes'] for r in runs})==1
        report[name] = dict(rss=[r['rss'] for r in runs],payload=runs[0]['bytes'],
            accuracy=quality[name].mean(),ms=np.percentile(np.array(times)/1e6,[0,50,100]).tolist(),
            load_ms=np.median([r['load_ns'] for r in runs])/1e6)
    for name in arms[1:]:
        a,b = report[name],report['embedding']
        q = interval(quality[name]-quality['embedding'])
        speed = interval(latency['embedding']/latency[name])
        resources = max(a['rss'])<=max(b['rss']) and a['payload']<=b['payload']
        status = 'FAIL' if not resources or q[2]<-.01 or speed[2]<2 else (
            'PASS' if q[0]>=-.01 and speed[0]>=2 else 'UNCERTAIN')
        a.update(quality_delta=q,speed=speed,gate=status)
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
    print(report)
