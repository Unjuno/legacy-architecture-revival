"""Post hoc decomposition and check of every retrieved graph against the subset."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def canonical(prefix=b'',seen=1):
    pos = len(prefix)
    if pos==10:
        if seen==5:
            yield prefix
    elif pos//2<seen:
        for x in range(min(5,seen+1)):
            yield from canonical(prefix+bytes([x]),max(seen,x+1))


def report(root):
    ids = {t:i for i,t in enumerate(canonical())}
    assert len(ids)==160675
    out = {}
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,row in enumerate(map(json.loads,f)):
            if i%128==0:
                rank = np.argsort(np.random.default_rng(381001+i//128).permutation(len(ids)))
            for a,d in zip('FHQS',(1,2,4,16)):
                bound = len(ids)//d
                bank = bytes.fromhex(row[a]['pool'])
                assert all(rank[ids[bank[j+1:j+11]]]<bound for j in range(0,len(bank),12))
                group = 'retained' if rank[ids[bytes(row['gold'][0])]]<bound else 'omitted'
                z = out.setdefault(a,{}).setdefault(group,dict(tasks=0,full=0,subset=0,gains=0,losses=0))
                before,after = row['F']['exact'],row[a]['exact']
                z['tasks'] += 1
                z['full'] += int(before)
                z['subset'] += int(after)
                z['gains'] += int(after and not before)
                z['losses'] += int(before and not after)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
