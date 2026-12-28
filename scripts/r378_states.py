"""Necessary DFA state bound for reconstructed clean-answer signatures."""
from pathlib import Path
import json
import sys
import numpy as np


def lower_bound(signatures):
    # Concatenation in breadth-first binary word order, including epsilon.
    prefix = np.arange(1,32)[:,None]
    suffix = np.arange(1,32)
    scale = np.array([1 << (int(x).bit_length()-1) for x in suffix])
    index = (prefix-1)*scale+suffix-1
    assert int(index.max())==510
    # 31 suffix responses fit exactly in a signed 64-bit integer.
    codes = signatures[:,index]@(1<<np.arange(31))
    return 1+(np.diff(np.sort(codes,axis=1),axis=1)!=0).sum(1)


def report(root):
    with np.load(root/'patterns.npz') as f:
        patterns = f['packed']
    out = {}
    for j,a in enumerate('JST'):
        out[a] = {}
        for k,n in enumerate([36,42]):
            bounds = []
            for block in np.split(patterns[:,j,k],24):
                bits = np.unpackbits(block,axis=2).transpose(0,2,1).reshape(-1,511)
                bounds.append(lower_bound(bits))
            counts = np.concatenate(bounds)
            assert len(counts)==384*64
            if a=='T':
                assert counts.max()<=5
            out[a][n] = dict(rows=len(counts),above_five=int(sum(counts>5)),
                             minimum=int(counts.min()),median=float(np.median(counts)),
                             maximum=int(counts.max()))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
