"""Specialize the private WordNet graph of a one-use worker."""
from pathlib import Path
import json
import os
import random
import subprocess
import sys
import numpy as np
import scipy
from scipy.stats import t
from r602 import terms, digest, resource
from r603 import worker


def consume(lemmas,graph,arm,terms=terms):
    """Takes exclusive ownership of graph. Parent tuples become five-bit flags."""
    flags = {lemmas[w][0]:16>>i for i,w in enumerate(terms)}

    def visit(u):
        parents = graph[u]
        if type(parents) is int:
            return parents
        value = flags.get(u,0)
        for parent in parents:
            value |= visit(parent)
        graph[u] = value
        return value

    def query(word):
        value = 0
        for u in lemmas[word]:
            value |= visit(u)
        return value

    query.statistics = lambda: dict(filled=sum(type(x) is int for x in graph.values()))
    return query


arms = ['shared','consume']
seeds = range(60501,60513)


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for seed in seeds:
            row = dict(seed=seed)
            for arm in random.Random(seed+605).sample(arms,2):
                record = json.loads(subprocess.check_output([sys.executable,__file__,str(root),
                                                             str(archive),str(seed),arm]))
                if 'output' not in row:
                    row['output'] = record['output']
                assert record.pop('output')==row['output']
                row[arm] = record
            print(json.dumps(row),file=f,flush=True)


def audit(root,archive):
    lemmas,graph,_ = resource(archive)
    children = {u:[] for u in graph}
    for u,parents in graph.items():
        for p in parents:
            children[p].append(u)
    labels = dict.fromkeys(graph,0)
    for i,word in enumerate(terms):
        queue = [lemmas[word][0]]
        bit = 16>>i
        while queue:
            u = queue.pop()
            if not labels[u]&bit:
                labels[u] |= bit
                queue.extend(children[u])
    def gold(word):
        mask = 0
        for u in lemmas[word]:
            mask |= labels[u]
        return mask
    keys = sorted(lemmas)
    random.Random(602).shuffle(keys)
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    for seed,row in zip(seeds,rows,strict=True):
        assert seed==row['seed']
        workload = random.Random(seed).sample(keys[12288:],65536)
        assert bytes(map(gold,workload)).hex()==row['output']
        assert 0<row['consume']['filled']<=len(graph)
        for arm in arms:
            r = row[arm]
            assert len(r['ns'])==5 and min(np.diff([0]+r['ns']))>0 and min(r['prep'])>0
            assert r['rss_kib'][1]>=r['rss_kib'][0]>0
    report = {}
    times,peak = {},{}
    for arm in arms:
        a = times[arm] = np.array([r[arm]['ns'] for r in rows])/1e6
        p = peak[arm] = np.array([r[arm]['rss_kib'][1] for r in rows])
        prep = np.array([sum(r[arm]['prep']) for r in rows])/1e6
        report[arm] = dict(mean_ms=a.mean(0).tolist(),range_ms=np.quantile(a,[0,.5,1],axis=0).tolist(),
                           peak_kib=np.quantile(p,[0,.5,1]).tolist(),with_parse_ms=(prep+a[:,-1]).mean())
        print(arm,a.mean(0),report[arm]['peak_kib'],report[arm]['with_parse_ms'])
    def interval(v):
        radius = t.ppf(.9875,11)*v.std(ddof=1)/np.sqrt(12)
        return [v.mean()-radius,v.mean(),v.mean()+radius]
    saved = interval(1-times['consume'][:,-1]/times['shared'][:,-1])
    extra = interval(peak['consume']-peak['shared'])
    report['saving'] = saved
    report['extra_kib'] = extra
    report['status'] = ('PASS' if saved[0]>=.5 and extra[2]<=0 else
                        'FAIL' if saved[2]<.5 or extra[0]>0 else 'UNCERTAIN')
    print(report['status'],saved,extra)
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if len(sys.argv)==5:
        arm = sys.argv[4]
        worker(archive,int(sys.argv[3]),arm,consume if arm=='consume' else None)
    else:
        if sys.argv[3:]!=['check']:
            run(root,archive)
        audit(root,archive)
