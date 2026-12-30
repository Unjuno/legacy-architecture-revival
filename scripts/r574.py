"""Compile a pair decision tree without enumerating hidden orders."""
from pathlib import Path
from time import perf_counter_ns as now
import random,sys,json,os,subprocess
import numpy as np
from scipy.stats import t
from r572 import query,orders,draw,compiled,compact,train
from r573 import dominance,initial,step,insert

arms = ['compiled','vote','lazy','eager']


def expand(state,select=step):
    live,pred = state
    live,pair = select(live,pred)
    if pair is None:
        return live[0]
    a,b = pair
    left,right = pred.copy(),pred.copy()
    insert(left,a,b)
    insert(right,b,a)
    return [a,b,(live,left),(live,right)]


def tree_policy(g,eager,chains=4,select=step):
    size = 0
    def fill(state):
        nonlocal size
        node = expand(state,select)
        size += 1
        if eager and type(node) is list:
            node[2] = fill(node[2])
            node[3] = fill(node[3])
        return node
    root = [None,None,fill((g,initial(chains))) if eager else (g,initial(chains))]
    def decide(ask):
        parent,i = root,2
        while True:
            node = parent[i]
            if type(node) is tuple:
                node = parent[i] = fill(node)
            if type(node) is int:
                return node
            parent,i = node,2 if ask(node[0],node[1]) else 3
    decide.size = lambda:size
    decide.root = root
    return decide


def build(g,m,ctx,choose):
    if m=='compiled':
        return compiled(g,ctx,choose)
    if m=='vote':
        return dominance(g)
    return tree_policy(g,m=='eager')


def summary(rows,meta):
    assert len(rows)==512
    result = {}
    for n in [1,90]:
        stats,cost = {},{}
        for m in arms:
            jobs = [r[m] for r in rows]
            cost[m] = np.array([j[str(n)] for j in jobs])+meta[m]/10000
            stats[m] = dict(mean_ns=cost[m].mean(),ns=np.quantile(cost[m],[0,.5,1]).tolist(),
                            calls=np.mean([sum(len(v) for _,v in j['answers'][:n])/n for j in jobs]))
            if m in ('lazy','eager'):
                stats[m]['nodes'] = np.mean([j['nodes'][int(n==90)] for j in jobs])
        delta = .5*cost['vote']-cost['lazy']
        rad = t.ppf(.975,511)*delta.std(ddof=1)/np.sqrt(512)
        stats['interval_ns'] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
        result[str(n)] = stats
    result['status'] = 'PASS' if delta.mean()-rad>=0 else 'FAIL' if delta.mean()+rad<0 else 'UNCERTAIN'
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    start = now()
    ctx = compact()
    choose = train([],ctx,'combined')[1]
    meta.update(compiled=now()-start,vote=0,lazy=0,eager=0)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed,j,g in list(draw(574))[128:]:
            ranks = list(orders(seed,j))
            row = dict(seed=seed,j=j,group=g)
            for m in random.Random(f'{seed}/{j}').sample(arms,4):
                job = dict(nodes=[],build=[])
                for n in [1,90]:
                    start = now()
                    decide = build(g,m,ctx,choose)
                    mid = now()
                    answers = [query(decide,r) for r in ranks[:n]]
                    job[str(n)] = now()-start
                    job['build'].append(mid-start)
                    if hasattr(decide,'size'):
                        job['nodes'].append(decide.size())
                    if n==1:
                        first = answers[0]
                    else:
                        assert first==answers[0]
                        job['answers'] = answers
                row[m] = job
            assert row['vote']['answers']==row['lazy']['answers']==row['eager']['answers']
            rows.append(row)
            print(json.dumps(row,separators=(',',':')),file=f)
    result = summary(rows,meta)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
