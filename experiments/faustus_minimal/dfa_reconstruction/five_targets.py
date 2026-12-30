import random


def five_targets(seed, seen):
    rng = random.Random(seed)
    while True:
        raw = rng.choices(range(5),k=10)
        mask = rng.randrange(1,31)
        order = [0]
        for i in order:
            for v in raw[2*i:2*i+2]:
                if v not in order:
                    order.append(v)
        if len(order)!=5:
            continue
        t = tuple(order.index(raw[2*i+s]) for i in order for s in (0,1))
        a = sum(((mask>>v)&1)<<i for i,v in enumerate(order))
        labels = [(a>>i)&1 for i in range(5)]
        for _ in range(4):
            pairs = [(labels[i],labels[t[2*i]],labels[t[2*i+1]]) for i in range(5)]
            labels = [pairs.index(x) for x in pairs]
        if len(set(labels))==5 and t not in seen:
            seen.add(t)
            yield t,a
