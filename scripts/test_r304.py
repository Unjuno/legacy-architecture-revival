"""Audit all retained rows against their source trace."""
from pathlib import Path
import json
import sys
from test_r303 import check

root = Path(sys.argv[1])
with open('results/r300/tasks.jsonl') as src:
    traces = {r['key']:r['trace'] for r in map(json.loads,src)}
with (root/'runs.jsonl').open() as f:
    for i,r in enumerate(map(json.loads,f)):
        assert r['order']==('RS' if i%2 else 'SR')
        start = (30001+i//8)*1000+12*(1+i%8)
        assert r['keys']==list(range(start,start+12))
        raw = (root/f'{i:02}.bin').read_bytes()
        assert len(raw)==147456
        for j,k in enumerate(r['keys']):
            check(raw[12288*j:12288*(j+1)],5,traces[k])
assert i==23
print('Verified 294912 rows across 288 distinct shortlists')
