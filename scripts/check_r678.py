"""Verify chosen queries and compute passive version-space counts."""
from itertools import combinations
from pathlib import Path
from statistics import median, mean
import json
import sys
from r665 import save
from r677 import tasks


def audit(root):
    report = {}
    for d in (10,12,14,16):
        raw = json.loads((root/f'{d}.json').read_text())
        masks = sorted(sum(1<<i for i in c) for c in combinations(range(d),5))
        assert [row['mask'] for row in raw]==masks
        calls,times = [],[]
        for r in raw:
            relevant = [i for i in range(d) if r['mask']>>i&1]
            queries = r['queries']
            assert len(set(x for x,_ in queries))==len(queries)
            for x,y in queries:
                assert 0<=x<1<<d and y==(sum((x>>i)&1 for i in relevant)>=3)
            calls.append(len(queries))
            times.append(r['ns'])
        counts = []
        for seed in range(67701,67704):
            path = Path(f'results/r677/{d}-scan-{seed}.json')
            picks = json.loads(path.read_text())['rows']
            for (target,ids,y),(pick,_) in zip(tasks(d,seed),picks,strict=True):
                valid = [m for m in masks if all(((m&x).bit_count()>=3)==v
                                                 for x,v in zip(ids,y))]
                assert target in valid and pick==valid[0]
                counts.append([target,pick,len(valid)])
        ok = all(r['mask']==r['output'] for r in raw) and max(calls)<=32
        report[str(d)] = dict(n=len(raw),calls=[min(calls),median(calls),max(calls)],
                              ns=[min(times),median(times),max(times)],status='PASS' if ok else 'FAIL',
                              unique=sum(n==1 for _,_,n in counts),exact=sum(a==b for a,b,_ in counts),
                              expected=mean(1/n for _,_,n in counts),passive=counts)
        print(d,{k:v for k,v in report[str(d)].items() if k!='passive'})
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    save(root/'report.json',audit(root))
