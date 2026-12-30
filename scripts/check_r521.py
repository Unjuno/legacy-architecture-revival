"""Recheck R521 archive against R517 outputs and paired ranks."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
rows = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
r = json.loads((root/'report.json').read_text())
assert len(rows)==41
for j,b in enumerate(rows):
    assert b['seed']==52101+j and b['fit']==50901+j%3
    ref = Path(f"results/r517/multi{b['fit']}.bin").read_bytes()
    target = sum(v for i,v in enumerate(ref) if i%17>=9)*4
    assert all(t[2]==target for t in b['jobs'].values())
for a in ('direct','table','levels'):
    assert sorted(b['jobs'][a][0] for b in rows)[20]/16384==r['ns'][a]
    assert sorted(b['jobs'][a][1] for b in rows)[20]==r['peak'][a]
for name,a,c in [('selector','table','levels'),('executor','direct','table')]:
    values = sorted(b['jobs'][a][0]/b['jobs'][c][0] for b in rows)
    assert r[name]==[values[i] for i in (0,13,20,27,40)]
assert r['status']==('PASS' if r['selector'][1]>=2 else 'FAIL' if r['selector'][3]<2 else 'UNCERTAIN')
print('Verified 41 blocks',r['status'])
