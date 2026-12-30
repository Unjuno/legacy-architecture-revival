"""Recover pair decisions and replay the reference agenda downstream."""
import itertools as it
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

import sklearn
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.agenda import evaluate_agenda, REFERENTIAL

FIELDS = ('feature_matches','recency','focus')
SIGNS = list(it.product((-1,0,1),repeat=3))
ORDERS = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
STATUS = {'REJECTED':'R','ACCEPTED':'A','DEFERRED':'D'}


def records(xs):
    return [dict(id=i,decision_key=('reference',1),candidate=i,
                 **{'class':REFERENTIAL},**dict(zip(FIELDS,x))) for i,x in enumerate(xs)]


def teacher(rows):
    answers = evaluate_agenda(rows)
    return ''.join(STATUS[r['status']] for r in sorted(answers,key=lambda r:r['id']))


def label(a,b):
    return {'AR':2,'DD':1,'RA':0}[teacher(records([a,b]))]


def signs(x):
    return tuple((v>0)-(v<0) for v in x)


def delta(a,b):
    return tuple(v-w for v,w in zip(a,b))


def priority(x,order):
    perm,direction = order
    return next((1+x[i]*d for i,d in zip(perm,direction) if x[i]),1)


def triple(r):
    return tuple(r[f] for f in FIELDS)


def decide(rows,compare):
    best = triple(rows[0])
    winners = [0]
    for i in range(1,len(rows)):
        x = triple(rows[i])
        c = compare(delta(x,best))
        if c==2:
            best,winners = x,[i]
        elif c==1:
            winners.append(i)
    return statuses(len(rows),winners)


def statuses(n,winners):
    out = ['R']*n
    for i in winners:
        out[i] = 'A' if len(winners)==1 else 'D'
    return ''.join(out)


def direct(rows):
    best,winners = None,[]
    for i,r in enumerate(rows):
        x = (r['feature_matches'],-r['recency'],r['focus'])
        if best is None or x>best:
            best,winners = x,[i]
        elif x==best:
            winners.append(i)
    return statuses(len(rows),winners)


def lookup(table):
    assert len(table)==27 and set(table)<={0,1,2}
    def compare(x):
        a,b,c = signs(x)
        return table[13+9*a+3*b+c]
    return compare


def compile_raw(model):
    t = model.tree_
    nodes = [(int(l),int(r),int(f),float(v),int(model.classes_[p[0].argmax()]))
             for l,r,f,v,p in zip(t.children_left,t.children_right,t.feature,t.threshold,t.value)]
    def compare(x):
        i = 0
        while True:
            l,r,f,v,y = nodes[i]
            if l<0:
                return y
            i = l if x[f]<=v else r
    return nodes,compare


def run(seed):
    rng = random.Random(seed)
    domain = list(it.product(range(4),repeat=3))
    pairs = rng.sample(list(it.product(domain,repeat=2)),64)
    blocked = set(pairs)|{(b,a) for a,b in pairs}
    timings = {}
    start = now()
    y = [label(a,b) for a,b in pairs]
    timings['labels'] = now()-start
    tables = {}
    for mode in ('raw','sign','induced','oracle'):
        start = now()
        if mode=='oracle':
            tables[mode] = [label(tuple(1+v for v in s),(1,1,1)) for s in SIGNS]
        else:
            x = [delta(a,b) for a,b in pairs]
            if mode!='raw':
                x = list(map(signs,x))
            if mode=='induced':
                matches = [o for o in ORDERS if all(priority(s,o)==v for s,v in zip(x,y))]
                assert matches
                tables[mode] = [priority(s,matches[0]) for s in SIGNS]
            else:
                model = DecisionTreeClassifier(random_state=seed).fit(x,y)
                if mode=='raw':
                    nodes,raw = compile_raw(model)
                else:
                    tables[mode] = model.predict(SIGNS).tolist()
        timings[mode] = now()-start
    compares = {k:lookup(bytes(v)) for k,v in tables.items()}
    compares['raw'] = raw
    methods = dict(tuple=direct,agenda=teacher)
    for k,fn in compares.items():
        methods[k] = lambda rows,f=fn:decide(rows,f)
    record = dict(seed=seed,pairs=pairs,labels=y,offline_ns=timings,tables=tables,
                  nodes=nodes,consistent=len(matches))
    for name,n,m in [('small',4,4),('wide',16,32)]:
        groups = []
        for g in range(256):
            while True:
                xs = [tuple(rng.randrange(m) for _ in FIELDS) for _ in range(n)]
                if g%4==0:
                    xs[-1] = max(xs[:-1],key=lambda a:(a[0],-a[1],a[2]))
                rng.shuffle(xs)
                if not any(p in blocked for p in it.combinations(xs,2)):
                    break
            groups.append(xs)
        inputs = list(map(records,groups))
        outputs,times = {},[]
        for _ in range(7 if name=='wide' else 1):
            trial = {}
            for k in rng.sample(list(methods),len(methods)):
                f = methods[k]
                start = now()
                result = [f(rows) for rows in inputs]
                trial[k] = now()-start
                assert outputs.setdefault(k,result)==result
            times.append(trial)
        assert outputs['tuple']==outputs['oracle']==outputs['agenda']
        record[name] = dict(groups=groups,outputs=outputs,ns=times)
    return record


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(47001,47025):
            print(json.dumps(run(seed)),file=log,flush=True)
