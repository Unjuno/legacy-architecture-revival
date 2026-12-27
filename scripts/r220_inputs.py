"""Rebuild historical timing inputs only, no fitting."""
import hashlib
import json
from pathlib import Path
import sys
from prefix_replay import full_pool

root = Path(sys.argv[1])
root.mkdir()
old = Path('results/r219')
with (root/'inputs.jsonl').open('x') as out:
    for t,r in zip((old/'tasks.jsonl').open(),(old/'runs.jsonl').open(),strict=True):
        t,r = json.loads(t),json.loads(r)
        assert t['key']==r['key']
        if r['ties']==4:
            pool = full_pool(t)
            assert hashlib.sha256(pool.tobytes()).hexdigest()==r['digest']
            assert pool[0,0]==pool[3,0]<pool[4,0]
            print(json.dumps(dict(key=r['key'],tables=pool[:4,1:].tolist())),file=out)
