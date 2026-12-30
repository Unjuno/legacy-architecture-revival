"""Store compact models and separately report construction components."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

root,source = map(Path,sys.argv[1:])
audit = json.loads((root/'audit.json').read_text())
archive = root/'inputs'
archive.mkdir()
for name in ['acquired','scores','24201','24202','24203']:
    shutil.copyfile(source/f'{name}.jsonl',archive/f'{name}.jsonl')
rows = list(map(json.loads,(archive/'acquired.jsonl').open()))
sizes = [len(bytes.fromhex(r['bank'])) for r in rows]
assert len(rows)==768 and min(sizes)>11
assert sizes.count(13)==audit['majority']['n']==638
for r,size in zip(rows,sizes):
    bank = bytes.fromhex(r['bank'])
    n = int.from_bytes(bank[:2],'little')
    assert len(r['compiled'])==len(r['model'])==11
    if n:
        assert size==10+n*19 and n<=1024
        weights = [int.from_bytes(bank[i+11:i+19],'little') for i in range(10,size,19)]
        assert sum(weights)==int.from_bytes(bank[2:10],'little') and min(weights)>0
        assert 2*weights[0]<=sum(weights)
    else:
        assert size==13 and list(bank[2:])==r['model']
cpu = next(x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name'))
report = dict(cpu=cpu,python=sys.version,numpy=np.__version__,
              compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0],
              teacher_mean_bytes=float(np.mean(sizes)),teacher_range=[min(sizes),max(sizes)],
              student_bytes=11,component_ns={k:np.percentile([r[k] for r in rows],[0,50,100]).tolist()
              for k in ('total_ns','teacher_ns','compile_ns')})
with (root/'components.json').open('x') as f:
    json.dump(report,f,indent=2)
