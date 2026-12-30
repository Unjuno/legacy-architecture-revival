"""Exhaustive mandatory insertion check for the offline replacement bound."""
from functools import lru_cache
from itertools import product
from r442 import minimum_misses


@lru_cache(None)
def optimum(sequence,capacity,cache=frozenset()):
    if not sequence:
        return 0
    key,rest = sequence[0],sequence[1:]
    if key in cache:
        return optimum(rest,capacity,cache)
    if len(cache)<capacity:
        return 1+optimum(rest,capacity,cache|{key})
    return 1+min(optimum(rest,capacity,(cache-{victim})|{key}) for victim in cache)


if __name__=='__main__':
    checks = 0
    for capacity in (1,2,3):
        for n in range(8):
            for sequence in product(range(4),repeat=n):
                assert minimum_misses(sequence,capacity)==optimum(sequence,capacity)
                checks += 1
    print(checks,'checks passed')
