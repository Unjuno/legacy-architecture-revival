"""Calibrate a reusable two-question policy without future groups."""
from functools import cache
from pathlib import Path
import json
import math
import os
import random
import subprocess
import sys
import time
import numpy as np
from r534 import extensions,missing


def votes_for(t,groups,ranks):
    bits = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    labels = (bits@(128>>ranks.T)).argmax(axis=1)
    votes = []
    for row in labels.tolist():
        masks = {}
        for i,w in enumerate(row):
            masks[w] = masks.get(w,0)|(1<<i)
        votes.append(tuple(masks.values()))
    return votes


def optimize(votes,parts,full,policy=None):
    @cache
    def value(s):
        return np.array([max((m&s).bit_count() for m in g) for g in votes])

    def live(s):
        best = value(s).copy()
        for p in parts:
            a = s&p
            if a and a!=s:
                np.maximum(best,value(a)+value(s^a),out=best)
        return best

    @cache
    def build(s,d):
        if not d:
            return int(live(s).sum()),None
        best = -1
        node = None
        for j,p in enumerate(parts):
            a = s&p
            if not a or a==s:
                continue
            x,left = build(a,d-1)
            y,right = build(s^a,d-1)
            if x+y>best:
                best,node = x+y,(j,left,right)
        if node is None:
            return int(value(s).sum()),None
        return best,node

    def apply(s,node):
        if node is None:
            hits = live(s)
            return hits,(hits>value(s)).astype(int)*s.bit_count()
        j,left,right = node
        a = s&parts[j]
        assert 0<a<s
        x,u = apply(a,left)
        y,v = apply(s^a,right)
        return x+y,u+v

    result = build(full,2) if policy is None else apply(full,policy)
    build.cache_clear()
    value.cache_clear()
    return result


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    revision = subprocess.getoutput('git rev-parse HEAD')
    tasks = [json.loads(s)['task'] for s in Path('results/r509/runs.jsonl').read_text().splitlines()]
    rng = random.Random(53700)
    training = []
    contexts = []
    with (root/'trees.jsonl').open('x') as f:
        for i,t in enumerate(tasks):
            groups = [rng.sample(range(256),64) for _ in range(128)]
            training.append({bytes(sorted(g)) for g in groups})
            start = time.perf_counter_ns()
            edges = list(map(tuple,t['edges']))
            ranks = np.argsort(extensions(edges),axis=1)
            parts = [sum(1<<j for j,v in enumerate(ranks[:,a]<ranks[:,b]) if v)
                     for a,b in missing(edges)]
            full = (1<<len(ranks))-1
            score,tree = optimize(votes_for(t,groups,ranks),parts,full)
            elapsed = time.perf_counter_ns()-start
            assert tree is not None
            contexts.append((ranks,parts,full,tree))
            print(json.dumps(dict(graph=i,n=len(ranks),tree=tree,correct=score,ns=elapsed)),file=f,flush=True)
    buckets = [[] for _ in tasks]
    for seed in range(53701,53705):
        rng = random.Random(seed)
        for _ in range(16384):
            i = rng.randrange(512)
            group = rng.sample(range(256),64)
            assert bytes(sorted(group)) not in training[i]
            buckets[i].append(group)
    scores,calls = [],[]
    with (root/'test.jsonl').open('x') as f:
        for i,(ranks,parts,full,tree) in enumerate(contexts):
            start = time.perf_counter_ns()
            votes = votes_for(tasks[i],buckets[i],ranks)
            hits,asks = optimize(votes,parts,full,tree)
            elapsed = time.perf_counter_ns()-start
            scores.extend(hits/len(ranks))
            calls.extend(asks/len(ranks))
            print(json.dumps(dict(graph=i,hits=hits.tolist(),asks=asks.tolist(),ns=elapsed)),file=f)
    n = len(scores)
    assert n==65536
    m = float(np.mean(scores))
    radius = math.sqrt(2*np.var(scores,ddof=1)*math.log(80)/n)+7*math.log(80)/(3*(n-1))
    report = dict(mean=m,radius=radius,calls=float(np.mean(calls)),revision=revision,
                  status='PASS' if m-radius>=.99 else 'FAIL' if m+radius<.99 else 'UNCERTAIN',
                  python=sys.version,numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),
                  hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]))
