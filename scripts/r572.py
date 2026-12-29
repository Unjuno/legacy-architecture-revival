"""Compare direct chain merge with compiled decisions using one rank oracle."""
from pathlib import Path
from time import perf_counter_ns as now
import random,sys,json,os,subprocess
import numpy as np
from scipy.stats import t
from r571 import compact,draw,train,synth


def direct(g,chains=4):
    pref = [sum(((x>>i)&1)<<k for k,x in enumerate(g)) for i in range(2*chains)]
    def decide(ask):
        live = 255
        heads = list(range(0,2*chains,2))
        while live.bit_count()>1:
            best = -1
            for j in range(chains):
                while heads[j]<2*j+2 and live&pref[heads[j]] in (0,live):
                    heads[j] += 1
                if heads[j]<2*j+2 and (best<0 or ask(heads[j],heads[best])):
                    best = j
            assert best>=0
            live &= pref[heads[best]]
            heads[best] += 1
        return g[live.bit_length()-1]
    return decide


def compiled(g,ctx,choose):
    tree,_ = synth(g,ctx,'factor',{},choose=choose)
    pairs = ctx[1]
    def decide(ask):
        node = tree
        while type(node) is list:
            node = node[1 if ask(*pairs[node[0]]) else 2]
        return node
    return decide


def orders(seed,j):
    rng = random.Random(f'{seed}:{j}')
    seen = set()
    while len(seen)<90:
        seq = tuple(rng.sample([0,1,2,3]*2,8))
        if seq not in seen:
            seen.add(seq)
            yield [seq.index(i//2) if i%2==0 else 7-seq[::-1].index(i//2) for i in range(2*chains)]


def query(decide,rank):
    log = []
    def ask(i,j):
        answer = rank[i]<rank[j]
        log.append((8*i+j)*2+answer)
        return answer
    return [decide(ask),log]


def summary(rows,meta,arms=('compiled','direct')):
    assert len(rows)==512
    stats = {}
    def ci(d):
        rad = t.ppf(.9875,511)*d.std(ddof=1)/np.sqrt(512)
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    for n in [1,90]:
        cost,calls = {},{}
        stats[str(n)] = s = {}
        for m in arms:
            jobs = [r[m] for r in rows]
            cost[m] = np.array([x['build']+x[str(n)] for x in jobs])+meta[m]/10000
            calls[m] = np.array([sum(len(log) for _,log in x['answers'][:n])/n for x in jobs])
            s[m] = dict(mean_ns=cost[m].mean(),ns=np.quantile(cost[m],[0,.5,1]).tolist(),calls=calls[m].mean())
        s['margin_ns'] = ci(.5*cost['compiled']-cost[arms[-1]])
        s['extra_calls'] = ci(calls[arms[-1]]-calls['compiled'])
    a,b = stats['1']['margin_ns'],stats['1']['extra_calls']
    stats['status'] = 'FAIL' if a[2]<0 or b[0]>1 else 'PASS' if a[0]>=0 and b[2]<=1 else 'UNCERTAIN'
    return stats


def run(root,number=572,extra=None):
    extra = extra or {}
    arms = ['compiled','direct',*extra]
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    start = now()
    ctx = compact()
    choose = train([],ctx,'combined')[1]
    meta.update(compiled=now()-start,direct=0)
    meta.update(dict.fromkeys(extra,0))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed,j,g in list(draw(number))[128:]:
            ranks = list(orders(seed,j))
            row = dict(seed=seed,j=j,group=g)
            for m in random.Random(f'{seed}/{j}').sample(arms,len(arms)):
                start = now()
                decide = (compiled(g,ctx,choose) if m=='compiled' else
                          direct(g) if m=='direct' else extra[m](g))
                mid = now()
                first = query(decide,ranks[0])
                stop = now()
                answers = [query(decide,r) for r in ranks]
                end = now()
                assert first==answers[0]
                row[m] = {'build':mid-start,'1':stop-mid,'90':end-stop,'answers':answers}
            rows.append(row)
            print(json.dumps(row,separators=(',',':')),file=f)
    result = summary(rows,meta,arms)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
