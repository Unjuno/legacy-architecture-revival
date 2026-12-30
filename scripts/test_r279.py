"""Reconstruct disagreement from scalar state traversal and packed bits."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r277 import audit


def packed(t):
    states = [0]
    for i in range(255):
        states.extend(t[2*states[i]:2*states[i]+2])
    return sum(((t[-1]>>s)&1)<<j for j,s in enumerate(states))


def check(r,tables,costs,score):
    bits = list(map(packed,tables))
    p = [19**(max(costs)-c) for c in costs]
    rows = []
    for b,c in zip(bits,costs):
        g = [int(i==min(3,c-min(costs))) for i in range(4)]
        diff = [(b^v).bit_count() for v in bits]
        d = [sum(diff)/(16*511),sum(a*w for a,w in zip(diff,p))/(511*sum(p))]
        rows.append(g+d+[i*j for i in g for j in d])
    for arm,w in weights.items():
        values = [sum(i*j for i,j in zip(row,w)) for row in rows]
        best = max(range(16),key=values.__getitem__)
        chosen = tables.index(bytes.fromhex(r['arms'][arm]['table']))
        assert abs(values[best]-values[chosen])<1e-12
        if best!=chosen:
            near.append([r['key'],arm,best,chosen])


if __name__=='__main__':
    root = Path(sys.argv[1])
    near = []
    if (root/'weights.npy').exists():
        weights = json.loads((root/'fit.json').read_text())['weights']
        assert len(weights)==4 and all(np.isfinite(w).all() for w in weights.values())
    audit(27901,('r277','r278'),check)
    print('Numerical ties',len(near),near[:5])
