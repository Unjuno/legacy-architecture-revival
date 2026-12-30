"""Recheck archived sums and paired ranks from the stratified experiment."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
report = json.loads((root/'report.json').read_text())
rows = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
assert len(rows)==21
sizes = (2,6,16,64,4,12,32,128)
ratios = {k:[] for k in sizes}
for i,row in enumerate(rows):
    assert row['seed']==52501+i and row['fit']==50901+i%3
    gold = Path(f"results/r517/multi{row['fit']}.bin").read_bytes()
    for j,k in enumerate(sizes):
        table,mask = [row['jobs'][a][str(k)] for a in ('table','mask')]
        expected = sum(sum(gold[p+9:p+17]) for p in range(j*17,len(gold),136))
        assert table[1]==mask[1]==32*expected
        ratios[k].append(table[0]/mask[0])


def stats(values):
    ordered = sorted(values)
    return [ordered[i] for i in (0,5,10,15,20)]


for k in sizes:
    assert report['ratios'][str(k)]==stats(ratios[k])
v = stats(a/b for a,b in zip(ratios[64],ratios[128]))
assert report['interaction']==v
assert report['status']==('PASS' if v[1]>1 else 'FAIL' if v[3]<1 else 'UNCERTAIN')
print('Verified sums and interaction',report['status'])
