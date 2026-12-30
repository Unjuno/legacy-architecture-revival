"""Resident graph, changing lexical targets and identical query streams."""
from collections import defaultdict
from functools import lru_cache
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
import scipy
from scipy.stats import t
from r602 import resource as load_db, digest, routes, terms
from r605 import consume

arms = ['shared','forward','copy','reverse','patch']
seeds = range(60601,60609)
versions = [terms]
for i,word in enumerate(['bird','tree','vehicle','worker']):
    version = versions[-1].copy()
    version[i] = word
    versions.append(version)


def memory():
    values = {}
    for line in Path('/proc/self/smaps_rollup').read_text().splitlines():
        key,_,value = line.partition(':')
        if key in ('Rss','Private_Clean','Private_Dirty'):
            values[key] = int(value.split()[0])
    return [values['Rss'],values['Private_Clean']+values['Private_Dirty'],
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]


class Reverse:
    def __init__(self,lemmas,graph):
        self.lemmas = lemmas
        self.children = defaultdict(list)
        for u,parents in graph.items():
            for p in parents:
                self.children[p].append(u)
        self.flags = {}
        self.previous = []

    def update(self,terms,patch):
        targets = [self.lemmas[w][0] for w in terms]
        if not patch:
            self.previous = []
            self.flags.clear()
        for i,target in enumerate(targets):
            bit = 16>>i
            if self.previous:
                if self.previous[i]==target:
                    continue
                stack = [self.previous[i]]
                while stack:
                    u = stack.pop()
                    old = self.flags.get(u,0)
                    if old&bit:
                        if old==bit:
                            del self.flags[u]
                        else:
                            self.flags[u] = old^bit
                        stack.extend(self.children.get(u,()))
            stack = [target]
            while stack:
                u = stack.pop()
                old = self.flags.get(u,0)
                if not old&bit:
                    self.flags[u] = old|bit
                    stack.extend(self.children.get(u,()))
        self.previous = targets

    def query(self,word):
        value = 0
        for u in self.lemmas[word]:
            value |= self.flags.get(u,0)
        return value


def stream(lemmas,seed):
    keys = sorted(lemmas)
    random.Random(seed).shuffle(keys)
    return [keys[i*8192:(i+1)*8192] for i in range(5)]


def measure(arm,lemmas,graph,batches,pipe,sequence=versions,index_type=Reverse):
    snapshots = [memory()]
    start = now()
    index = index_type(lemmas,graph) if arm in ('reverse','patch','sets') else None
    index_ns = now()-start
    snapshots.append(memory())
    records = []
    query = None
    for targets,batch in zip(sequence,batches,strict=True):
        start = now()
        query = None
        if index:
            index.update(targets,arm=='patch')
            query = index.query
        elif arm=='copy':
            query = consume(lemmas,graph.copy(),arm,targets)
        else:
            query = routes(lemmas,graph,arm=='forward',targets)[0][
                'shared' if arm=='shared' else 'compiled']
        ready = now()
        answers = bytes(map(query,batch))
        done = now()
        snapshots.append(memory())
        records.append([ready-start,done-ready,answers.hex()])
    pipe.send(dict(index_ns=index_ns,memory=snapshots,records=records))
    pipe.close()


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=versions)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with (root/'runs.jsonl').open('x') as f:
        for seed in seeds:
            batches = stream(lemmas,seed)
            row = dict(seed=seed)
            for arm in random.Random(seed+606).sample(arms,len(arms)):
                receiver,sender = ctx.Pipe(False)
                p = ctx.Process(target=measure,args=(arm,lemmas,graph,batches,sender))
                p.start()
                sender.close()
                row[arm] = receiver.recv()
                p.join()
                assert p.exitcode==0
                outputs = [r.pop() for r in row[arm]['records']]
                if 'outputs' not in row:
                    row['outputs'] = outputs
                assert outputs==row['outputs']
            print(json.dumps(row),file=f,flush=True)


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    @lru_cache(None)
    def ancestors(u):
        return {u}.union(*(ancestors(v) for v in graph[u]))
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for seed,row in zip(seeds,rows,strict=True):
        assert seed==row['seed']
        for targets,batch,out in zip(versions,stream(lemmas,seed),row['outputs'],strict=True):
            ids = [lemmas[w][0] for w in targets]
            assert len(set(ids))==5
            for word,y in zip(batch,bytes.fromhex(out),strict=True):
                reached = set().union(*(ancestors(u) for u in lemmas[word]))
                assert y==sum(16>>i for i,u in enumerate(ids) if u in reached)
    report,totals = {},{}
    for arm in arms:
        index = np.array([r[arm]['index_ns'] for r in rows])/1e6
        times = np.array([r[arm]['records'] for r in rows])/1e6
        rss = np.array([r[arm]['memory'] for r in rows])
        assert times.shape==(8,5,2) and times.min()>0 and rss.shape==(8,7,3)
        total = totals[arm] = index+times.sum((1,2))
        report[arm] = dict(index_ms=index.mean(),phases_ms=times.mean(0).tolist(),
                           total_ms=total.mean(),range_ms=np.quantile(total,[0,.5,1]).tolist(),
                           median_kib=np.median(rss,axis=0).tolist())
        print(arm,index.mean(),times[:,0,0].mean(),times[:,1:,0].sum(1).mean(),
              times[:,:,1].sum(1).mean(),total.mean(),np.median(rss[:,0],0),np.median(rss[:,-1],0))
    delta = 1-totals['patch']/totals['reverse']
    radius = t.ppf(.975,7)*delta.std(ddof=1)/np.sqrt(8)
    lo,hi = delta.mean()-radius,delta.mean()+radius
    report['saving'] = [lo,delta.mean(),hi]
    report['status'] = 'PASS' if lo>=.25 else 'FAIL' if hi<.25 else 'UNCERTAIN'
    print(report['status'],report['saving'])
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
