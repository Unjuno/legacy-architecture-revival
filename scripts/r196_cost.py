"""Descriptive construction plus resident execution, in seconds per task."""
import json
import sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
audit = json.loads((root/'audit.json').read_text())
rows = list(map(json.loads, (root/'scores.jsonl').open()))
assert len(rows) == {19601:384,19701:768,19801:768,20001:768,23201:768}[rows[0]["key"]//1000]
shared = audit['total_ms']/1000
teacher = shared + audit['teacher_ms']/1000
cost = dict(D=shared, T=teacher, C=teacher+audit['compile_ms']/1000)
if 'B' in rows[0]:
    cost['B'] = teacher
if 'A' in rows[0]:
    cost.update(A=teacher,t=teacher)
report = {}
for k, offline in cost.items():
    accuracy, ns = np.array([r[k] for r in rows]).T
    report[k] = dict(accuracy=accuracy.mean(), batch_us=ns.mean()/1000,
                     construction_s=offline,
                     seconds_by_batches={n: offline+n*ns.mean()/1e9 for n in (100,10000,1000000)})
for flag in (0,1):
    group = [r for r in rows if r['dominant']==flag]
    if not group:
        continue
    report[f'dominant_{flag}'] = dict(n=len(group), changed=sum(r['changed'] for r in group),
        **{k: np.mean([r[k][0] for r in group]) for k in 'DTC'})
    if 'A' in rows[0]:
        report[f'dominant_{flag}']['mean_us'] = {
            k: np.mean([r[k][1] for r in group])/1000 for k in cost}
for a,b in ('DT','DC','TC'):
    delta = np.array([r[b][0]-r[a][0] for r in rows])
    report[a+b] = dict(improved=int(sum(delta>0)), worse=int(sum(delta<0)),
                       equal=int(sum(delta==0)), net_words=int(delta.sum()*64))
with (root/'cost.json').open('x') as out:
    json.dump(report,out,indent=2)
