"""Confirm every independently reconstructed bit against the production generator."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from r378_policy import generate
from r339 import predictions


def replay(root):
    with np.load(root/'patterns.npz') as data:
        packed = data['packed']
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for i,row in enumerate(map(json.loads,src)):
            if i%128==0:
                with np.load(f'results/r339/{33901+i//128}.npz') as f:
                    net = tuple(f.values())
                with np.load(f'results/r327_retry/{32701+i//128}.npz') as f:
                    tables = np.column_stack((f['edges'],f['masks'])).astype(np.uint8)
                templates = predictions(tables)
            for j,a in enumerate('JST'):
                for k,n in enumerate((36,42)):
                    expected = generate(row[a]['trace'][:n],templates,net,a)
                    assert np.array_equal(np.packbits(expected.T,axis=1),packed[i,j,k])
    print('All 2304 pattern matrices match bit for bit')


if __name__=='__main__':
    replay(Path(sys.argv[1]))
