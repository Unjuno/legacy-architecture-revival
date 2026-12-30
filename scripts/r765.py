"""Exact capped feasibility in two integer budgets, clean cost and depth."""
from r764 import dp, counts, sizes, masks, full, split, value, cache, sys, json, Path, perf_counter
from check_r755 import keys, execute


def run(target, canonical=None):
    start = perf_counter()
    states = [0,0]
    failed = set()

    def bound(a,b,d,spine):
        if spine and d>3:
            return dp(counts(a),counts(b),d)[0]
        return value(a,b,d)

    @cache
    def solve(a,b,d,budget,spine):
        if canonical and spine:
            key = (canonical(a,b),d,budget)
            if key in failed:
                return None
        states[spine] += 1
        if states[0]>1000000 or states[1]>500000:
            raise TimeoutError
        if (a|b).bit_count() <= 1:
            return max(0,(a|b).bit_length()-1)
        if d == 0:
            return None
        left = budget-a.bit_count()
        options = {}
        for i in range(len(masks)):
            x,y = split(a,b,i)
            if x in options:
                continue
            low = bound(*y,d-1,False)
            high = left-bound(*x,d-1,spine)
            if low <= high:
                options[x] = (low-high,max(sum(z.bit_count() for z in c) for c in (x,y)),
                              i,low,high,x,y)
        for _,_,i,low,high,x,y in sorted(options.values()):
            for price in range(low,high+1):
                yes = solve(*y,d-1,price,False)
                if yes is None:
                    continue
                no = solve(*x,d-1,left-price,spine and d>4)
                if no is not None:
                    return [i,no,yes]
                break
        if canonical and spine:
            failed.add(key)
        return None

    try:
        tree = solve(full,0,16,target,True)
        status = 'PASS' if tree is not None else 'FAIL'
    except TimeoutError:
        status,tree = 'UNCERTAIN',None
    row = dict(target=target,states=states,status=status,seconds=perf_counter()-start,tree=tree)
    if tree is not None:
        depths = [[execute(tree,k,f,16) for f in range(-1,16)] for k in keys]
        assert sum(d[0] for d in depths) <= target
        row['depths'] = depths
    solve.cache_clear()
    return row


if __name__ == '__main__':
    dp(sizes,(0,0,0),16)
    with Path(sys.argv[1]).open('x') as f:
        for target in range(242,245):
            row = run(target)
            print(target,row['status'],row['states'],flush=True)
            print(json.dumps(row),file=f,flush=True)
            if row['status']=='PASS':
                break
