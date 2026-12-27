"""Independent exact ranks and retrieval coverage."""
import gzip
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
keys = {r['key'] for r in rows}
lines = []
with gzip.open('results/r343/tasks.jsonl.gz','rt') as f:
    for s in map(json.loads,f):
        if s['key'] in keys:
            assert s['key']==rows[len(lines)]['key']
            t,b = s['gold']
            lines.append(' '.join(map(str,t+[b]+sum(s['D']['trace'],[]))))
raw = subprocess.check_output([sys.argv[2]],input='\n'.join(lines),text=True)
with (root/'ranks.jsonl').open('x') as dst:
    for r,line in zip(rows,raw.splitlines(),strict=True):
        rank,loss,best,ties,*model = map(int,line.split())
        assert bytes(model).hex()==r['X']['model']
        assert best==r['X']['minimum'] and (rank<=1024)==r['X']['covered']
        print(json.dumps(dict(key=r['key'],rank=rank,target_loss=loss,best=best,ties=ties)),file=dst)
print('Verified',len(rows),'global ranks and winners')
