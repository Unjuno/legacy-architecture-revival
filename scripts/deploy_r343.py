"""Post hoc deployment-only check with R234's fixed-size C driver."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys

root = Path(sys.argv[1])
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
peaks = {a:[] for a in 'DTW'}
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for block in range(24):
        rows = [json.loads(next(f)) for _ in range(128)]
        inputs = b''.join(bytes(random.Random(r['key']+900000000).choices(b'ab',k=70*128))
                          for r in rows)
        for a in random.Random(343+block).sample('DTW',3):
            # Driver takes 256 tables and 64 words per table.
            models = b''.join(bytes.fromhex(r[a]['model'])*2 for r in rows)
            labels = b''.join(bytes.fromhex(r[a]['labels']) for r in rows)
            proc = subprocess.run([sys.argv[2],'D'],input=models+inputs,capture_output=True,check=True)
            assert proc.stdout==labels and len(labels)==128*128
            peaks[a].append(int(proc.stderr))
    assert not f.read()
with (root/'native_peak_kib.json').open('x') as f:
    json.dump(peaks,f,indent=2)
print('Verified',24*3*128*128,'native labels')
