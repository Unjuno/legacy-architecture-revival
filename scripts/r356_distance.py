"""Descriptive only: graph distance after fixing state zero and relabeling the rest."""
import gzip
from itertools import permutations
import json
from pathlib import Path
import sys
import numpy as np


def distances(r):
    t = r['gold'][0]
    variants = []
    for perm in permutations(range(1,5)):
        p = (0,)+perm
        variants.append([p[t[2*p.index(i)+b]] for i in range(5) for b in (0,1)])
    rec = {}
    for a in 'USTJK':
        z = r['pred'][a]
        raw = list(bytes.fromhex(z['starts'][0]))
        d = int(np.min(np.count_nonzero(np.array(variants)!=raw,axis=1)))
        rec[a] = (d,z['covered'],z['exact'])
    return rec


def main(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(distances,map(json.loads,f)))
    out = {}
    for a in 'USTJK':
        x = np.array([r[a] for r in rows])
        out[a] = dict(mean=x[:,0].mean(),histogram=np.bincount(x[:,0],minlength=11).tolist())
        if a!='U':
            u = np.array([r['U'] for r in rows])
            for j,label in enumerate(['closer','equal','farther']):
                select = np.sign(x[:,0]-u[:,0])==j-1
                out[a][label] = dict(n=int(select.sum()),
                    net_coverage=int(sum((x-u)[select,1])),net_recovery=int(sum((x-u)[select,2])))
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
