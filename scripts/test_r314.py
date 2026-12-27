"""Check order, source IDs, measurements and identical shortlist digests."""
import json
from pathlib import Path
import sys

pairs = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
assert len(pairs)==24
for i,p in enumerate(pairs):
    assert p['order']==('FP' if i%2 else 'PF')
    for a in 'PF':
        assert len(p[a]['rows'])==16 and p[a]['setup']>0
        assert p[a]['peak']*1024>p[a]['capacity']>0
    for j,(x,y) in enumerate(zip(p['P']['rows'],p['F']['rows'])):
        assert x['key']==y['key']==1000*(31301+i//8)+16*(i%8)+j
        assert x['digest']==y['digest'] and len(bytes.fromhex(x['digest']))==32
        for field in ('observe','scan','active','execute'):
            assert min(x[field],y[field])>0
print('Verified 384 paired shortlist records')
