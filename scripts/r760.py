"""Lower bound by arbitrary partitions off a constrained negative path."""
from functools import cache
from math import inf
from r758 import source, masks, full, Path, json, sys


@cache
def relaxed(a,b,d):
    if a+b <= 1:
        return 0
    if (d+1)*a+b > 2**d:
        return inf
    if not a:
        return 0
    return a+min(relaxed(i,j+a-i,d-1)+relaxed(a-i,b-j+i,d-1)
                 for i in range(a//2+1) for j in range(b+1))


def lower(ids, fixed=False):
    @cache
    def dp(remaining,a,b):
        d = 16-len(ids)+remaining.bit_count()
        if a|b == 0 or (a|b).bit_count() == 1:
            return 0, ()
        if not remaining:
            return relaxed(a.bit_count(),b.bit_count(),d), ()
        best = (inf, ())
        for i, probe in enumerate(ids):
            if remaining >> i & 1:
                m = masks[probe]
                yes = relaxed((a&m).bit_count(), ((b&m)|(a&~m)).bit_count(), d-1)
                cost, tail = dp(remaining ^ (1<<i), a&~m, (b&~m)|(a&m))
                best = min(best, (a.bit_count()+yes+cost, (probe,)+tail))
                if fixed:
                    break
        return best
    cost, order = dp((1<<len(ids))-1,full,0)
    return dict(cost=cost,order=order,states=dp.cache_info().currsize)


if __name__ == '__main__':
    result = lower(source()['spine'][:13])
    for line in Path('results/r758/controls.jsonl').read_text().splitlines():
        row = json.loads(line)
        assert result['cost'] <= lower(row['order'],True)['cost'] <= row['total']
    print(result)
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(result,allow_nan=False),file=f)
