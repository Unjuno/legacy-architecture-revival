"""Active binary probes for the 15 unordered collision keys."""
from r727 import graph, events, RULES, PAIRS, random, Path, json, save, sys
from r694 import facts
from r721 import SHIFT

DESIGN = [tuple(sorted([j for j in range(5) if j!=i]+[(i+1)%4])) for i in range(4)]


def signature(bags):
    return [sum((1<<i) for i,bag in enumerate(bags) if rule(facts(bag))) for rule in RULES]


def sample(rng,size=None):
    bags = []
    while len(bags)<4:
        bag = tuple(sorted(rng.choices(range(5),k=size or rng.randint(3,6))))
        if bag not in bags:
            bags.append(bag)
    return bags


def tasks(seed):
    rng = random.Random(seed)
    for rates in SHIFT:
        for _ in range(100):
            for key in range(15):
                yield (rates,key,[sample(rng),sample(rng,5),DESIGN],
                       rng.sample(range(15),15),[rng.random() for _ in range(4)],
                       rng.choices(range(5),k=32),[rng.randrange(16) for _ in range(32)])


def run(seed):
    assert len(set(signature(DESIGN)))==15
    for rates,key,arms,order,draws,shapes,dest in tasks(seed):
        accepted = graph(shapes,dest)
        truth = events(key,accepted,shapes,dest)
        results = []
        for bags in arms:
            codes = signature(bags)
            clean = codes[key]
            noisy = clean
            for i,u in enumerate(draws):
                if u<rates[0 if clean&(1<<i) else 1]:
                    noisy ^= 1<<i
            ideal = next(k for k in order if codes[k]==clean)
            pick = min(order,key=lambda k:(codes[k]^noisy).bit_count())
            pred = events(pick,accepted,shapes,dest)
            results.append([clean,noisy,ideal,pick,int(pred==truth)])
        yield [key,int(bool(truth)),results]


if __name__=='__main__':
    for seed in range(72801,72806):
        save(Path(sys.argv[1])/f'{seed}.json',list(run(seed)))
