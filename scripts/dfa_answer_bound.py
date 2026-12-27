"""Exact transcript counting converse for independent binary answer flips."""
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import json


def ceiling(m, n, p=Fraction(1,20)):
    assert m >= 1 and n >= 0 and 0 <= p <= Fraction(1,2)
    remaining = 2**n
    mass = Fraction()
    for errors in range(n+1):
        take = min(remaining, m*comb(n, errors))
        mass += take*p**errors*(1-p)**(n-errors)
        remaining -= take
        if not remaining:
            break
    return mass/m


def test():
    for n in range(7):
        for m in (1,2,3,7,100):
            assert ceiling(m,n,Fraction(1,2)) == Fraction(1,m)
            assert ceiling(m,n, Fraction()) == min(1,Fraction(2**n,m))
            weights = [19**bits.count(0) for bits in product([0,1],repeat=n)]*m
            assert ceiling(m,n)==Fraction(sum(sorted(weights,reverse=True)[:2**n]),m*20**n)


def pool_size():
    files = [Path('results/r122/tasks.jsonl')]
    for cycle in ('123','124','130','132b','133','134'):
        paths = list(Path('results/r'+cycle).glob('*.jsonl'))
        assert paths
        files.extend(paths)
    excluded = {r['target'] for f in files for r in map(json.loads,f.read_text().splitlines())}
    for s in range(12301,12304):
        excluded.update(json.loads(Path(f'results/r123/{s}.fit').read_text())[0])
        excluded.update(x[0] for x in json.loads(Path(f'results/r128/{s+500}-128.json').read_text())['rows'])
    assert excluded <= set(range(56014))
    return 56014-len(excluded)


if __name__ == '__main__':
    test()
    for m in (56014,pool_size()):
        print(m, {n:float(ceiling(m,n)) for n in (20,24,28,32)},
              'first ceiling >=99%',next(n for n in range(65) if ceiling(m,n)>=Fraction(99,100)))
