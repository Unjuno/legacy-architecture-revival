"""Distill a static split ordering from entropy teacher decisions."""
from pathlib import Path
import random,sys
import numpy as np
from scipy.stats import t
from r567 import groups,relabel,chains,synth,run,report

arms = ['all','assisted','direct','id8','shuffle8','id1','shuffle1']


def draw(number):
    def key(g):
        return min(tuple(sorted(relabel(g,p))) for p in chains)
    previous = {key(g) for _,_,g in groups(567)}
    for seed,j,g in groups(number):
        assert seed==56700 or key(g) not in previous
        yield seed,j,g


def policy(order,limit):
    def choose(state,parts,ctx):
        masks,log = ctx[2],ctx[5]
        sizes = [(x,x.bit_count()) for x in parts]
        n = state.bit_count()
        remaining = limit
        best = float('inf')
        for q in order:
            a = state&masks[q]
            if not a or a==state:
                continue
            if limit==1:
                return q,a,state^a
            k = a.bit_count()
            left,right = [],[]
            for x,c in sizes:
                h = (x&a).bit_count()
                left.append(h)
                right.append(c-h)
            score = log[k]-sum(log[h] for h in sorted(left))+(
                    log[n-k]-sum(log[h] for h in sorted(right)))
            if score<best:
                best = score
                result = q,a,state^a
            remaining -= 1
            if not remaining:
                break
        return result
    return choose


def train(data,ctx,m):
    counts = [0]*24
    order = list(range(24))
    if m in ('assisted','direct'):
        teacher = policy(order,24)
        def trace(state,parts,context):
            q,a,b = teacher(state,parts,context)
            counts[q] += state.bit_count()
            return q,a,b
        for _,_,g in data:
            for p in chains:
                synth(relabel(g,p),ctx,'teacher',{},choose=trace)
        order.sort(key=lambda q:-counts[q])
    elif m.startswith('shuffle'):
        random.Random(56899).shuffle(order)
    limit = 24 if m=='all' else 1 if m=='direct' or m.endswith('1') else 8
    choose = policy(order,limit)
    choose.counts = counts
    return {},choose


def summarize(rows,meta,methods):
    stats = report(rows,meta,methods)['stats']
    def interval(metric):
        d = np.array([metric(r['jobs']) for r in rows])
        rad = t.ppf(.9875,511)*d.std(ddof=1)/np.sqrt(512)
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    def cost(j,m):
        return j[m]['build_ns']+j[m]['run_ns']+(meta['setup_ns']+meta[m]['ns'])/10000
    time = interval(lambda j:.95*cost(j,'all')-cost(j,'assisted'))
    gap = interval(lambda j:(j['assisted']['calls']-j['all']['calls'])/2520)
    status = ('FAIL' if time[2]<0 or gap[0]>.05 else
              'PASS' if time[0]>=0 and gap[2]<=.05 else 'UNCERTAIN')
    return dict(stats=stats,interval_ns=time,extra_calls=gap,status=status)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r567 import audit
        audit(Path(sys.argv[1]),568,arms,train,draw,summarize)
    else:
        run(Path(sys.argv[1]),568,arms,train,draw,summarize)
