"""Post hoc redundancy of the selected word given five planned words."""
import json
from pathlib import Path
import sys
from check_r402 import read,votes


def overlap(r,ref):
    buf = bytes.fromhex(r['tables'])
    qs = [q for q,_ in next(t['trace'] for t in ref['runs'] if t['arm']=='H')[42:47]]
    groups = {}
    for i in range(0,len(buf),11):
        pred = votes(buf[i:i+11])
        k = tuple(pred[qs])
        groups.setdefault(k,set()).add(int(pred[r['T']['q']]))
    return dict(key=r['key'],groups=len(groups),splits=sum(len(s)>1 for s in groups.values()))


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'tasks.jsonl').open() as src, (root/'overlap.jsonl').open('x') as out:
        for r,ref in zip(map(json.loads,src),read(404),strict=True):
            assert r['key']==ref['key']
            if len(r['tables'])>22:
                print(json.dumps(overlap(r,ref)),file=out)
