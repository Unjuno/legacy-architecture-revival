"""Check the extracted supplier against earlier U and H records."""
import gzip
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r348 import setup,supply

cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{cpu})
_,lib = setup(sys.argv[1],cpu,True)
n = 0
with gzip.open(Path('results/r348/tasks.jsonl.gz'),'rt') as f:
    for i,line in enumerate(f):
        if i%512>=8:
            continue
        row = json.loads(line)
        for c in 'UH':
            bank,j,trace,_ = supply(lib,row['key'],row['gold'],c)
            assert trace==row[c]['trace']
            assert bank.tobytes().hex()==row[c]['pool']
            assert bytes(bank[j,1:]).hex()==row[c]['D']['model']
            n += 1
assert n==48
print('Verified',n,'archived R348 paths')
