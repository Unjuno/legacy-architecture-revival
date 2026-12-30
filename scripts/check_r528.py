"""Recompute every timing statistic and checksum from the archives."""
import json
from pathlib import Path
from r517 import fixture, sizes

_,targets,_ = fixture()
for run,methods,limit in [(528,['table','mask'],2),(529,['mask','rows'],1.25),(530,['rows','delta'],1.10)]:
    root = Path(f'results/r{run}')
    report = json.loads((root/'report.json').read_text())
    rows = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
    assert len(rows)==21
    arms = [s+'_'+m for s in ['mlp','levels'] for m in methods]
    intervals = []
    for k,n in enumerate(sizes):
        cell = report['cells'][str(n)]
        times = {a:[] for a in arms}
        for i,r in enumerate(rows):
            assert r['seed']==run*100+i+1 and r['fit']==50901+i%3
            assert set(r['jobs'])==set(arms)
            records = targets['multi'+str(r['fit']),1]
            expected = sum(records[17*(8*t+k)+9] for t in range(512))
            for a in arms:
                ns,total = r['jobs'][a][str(n)]
                assert total==expected*32 and ns>0
                times[a].append(ns)
        def ranks(data):
            v = sorted(data)
            return [v[0],v[5],v[10],v[-6],v[-1]]
        for a in arms:
            assert cell['ns'][a]==ranks(x/(512*32) for x in times[a])
        for i,j in [(0,1),(2,3),(0,3),(1,3)]:
            a,b = arms[i],arms[j]
            vals = ranks(x/y for x,y in zip(times[a],times[b]))
            assert vals==cell['ratios'][a+'/'+b]
            if n==64 and j==i+1 and i in (0,2):
                intervals.append(vals)
    decision = ('FAIL' if any(v[3]<limit for v in intervals) else
                'PASS' if all(v[1]>=limit for v in intervals) else 'UNCERTAIN')
    assert len(intervals)==2 and report['status']==decision
    print(run,decision)
