"""Exact single substitution screen around the R761 prefix."""
from r761 import split, value, realize, full, masks, keys, execute, Path, json, sys, perf_counter
from r760 import lower
from math import inf


def residual(ids):
    a,b = full,0
    for i in ids:
        (a,b),_ = split(a,b,i)
    return a,b


def test(order, cost):
    policy,n,status = realize(order)
    row = dict(states=n,status=status)
    if policy is not None:
        depths = [[execute(policy,k,f,16) for f in range(-1,16)] for k in keys]
        assert sum(d[0] for d in depths) == cost
        row.update(tree=policy,depths=depths)
    return row


if __name__ == '__main__':
    start = perf_counter()
    base = json.loads(Path('results/r760/bound.json').read_text())['order']
    with Path(sys.argv[1]).open('x') as f:
        for old in sorted(set(base)):
            rest = base.copy()
            rest.remove(old)
            for new in range(len(masks)):
                if new == old:
                    continue
                ids = rest+[new]
                a,b = residual(ids)
                row = dict(old=old,new=new,clean=a.bit_count(),spent=b.bit_count())
                if value(a,b,3) != inf:
                    bound = lower(ids)
                    if bound['cost'] != inf:
                        row.update(bound)
                        if bound['cost'] < 245:
                            row['attempt'] = test(bound['order'],bound['cost'])
                row['elapsed'] = perf_counter()-start
                print(json.dumps(row,allow_nan=False),file=f,flush=True)
