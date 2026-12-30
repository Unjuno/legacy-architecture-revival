"""Verify each timed output against offline predictions before benchmarking."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r661 import save


def audit(root):
    def read(path):
        return json.loads(path.read_text())
    ref = Path('results/r661')
    predictions = read(ref/'runs.json')['arms']
    quality = read(ref/'report.json')['primary']
    result,times = {},{}
    for arm in ('direct','fusion','student'):
        runs = [read(root/f'{arm}-{j}.json') for j in range(3)]
        latencies = []
        for j,r in enumerate(runs):
            assert r['arm']==arm and r['seed']==66301+j
            order = list(range(17))
            random.Random(r['seed']).shuffle(order)
            assert order==[b['i'] for b in r['rows']]
            rows = sorted(r['rows'],key=lambda b:b['i'])
            assert [len(b['ids']) for b in rows]==[32]*16+[23]
            assert [v for b in rows for v in b['ids']]==predictions[arm]['ids']
            latencies.append([b['ns'] for b in rows])
        assert len({r['size'] for r in runs})==1
        times[arm] = np.median(latencies,axis=0)
        result[arm] = dict(size=runs[0]['size'],peak=max(r['rss'] for r in runs),
                           init_ms=np.median([r['load'] for r in runs])/1e6,
                           full_batch_ms=np.percentile(np.array(latencies)[:,:16]/1e6,[0,50,100]).tolist(),
                           rate=535e9/times[arm].sum())
    draw = np.random.default_rng(65904).integers(17,size=(10000,17))
    for arm in ('direct','student'):
        ratios = times['fusion'][draw].sum(axis=1)/times[arm][draw].sum(axis=1)
        lo,hi = np.percentile(ratios,[2.5,97.5])
        ok = all(result[arm][k]<=result['fusion'][k] for k in ('size','peak'))
        status = 'FAIL' if not ok or hi<2 or quality['status']=='FAIL' else (
            'PASS' if lo>=2 and quality['status']=='PASS' else 'UNCERTAIN')
        result[arm].update(speed=[lo,times['fusion'].sum()/times[arm].sum(),hi],gate=status)
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
