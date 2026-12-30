"""Verify threshold locations independently and summarize per-seed timings."""
import json
from pathlib import Path
from statistics import median
from math import log,floor
import sys
from r665 import save


def check(seed,root):
    old = json.loads(Path(f'results/r707/{seed}.json').read_text())
    raw = json.loads((root/f'{seed}.json').read_text())
    durations = {k:[] for k in ('original','float','byte')}
    assert len(raw)==150
    for (code,ns,rows),e in zip(raw,old['episodes'],strict=True):
        p = e['priors'][1]
        z = log(2*p/(1-p),4)
        assert code==max(-17,min(17,int(2*z if z.is_integer() else 2*floor(z)+1)))
        assert len(rows)==20 and ns>0
        for r in rows:
            for k,v in durations.items():
                assert min(r[k])>0 and len(r[k])==3
                v.append(median(r[k]))
    m = {k:median(v) for k,v in durations.items()}
    return dict(ns=m,ratio=m['original']/m['byte'],matched=m['float']/m['byte'],
                encode_ns=median(r[1] for r in raw),codes=sorted(set(r[0] for r in raw)))


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [check(s,root) for s in range(70701,70706)]
    ratios = [r['ratio'] for r in runs]
    status = 'PASS' if min(ratios)>=2 else 'FAIL' if max(ratios)<2 else 'UNCERTAIN'
    save(root/'report.json',dict(runs=runs,speed=status))
    print(runs)
