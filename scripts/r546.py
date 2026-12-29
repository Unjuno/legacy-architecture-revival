"""Verify all partitions of up to seven voters and extract tie ranks."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import json
import subprocess
import sys
import numpy as np


def partitions(n,p=(0,)):
    if len(p)==n:
        yield p
    else:
        for j in range(max(p)+2):
            yield from partitions(n,p+(j,))


def domain():
    keys = set()
    pairs = Counter()
    total = 0
    for n in range(1,8):
        for labels in partitions(n):
            for mask in range(1<<n):
                counts = [Counter(),Counter()]
                for j,w in enumerate(labels):
                    counts[mask>>j&1][w] += 1
                (s,a),(_,b) = sorted((sum(v.values()),max(v.values(),default=0)) for v in counts)
                k = (n,s,a,b)
                keys.add(k)
                total += 1
                if max(labels)>0:
                    skip = (n,0,0,max(Counter(labels).values()))
                    pairs[skip,k] += 1
    return sorted(keys),pairs,total


def classical(k):
    return k[2]+k[3]


def address(k):
    n,s,a,b = k
    return n*512+s*64+a*8+b


def run(root):
    root.mkdir()
    keys,pairs,total = domain()
    assert len(keys)==94
    report = dict(states=total,keys=len(keys),revision=subprocess.getoutput('git rev-parse HEAD'),fits={})
    (root/'keys.json').write_text(json.dumps(keys)+'\n')
    for seed in range(54521,54524):
        values = np.fromfile(f'results/r545/{seed}.table','<f4')
        score = {k:float(values[address(k)]) for k in keys}
        bins = defaultdict(set)
        for k in keys:
            bins[k[0],classical(k)].add(score[k])
        rank = {k:sorted(bins[k[0],classical(k)]).index(score[k]) for k in keys}
        assert max(rank.values())<16
        path = root/f'{seed}.tie'
        path.write_bytes(bytes(rank[k] for k in keys))
        compiled = {k:(classical(k),r) for k,r in zip(keys,path.read_bytes(),strict=True)}
        checks = [(a,b) for a,b in product(keys,repeat=2) if a[0]==b[0]]
        bad = [(a,b) for a,b in checks if (score[a]>score[b])!=(compiled[a]>compiled[b])]
        extra = sum(count for (a,b),count in pairs.items()
                    if classical(a)==classical(b) and score[b]>score[a])
        report['fits'][seed] = dict(ordered_comparisons=len(checks),counterexamples=bad,
                                    max_rank=max(rank.values()),ask_on_equal_gain=extra)
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
    assert all(not v['counterexamples'] for v in report['fits'].values())


if __name__=='__main__':
    run(Path(sys.argv[1]))
