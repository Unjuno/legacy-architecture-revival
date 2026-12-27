"""Check original R341 paths against archived outputs with the updated native code."""
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments/faustus_minimal/dfa_reconstruction'))
from r339 import setup,task

_,lib = setup(sys.argv[1],0,True)
checked = 0
with gzip.open('results/r341/tasks.jsonl.gz','rt') as src:
    for i,line in enumerate(src):
        if i%2048 >= 8:
            continue
        old = json.loads(line)
        row = task(lib, old['key'], old['gold'], None, True, policies='DQ')
        assert old['pool']==row['pool']
        for a in 'DQ':
            for k in ('trace','model','labels','correct','exact'):
                assert old[a][k]==row[a][k]
            checked += 1
assert checked==48
print('Reproduced',checked,'R341 paths')
