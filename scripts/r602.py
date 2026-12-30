"""Real noun graph probes using R601 policies and the NatLog resource reader."""
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import os
import random
import subprocess
import sys
import tarfile
import tempfile
from time import perf_counter_ns as now

import numpy as np
import scipy
from scipy.stats import t
from r601 import lattice, enumerate_trees, build
from experiments.natlog_h1.run_wordnet_lookup_resource_preflight_attempt002 import (
    load_lemma_index, load_hypernym_edges)

digest = '658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8'
terms = ['animal','plant','artifact','person','location']
arms = ['enum','dp','shared','five','compiled']


def resource(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=digest:
        raise ValueError('unexpected database')
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
        start = now()
        for name in ['index.noun','data.noun']:
            (Path(tmp)/name).write_bytes(tar.extractfile('dict/'+name).read())
        parsed = now()
        lemmas = load_lemma_index(Path(tmp)/'index.noun')
        graph,size = load_hypernym_edges(Path(tmp)/'data.noun')
        assert len(graph)==size
        return lemmas,graph,[parsed-start,now()-parsed]


def routes(lemmas,graph,compile_flags=True,terms=terms):
    targets = [lemmas[w][0] for w in terms]
    flags = {v:16>>i for i,v in enumerate(targets)}
    assert len(flags)==5

    def shared(word):
        stack = list(lemmas[word])
        seen = set()
        result = 0
        while stack:
            u = stack.pop()
            if u not in seen:
                seen.add(u)
                result |= flags.get(u,0)
                stack.extend(graph[u])
        return result

    def probe(word,i):
        target = targets[i]
        seen = set()
        stack = list(lemmas[word])
        while stack:
            u = stack.pop()
            if u==target:
                return 1
            if u not in seen:
                seen.add(u)
                stack.extend(graph[u])
        return 0

    def five(word):
        return sum(probe(word,i)<<(4-i) for i in range(5))

    def predict(word,tree):
        while isinstance(tree,tuple):
            tree = tree[1+probe(word,tree[0])]
        return tree

    if not compile_flags:
        return dict(shared=shared,five=five),predict,0
    start = now()
    cache = {}
    def propagate(u):
        if u not in cache:
            mask = flags.get(u,0)
            for p in graph[u]:
                mask |= propagate(p)
            cache[u] = mask
        return cache[u]
    for u in graph:
        propagate(u)
    elapsed = now()-start

    def compiled(word):
        mask = 0
        for u in lemmas[word]:
            mask |= cache[u]
        return mask
    return dict(shared=shared,five=five,compiled=compiled),predict,elapsed


def blocks(lemmas):
    keys = sorted(lemmas)
    random.Random(602).shuffle(keys)
    assert len(keys)>=16*768
    for i in range(16):
        k = 768*i
        yield 60201+i,keys[k:k+512],keys[k+512:k+768]


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = resource(archive)
    functions,predict,compile_ns = routes(lemmas,graph)
    start = now()
    layers,cells = lattice(3)
    middle = now()
    table = enumerate_trees(layers)
    meta = dict(lattice_ns=middle-start,enum_ns=now()-middle,compile_ns=compile_ns,
                archive=digest,extract_parse_ns=prep,lemmas=len(lemmas),synsets=len(graph),
                python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for seed,history,test in blocks(lemmas):
            rng = random.Random(seed)
            start = now()
            h = np.bincount(list(map(functions['shared'],history)),minlength=32)
            row = dict(seed=seed,history_ns=now()-start,h=h.tolist())
            for rep in range(3):
                for arm in rng.sample(arms,len(arms)):
                    start = now()
                    if arm in ('enum','dp'):
                        tree,_ = build(h,layers,cells,arm,table)
                        def query(word):
                            return predict(word,tree)
                    else:
                        tree = None
                        query = functions[arm]
                    ready = now()
                    first = query(test[0])
                    one = now()
                    out = [first]+list(map(query,test[1:]))
                    end = now()
                    if not rep:
                        row[arm] = [tree,out,[]]
                    assert row[arm][:2]==[tree,out]
                    row[arm][2].append([ready-start,one-start,end-start])
            assert row['dp'][:2]==row['enum'][:2]
            assert row['shared'][1]==row['five'][1]==row['compiled'][1]
            print(json.dumps(row),file=f,flush=True)


def audit(root,archive):
    lemmas,graph,_ = resource(archive)
    targets = [lemmas[w][0] for w in terms]
    @lru_cache(None)
    def closure(u):
        return {u}.union(*(closure(v) for v in graph[u]))
    def gold(word):
        reached = set().union(*(closure(u) for u in lemmas[word]))
        return int(''.join(str(int(v in reached)) for v in targets),2)
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for row,(seed,history,test) in zip(rows,blocks(lemmas),strict=True):
        assert seed==row['seed'] and row['h']==np.bincount(list(map(gold,history)),minlength=32).tolist()
        expected = list(map(gold,test))
        for arm in arms:
            tree,out,times = row[arm]
            assert len(times)==3 and all(0<=a<b<c for a,b,c in times)
            assert len(out)==256
            if arm in ('enum','dp'):
                assert tree==row['dp'][0]
                for m,y in zip(expected,out):
                    node = tree
                    asked = set()
                    for _ in range(3):
                        bit = 16>>node[0]
                        assert bit not in asked
                        asked.add(bit)
                        node = node[2 if bit&m else 1]
                    assert node==y==max((j for j in range(32) if not (m^j)&sum(asked)),key=row['h'].__getitem__)
            else:
                assert out==expected
    report = dict(history_ns=np.mean([r['history_ns'] for r in rows]))
    totals = {}
    for arm in arms:
        raw = np.array([r[arm][2] for r in rows])
        typical = np.median(raw,axis=1)
        totals[arm] = typical[:,2]
        errors = np.bitwise_xor([r[arm][1] for r in rows],[r['shared'][1] for r in rows])
        report[arm] = dict(exact=np.mean(errors==0),mean_ns=typical.mean(0).tolist(),
                           raw_ns=np.quantile(raw,[0,.5,1],axis=(0,1)).tolist())
        print(arm,report[arm]['exact'],report[arm]['mean_ns'])
    savings = 1-totals['shared']/totals['dp']
    rad = t.ppf(.975,15)*savings.std(ddof=1)/4
    lo,hi = savings.mean()-rad,savings.mean()+rad
    report['saving'] = [lo,savings.mean(),hi]
    report['status'] = 'PASS' if lo>=.5 else 'FAIL' if hi<.5 else 'UNCERTAIN'
    print(report['status'],report['saving'],report['history_ns'])
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,archive)
    audit(root,archive)
