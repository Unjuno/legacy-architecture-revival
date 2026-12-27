"""Post hoc exact recoveries and direct canonical component matches."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
out = {}
def contrast(x,y):
    delta = np.array(x,int)-np.array(y,int)
    return dict(gained=int(sum(delta>0)),lost=int(sum(delta<0)),unchanged=int(sum(delta==0)))

for a in 'CDGU':
    out[a+'_A_vs_F'] = contrast(*[[r[s][a]['exact'] for r in rows] for s in 'AF'])
for s in 'FA':
    out[s+'_G_vs_U'] = contrast(*[[r[s][a]['exact'] for r in rows] for a in 'GU'])
    tables = [bytes.fromhex(r[s]['D']['model']) for r in rows]
    edges = [sum(x!=y for x,y in zip(t[:10],r['gold'][0])) for t,r in zip(tables,rows)]
    out[s+'_D'] = dict(edge_errors=np.bincount(edges,minlength=11).tolist(),
                       mask_matches=sum(t[10]==r['gold'][1] for t,r in zip(tables,rows)),
                       constant_masks=sum(t[10] in (0,31) for t in tables))
print(json.dumps(out,indent=2))
