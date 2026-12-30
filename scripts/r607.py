"""Repeated WordNet revisions with nested query workloads."""
from functools import lru_cache
import gzip
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
import scipy
from scipy.stats import t
from r606 import Reverse, versions, measure, memory, load_db, digest

sequence = versions[:1]+(versions[1:]+versions[-2::-1])*2
arms = ['reverse','patch','sets']
sizes = [256,8192]
seeds = range(60701,60709)


class Sets(Reverse):
    def update(self,targets,patch):
        if not self.previous:
            self.groups = [None]*5
        ids = [self.lemmas[word][0] for word in targets]
        for i,u in enumerate(ids):
            if self.previous and self.previous[i]==u:
                continue
            seen = set()
            stack = [u]
            while stack:
                v = stack.pop()
                if v not in seen:
                    seen.add(v)
                    stack.extend(self.children.get(v,()))
            self.groups[i] = seen
        self.previous = ids

    def query(self,word):
        a,b,c,d,e = self.groups
        result = 0
        for u in self.lemmas[word]:
            result |= ((u in a)<<4)|((u in b)<<3)|((u in c)<<2)|((u in d)<<1)|(u in e)
        return result


def batches(keys,seed):
    rng = random.Random(seed)
    return [rng.sample(keys,8192) for _ in sequence]


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=sequence)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            full = batches(keys,seed)
            row = dict(seed=seed)
            order = [(arm,n) for arm in arms for n in sizes]
            random.Random(seed+607).shuffle(order)
            for arm,n in order:
                recv,send = ctx.Pipe(False)
                p = ctx.Process(target=measure,args=(arm,lemmas,graph,[v[:n] for v in full],
                                                    send,sequence,Sets if arm=='sets' else Reverse))
                p.start()
                send.close()
                rec = recv.recv()
                p.join()
                assert p.exitcode==0
                outputs = [r.pop() for r in rec['records']]
                key = 'out'+str(n)
                if key not in row:
                    row[key] = outputs
                assert outputs==row[key]
                row[arm+str(n)] = rec
            print(json.dumps(row),file=f,flush=True)


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    @lru_cache(None)
    def closure(u):
        return {u}.union(*(closure(v) for v in graph[u]))
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    for seed,row in zip(seeds,rows,strict=True):
        assert seed==row['seed']
        for targets,batch,short,long in zip(sequence,batches(keys,seed),row['out256'],row['out8192'],strict=True):
            assert short==long[:512] and len(short)==512
            ids = [lemmas[w][0] for w in targets]
            for word,answer in zip(batch,bytes.fromhex(long),strict=True):
                reached = set().union(*(closure(u) for u in lemmas[word]))
                assert answer==sum(16>>i for i,u in enumerate(ids) if u in reached)
    report = {}
    savings = []
    for n in sizes:
        totals = {}
        for arm in arms:
            key = arm+str(n)
            times = np.array([r[key]['records'] for r in rows])/1e6
            index = np.array([r[key]['index_ns'] for r in rows])/1e6
            assert times.shape==(8,17,2) and times.min()>0
            totals[arm] = index+times.sum((1,2))
            report[key] = dict(index_ms=index.mean(),setup_ms=times[:,0,0].mean(),
                               updates_ms=times[:,1:,0].sum(1).mean(),queries_ms=times[:,:,1].sum(1).mean(),
                               total_ms=totals[arm].mean(),range_ms=np.quantile(totals[arm],[0,.5,1]).tolist())
            print(key, np.round(list(report[key].values())[:5],2))
        savings.append(1-totals['patch']/totals['reverse'])
    def interval(a):
        rad = t.ppf(.9875,7)*a.std(ddof=1)/np.sqrt(8)
        return [a.mean()-rad,a.mean(),a.mean()+rad]
    x,y = interval(savings[0]),interval(savings[0]-savings[1])
    report.update(short=x,long=interval(savings[1]),interaction=y,
                  status='PASS' if x[0]>=.25 and y[0]>0 else 'FAIL' if x[2]<.25 or y[2]<=0 else 'UNCERTAIN')
    print(report['status'],x,report['long'],y)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,archive)
    audit(root,archive)
