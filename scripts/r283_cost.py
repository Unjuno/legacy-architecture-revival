"""Check matched evidence and compute a fixed-timing bound for vote-only changes."""
import json
from pathlib import Path
import sys
from r251_exact import run
from test_r250 import student

root = Path(sys.argv[1])


def rows(p):
    with p.open() as f:
        yield from map(json.loads,f)


report = json.loads((root/'summary.json').read_text())
data = list(rows(root/'inputs.jsonl'))
sources = rows(Path('results/r282_retry/runs.jsonl'))
timings = [list(rows(root/f'run{j}.jsonl')) for j in range(2)]
totals = []
for i,(r,src) in enumerate(zip(data,sources,strict=True)):
    assert r['acquisition_key']==src['key']
    ref = src['arms']['0']
    assert r['model']['d']==ref['table']
    bank = bytes.fromhex(r['model']['j'])
    assert student(r['key'],bank).hex()==r['model']['c']
    pool = bytes.fromhex(r['final'])
    assert len(pool)==192 and len(set(pool[k+1:k+12] for k in range(0,192,12)))==16
    for k in range(0,192,12):
        t = pool[k+1:k+12]
        assert pool[k]==sum(run(t,bin(q+1)[3:])!=y for q,y in ref['trace'])
    assert r['build_ns']==sum(r[k+'_ns'] for k in ('direct','pack','compile','other'))
    if len(bank)==13:
        assert bank[2:].hex()==r['model']['c']==r['model']['d']
        assert len(set(r['labels'].values()))==1
    if i%256==0:
        totals.append(dict(g=0,j=0,c=0,collapsed=0))
    for trial in timings:
        assert trial[i]['key']==r['key']
        for arm,ns in trial[i]['samples']:
            if arm!='d':
                totals[-1][arm] += ns
            if arm=='c' and len(bank)==13:
                totals[-1]['collapsed'] += ns

teacher = [min(b['g'],b['j']) for b in totals]
assert abs(sum(teacher)/sum(b['c'] for b in totals)-report['narrow']['speed'])<1e-10
setup = json.loads((root/'meta.json').read_text())['setup_ns']
out = dict(ceiling=sum(teacher)/sum(b['collapsed'] for b in totals),
           block_ceiling=[t/b['collapsed'] for t,b in zip(teacher,totals)],
           setup_ms=setup/1e6,stages_ms={k:sum(r[k+'_ns'] for r in data)/len(data)/1e6
                                        for k in ('direct','pack','compile','other')})
out['amortized_build_ms'] = sum(out['stages_ms'].values())+out['setup_ms']/len(data)
print(json.dumps(out,indent=2))
