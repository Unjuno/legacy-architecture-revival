"""Realize optimal relaxed splits with legal bag queries."""
from math import inf
from time import perf_counter
from r760 import relaxed, masks, full, Path, json, sys, cache
from check_r755 import keys, execute


def value(a,b,d):
    return relaxed(a.bit_count(),b.bit_count(),d)


def split(a,b,i):
    m = masks[i]
    return (a&~m,(b&~m)|(a&m)), (a&m,(b&m)|(a&~m))


def prefixes(ids,a,b,d,target):
    if not ids:
        if value(a,b,d) == target:
            yield ()
        return
    for i in sorted(set(ids)):
        x,y = split(a,b,i)
        tail = ids.copy()
        tail.remove(i)
        budget = target-a.bit_count()-value(*y,d-1)
        if value(*x,d-1) <= budget:
            for suffix in prefixes(tail,*x,d-1,budget):
                yield (i,)+suffix


def realize(prefix):
    states = 0

    @cache
    def tree(a,b,d,forced):
        nonlocal states
        states += 1
        if states > 50000:
            raise TimeoutError
        if (a|b).bit_count() <= 1:
            return max(0,(a|b).bit_length()-1)
        if not d or value(a,b,d) == inf:
            return None
        options = []
        for i in ([forced[0]] if forced else range(len(masks))):
            x,y = split(a,b,i)
            if not forced and a.bit_count()+value(*x,d-1)+value(*y,d-1) != value(a,b,d):
                continue
            options.append((max((u|v).bit_count() for u,v in (x,y)),i,x,y))
        for _,i,x,y in sorted(options):
            right = tree(*y,d-1,())
            if right is not None:
                left = tree(*x,d-1,forced[1:])
                if left is not None:
                    return [i,left,right]
        return None

    try:
        policy = tree(full,0,16,prefix)
        return policy,states,'PASS' if policy is not None else 'MISS'
    except TimeoutError:
        return None,states,'UNCERTAIN'


if __name__ == '__main__':
    from itertools import islice
    ref = json.loads(Path('results/r760/bound.json').read_text())
    start = perf_counter()
    with Path(sys.argv[1]).open('x') as f:
        for j,order in enumerate(islice(prefixes(ref['order'],full,0,16,245),101)):
            if not j:
                assert list(order) == ref['order']
            policy,n,status = realize(order)
            row = dict(order=order, states=n, status=status, tree=policy, elapsed=perf_counter()-start)
            if policy is not None:
                row['depths'] = [[execute(policy,k,f,16) for f in range(-1,16)] for k in keys]
                assert sum(d[0] for d in row['depths']) == 245
            print(json.dumps(row),file=f,flush=True)
            if policy is not None:
                break
        print(j,status,n)
