"""Exhaust all 16384 concrete questions, without orbit reduction or bitsets."""
import json
from itertools import combinations
from pathlib import Path
import sys
from r665 import save


def audit(root):
    raw = json.loads((root/'run.json').read_text())
    assert raw['status']=='OBSTRUCTION'
    records = {tuple(map(tuple,r['path'])):r for r in raw['records']}
    rules = [sum(1<<j for j in c) for c in combinations(range(14),5)]
    def yes(m,x):
        return int((m&x).bit_count()>=3)
    def loads(path):
        clean,spent = [],[]
        for m in rules:
            misses = sum(yes(m,x)!=v for x,v in path)
            if misses==0:
                clean.append(m)
            if misses==1:
                spent.append(m)
        q = 15-len(path)
        for x in range(16384):
            n = sum((x&m).bit_count()>=3 for m in clean)
            k = sum((x&m).bit_count()>=3 for m in spent)
            yield x,[q*(len(clean)-n)+len(spent)-k+n,q*n+k+len(clean)-n]
    # Including repeated questions is a relaxation of the distinct-question test.
    first = {x.bit_count() for x,w in loads([]) if max(w)<=16384}
    assert first=={7}
    start = ((127,0),)
    def orbit(x):
        return min((x.bit_count(),(x&127).bit_count()),
                   (14-x.bit_count(),7-(x&127).bit_count()))
    viable = [x for x,w in loads(start) if max(w)<=8192]
    blocked = records[start]['blocked']
    assert {orbit(x) for x in viable}=={orbit(x) for x,v in blocked}
    report = []
    for x,v in blocked:
        path = start+((x,v),)
        assert x in viable and records[path]['choices']==0
        best = min(max(w) for _,w in loads(path))
        assert best>4096
        report.append(dict(second=x,answer=v,orbit=list(orbit(x)),best=best))
    return dict(second_count=len(viable),obstructions=report,status='PASS')


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
