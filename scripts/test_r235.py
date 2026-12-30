"""Exhaustive short words, empty input, merging paths and invalid symbols."""
import ctypes as ct
import itertools
import sys

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r235 import encode, kernel

fn = kernel(sys.argv[1])
buf = (ct.c_uint8*64)()
for row in [[0]*10+[1],[1,2,3,0,1,4,2,3,4,0,21],[4]*10+[16]]:
    models,_ = encode(row)
    for n in range(7):
        words = list(itertools.product(range(2),repeat=n))*(64>>n)
        raw = bytes(97+s for w in words for s in w)
        labels = []
        for w in words:
            h = 0
            for s in w:
                h = row[2*h+s]
            labels.append((row[10]>>h)&1)
        for a,model in models.items():
            assert fn(ord(a),model.ctypes.data,raw,n,buf)==0
            assert list(buf)==labels
            if n:
                assert fn(ord(a),model.ctypes.data,raw[:-1]+b'x',n,buf)==-2
print('105 short-word batches and 90 invalid-symbol checks passed')
