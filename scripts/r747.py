"""Exact adaptive suffix synthesis over surviving triple keys."""
from functools import lru_cache
from r746 import orbits, FULL, MASKS, BAGS, compile_triple, Path, sys, save
from r743 import FIRST


@lru_cache(None)
def solve(cell,depth):
    n = cell.bit_count()
    if n==1:
        return cell.bit_length()-1
    if n>1<<depth:
        return None
    options = {}
    for i,mask in enumerate(MASKS):
        a = cell&mask
        b = cell^a
        if a and b and max(a.bit_count(),b.bit_count())<=1<<(depth-1):
            options.setdefault(min(a,b),(i,b,a))
    for i,b,a in sorted(options.values(),key=lambda t:abs(n-2*t[1].bit_count())):
        left = solve(b,depth-1)
        if left is not None:
            right = solve(a,depth-1)
            if right is not None:
                return [i,left,right]
    return None


def partition(first):
    cells = {'':FULL}
    for i in first:
        cells = {s+str(bit):v for s,c in cells.items()
                 for bit,v in enumerate((c&~MASKS[i],c&MASKS[i])) if v}
    return cells


def attempt(first,depth=4):
    cells = partition(first)
    trees = {}
    for s,c in sorted(cells.items(),key=lambda x:-x[1].bit_count()):
        tree = solve(c,depth)
        if tree is None:
            return dict(status='FAIL',first=list(first),blocked=s,cell=c)
        trees[s] = tree
    logs = []
    for k in range(35):
        f = compile_triple(k)
        s = ''.join(str(int(bool(f(BAGS[i])))) for i in first)
        tree = trees[s]
        while type(tree) is list:
            bit = int(bool(f(BAGS[tree[0]])))
            s += str(bit)
            tree = tree[1+bit]
        assert k==tree and len(s)<=len(first)+depth
        logs.append(s)
    assert len(set(logs))==35
    return dict(status='PASS',first=list(first),trees=trees,logs=logs)


def run():
    inherited = attempt(FIRST)
    reps,levels = orbits()
    for trial,first in enumerate(sorted(reps),1):
        found = attempt(first)
        if found['status']=='PASS':
            return dict(inherited=inherited,levels=levels,trial=trial,free=found)
    return dict(inherited=inherited,levels=levels,trial=len(reps),free=dict(status='FAIL'))


if __name__=='__main__':
    result = run()
    print(result['inherited']['status'],result['free']['status'],result['trial'])
    save(Path(sys.argv[1])/'report.json',result)
