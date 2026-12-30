"""Reconcile compact workers with the reverse-checked R603 reference."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.stats import t
from r604 import arms,compact
from r602 import terms


def interval(a):
    radius = t.ppf(.9875,7)*a.std(ddof=1)/np.sqrt(8)
    return [a.mean()-radius,a.mean(),a.mean()+radius]


def audit(root):
    toy = {word:(str(i*32),) for i,word in enumerate(terms)}
    graph = {str(i*32):(() if not i else (str((i-1)*32),)) for i in range(5)}
    for arm in ['eager','lazy']:
        fn = compact(toy,graph,arm)
        assert fn.statistics()['filled']==(5 if arm=='eager' else 0)
        assert fn(terms[1])==24 and fn(terms[4])==31
        for bad in [dict(graph, **{'129':()}),dict(reversed(graph.items()))]:
            try:
                compact(toy,bad,arm)
            except ValueError:
                continue
            raise AssertionError('invalid ordering accepted')
    previous = Path(__file__).resolve().parents[1]/'results/r603/runs.jsonl'
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for seed,row,old in zip(range(60301,60309),rows,map(json.loads,previous.read_text().splitlines()),strict=True):
        assert row['seed']==old['seed']==seed
        assert row['output']==old['shared']['output']==old['compiled']['output']
        assert len(bytes.fromhex(row['output']))==65536
        assert row['eager']['payload_bytes']==row['lazy']['payload_bytes']
        assert 0<row['lazy']['filled']<=row['eager']['filled']==82115
        for arm in arms:
            rec = row[arm]
            assert len(rec['ns'])==5 and min(np.diff([0]+rec['ns']))>0
            assert rec['rss_kib'][1]>=rec['rss_kib'][0]>0
            assert min(rec['prep'])>0
    report = {}
    times,peak = {},{}
    for arm in arms:
        times[arm] = np.array([r[arm]['ns'] for r in rows])/1e6
        peak[arm] = np.array([r[arm]['rss_kib'][1] for r in rows])
        prep = np.array([sum(r[arm]['prep']) for r in rows])/1e6
        report[arm] = dict(mean_ms=times[arm].mean(0).tolist(),
                           range_ms=np.quantile(times[arm],[0,.5,1],axis=0).tolist(),
                           peak_kib=np.quantile(peak[arm],[0,.5,1]).tolist(),
                           with_parse_ms=(prep+times[arm][:,-1]).mean())
        print(arm,times[arm].mean(0),report[arm]['peak_kib'],report[arm]['with_parse_ms'])
    saved = interval(1-times['lazy'][:,-1]/times['shared'][:,-1])
    freed = interval(peak['compiled']-peak['lazy'])
    extra = interval(peak['lazy']-peak['shared'])
    status = ('PASS' if saved[0]>=.5 and freed[0]>0 else
              'FAIL' if saved[2]<.5 or freed[2]<=0 else 'UNCERTAIN')
    report.update(saving=saved,freed_kib=freed,extra_kib=extra,status=status,
                  shared_peak='PASS' if extra[2]<=0 else 'FAIL' if extra[0]>0 else 'UNCERTAIN')
    print(status,saved,freed,extra,report['shared_peak'])
    print(rows[0]['lazy']['payload_bytes'],np.mean([r['lazy']['filled'] for r in rows]))
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
