import json
import random
import subprocess
import sys
from pathlib import Path
import numpy as np

report = {}
for seed in range(17501,17504):
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    data = b''.join(''.join(random.Random(r['key']+500000000).choices('ab',k=4288)).encode() for r in rows)
    payload = dict(H=bytes(x for r in rows for x in r['hard']),
                   S=np.array([r['weights'][r['best']] for r in rows],np.float32).tobytes())
    block = report[seed] = dict(H=[],S=[])
    for j in range(3):
        for arm in ('HS' if (seed+j)%2 else 'SH'):
            p = subprocess.run([sys.argv[2],arm],input=payload[arm]+data,capture_output=True,check=True)
            assert p.stdout==bytes(x for r in rows for x in r['outputs'][arm])
            block[arm].append(int(p.stderr))
print(json.dumps(report,indent=2))
