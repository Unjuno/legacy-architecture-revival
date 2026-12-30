"""Find promising legal paths under a relaxed cost threshold."""
from r763 import dp, groups, sizes
from r762 import test, split, value, masks, full, json, Path, sys, perf_counter
from functools import cache


@cache
def counts(mask):
    return tuple((mask & g).bit_count() for g in groups)


def search(target):
    start = perf_counter()
    expanded = 0
    attempts = []
    seen = set()

    def visit(a,b,d,budget,path):
        nonlocal expanded
        state = (a,b,d,budget)
        if state in seen:
            return
        expanded += 1
        if expanded > 100000 or len(attempts) >= 100:
            raise TimeoutError
        if d == 3:
            cost = target-budget+value(a,b,d)
            row = test(path,cost)
            attempts.append(dict(path=path,cost=cost,**row))
            return row['status'] == 'PASS'
        options = {}
        for i in range(len(masks)):
            (x,y),pos = split(a,b,i)
            key = (counts(x),counts(y)) if d == 16 else (x,y)
            if key in options:
                continue
            rest = budget-a.bit_count()-value(*pos,d-1)
            bound,_ = dp(counts(x),counts(y),d-1)
            if rest >= bound:
                options[key] = (bound-rest,i,x,y,rest)
        before = len(attempts)
        for _,i,x,y,rest in sorted(options.values()):
            if visit(x,y,d-1,rest,path+(i,)):
                return True
        if before == len(attempts):
            seen.add(state)
    try:
        status = 'PASS' if visit(full,0,16,target,()) else 'NO_WITNESS'
    except TimeoutError:
        status = 'CAPPED'
    return dict(target=target,expanded=expanded,attempts=attempts,status=status,
                seconds=perf_counter()-start)


if __name__ == '__main__':
    dp(sizes,(0,0,0),16)
    with Path(sys.argv[1]).open('x') as f:
        for target in range(239,245):
            row = search(target)
            print(target,row['status'],row['expanded'],len(row['attempts']),flush=True)
            print(json.dumps(row), file=f, flush=True)
            if row['status'] == 'PASS':
                break
