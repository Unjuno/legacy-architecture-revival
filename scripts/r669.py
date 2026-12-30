"""Exact two-context counterexample. Bit indices zero through three denote A through D."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import random
import sys
from r665 import save


def distribution(context):
    atoms = [4,8]
    for mask in range(16):
        if mask<8 and mask.bit_count()%2==context:
            atoms.append(mask)
        if not mask&4 and mask.bit_count()%2!=context:
            atoms.append(mask)
    assert len(atoms)==10
    return [atoms.count(i) for i in range(16)]


def summaries(weights):
    def mass(bits):
        return sum(w for i,w in enumerate(weights) if i&bits==bits)
    return dict(singletons=[mass(1<<i) for i in range(4)],
                pairs=[mass((1<<i)|(1<<j)) for i,j in combinations(range(4),2)],
                sizes=[sum(w for i,w in enumerate(weights) if i.bit_count()==n) for n in range(5)])


def study():
    weights = [distribution(i) for i in range(2)]
    summary = list(map(summaries,weights))
    common = max(a+b for a,b in zip(*weights))
    joint = sum(map(max,weights))
    runs = []
    for seed in range(66901,66906):
        rng = random.Random(seed)
        counts, actions = [], []
        for w in weights:
            samples = Counter(rng.choices(range(16),weights=w,k=1000))
            counts.append([samples[i] for i in range(16)])
            actions.append(max(range(16),key=samples.__getitem__))
        runs.append(dict(seed=seed,counts=counts,actions=actions,
                         correct_mass=sum(w[a] for w,a in zip(weights,actions))))
    return dict(weights=weights,summary=summary,denominator=20,common=common,joint=joint,
                runs=runs,status='PASS' if summary[0]==summary[1] and joint-common>=1 else 'FAIL')


if __name__=='__main__':
    result = study()
    save(Path(sys.argv[1]),result)
    print(result)
