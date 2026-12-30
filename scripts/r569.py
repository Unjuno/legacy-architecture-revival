"""Screen for exact two-winner separation."""
from pathlib import Path
import sys
from r567 import groups,chains,relabel,run,report,setup,partition
from r568 import policy

arms = ['all','combined','screen','binary']
full = policy(list(range(24)),24)


def draw(number):
    def key(g):
        return min(tuple(sorted(relabel(g,p))) for p in chains)
    previous = {key(g) for n in range(567,number) for _,_,g in groups(n)}
    for seed,j,g in groups(number):
        assert seed==56700 or key(g) not in previous
        yield seed,j,g


def binary(state,x,y,ctx):
    log = ctx[5]
    nx,ny = x.bit_count(),y.bit_count()
    best = float('inf')
    for q,m in enumerate(ctx[2]):
        a = state&m
        if not a or a==state:
            continue
        u = (a&x).bit_count()
        v = a.bit_count()-u
        score = (log[u+v]-(log[u]+log[v]))+(log[nx+ny-u-v]-(log[nx-u]+log[ny-v]))
        if score<best:
            best = score
            result = q,a,state^a
    return result


def train(data,ctx,mode):
    def choose(state,parts,ctx):
        if len(parts)==2:
            x,y = parts
            if mode!='binary':
                for q,m in enumerate(ctx[2]):
                    a = state&m
                    if a==x or a==y:
                        return q,a,state^a
            if mode!='screen':
                return binary(state,x,y,ctx)
        return full(state,parts,ctx)
    return {},full if mode=='all' else choose


def summarize(rows,meta,methods):
    result = report(rows,meta,methods)
    ctx = setup()
    counts = dict(nodes=0,two=0,pure=0,scores=0,skipped=0)
    def visit(tree,s,parts):
        if type(tree) is int:
            return
        q,left,right = tree
        counts['nodes'] += 1
        n = sum(0<(s&m)<s for m in ctx[2])
        counts['scores'] += n
        if len(parts)==2:
            counts['two'] += 1
            if any(s&m in parts for m in ctx[2]):
                counts['pure'] += 1
                counts['skipped'] += n
        for branch,child in [(s&ctx[2][q],left),(s&~ctx[2][q],right)]:
            visit(child,branch,[x&branch for x in parts if x&branch])
    for r in rows:
        tree = r['jobs']['all']['tree']
        assert all(v['tree']==tree for v in r['jobs'].values())
        visit(tree,ctx[3],partition(r['group'],ctx))
    result['counts'] = counts
    return result


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r567 import audit
        audit(Path(sys.argv[1]),569,arms,train,draw,summarize)
    else:
        run(Path(sys.argv[1]),569,arms,train,draw,summarize)
