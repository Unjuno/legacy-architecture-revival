"""Check pairing, invariance and conditional net estimates from raw logs."""
import json
import statistics as stats
import sys
from pathlib import Path


def read(path):
    rows = list(map(json.loads,(path/'runs.jsonl').read_text().splitlines()))
    data = {(s,r,h,a):v for s,r,h,a,*v in rows}
    assert len(data)==len(rows)==432
    for i in range(0,len(rows),2):
        a,b = rows[i:i+2]
        assert a[:3]==b[:3] and {a[3],b[3]}=={'A','U'}
    return data


root = Path(sys.argv[1])
old = read(Path('results/r463'))
new = read(root)
for key,v in new.items():
    assert min(v[:2])>0
    assert v[2]==old[key][2] and v[-3:]==old[key][-3:]

summary = json.loads((root/'summary.json').read_text())
report = {}
for h in (1,2,4):
    k = str(h*80000)
    report[k] = {}
    for name,data in [('isolated',old),('paired',new)]:
        ranges = []
        for g in summary['units']:
            s = g['seed']
            diffs = [sum(data[s,r,h,'A'][:2])-sum(data[s,r,h,'U'][:2]) for r in range(3)]
            ranges.append(max(diffs)-min(diffs))
            if name=='paired':
                net = stats.median(d+a-u for d,a,u in zip(
                    diffs,g[k]['A']['build'],g[k]['U']['build']))
                assert net==g[k]['processing']
                for m in ('actual','expected'):
                    assert net+40000*g['work'][m]==g[k][m]
        report[k][name] = dict(median_ns=stats.median(ranges),ranges_ns=ranges)
with (root/'spread.json').open('x') as f:
    print(json.dumps(report,indent=2),file=f)
