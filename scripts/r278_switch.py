"""Post hoc isolation of the penalty arm's departures from tie-only selection."""
import json
from pathlib import Path
import sys
from r251_exact import count

with (Path(sys.argv[1])/'runs.jsonl').open() as src:
    for r in map(json.loads,src):
        a,b = [bytes.fromhex(r['arms'][k]['table']) for k in ('assist','penalty')]
        if a==b:
            continue
        e = r['evidence']
        raw = bytes.fromhex(e['final'])
        gap = e['loss'][[raw[i+1:i+12] for i in range(0,192,12)].index(b)]-min(e['loss'])
        assert gap>0
        t = bytes([*r['gold'][0],r['gold'][1]])
        print(json.dumps(dict(key=r['key'],gap=gap,delta_hits=count(b,t,70)-count(a,t,70))))
