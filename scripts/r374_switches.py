"""Post hoc feedback diagnostics. Gold data enter here only after collection."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r350 import votes


def summarize(root):
    out = {}
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for r in map(json.loads,src):
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            v = votes(bank[:,1:])
            t,b = r['gold']
            hit = (bank[:,1:]==t+[b]).all(axis=1)
            for policy,control in ('BF','MR'):
                trace = r[policy]['trace']
                def cost(n):
                    return sum(r['w'][(q+1).bit_length()-1]*(v[q]!=y) for q,y in trace[:n])
                old,new = cost(36),cost(42)
                def state(c):
                    if not hit.any():
                        return 'absent'
                    return 'leading' if c[hit].item()==c.min() else 'behind'
                label = state(old)+'-'+state(new)
                d = out.setdefault(policy+control,{}).setdefault(label,dict(tasks=0,changed=0,gains=0,losses=0))
                d['tasks'] += 1
                d['changed'] += int({q for q,y in trace[42:]}!={q for q,y in r[control]['trace'][42:]})
                delta = int(r[policy]['exact'])-int(r[control]['exact'])
                d['gains'] += int(delta>0)
                d['losses'] += int(delta<0)
    return out


if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
