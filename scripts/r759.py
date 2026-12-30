"""Online permutation learning for the fixed R758 design problem."""
import random
from r758 import Path, sys, json, evaluate, perf_counter

identity = list(range(13))


def propose(rng, mode, best, model, batch):
    if mode == 'learned' and batch:
        available = identity.copy()
        order = []
        for row in model:
            i = rng.choices(available, [row[j]+0.001 for j in available])[0]
            order.append(i)
            available.remove(i)
        return order
    order = (best if mode == 'local' else identity).copy()
    i, j = rng.sample(identity, 2)
    order[i], order[j] = order[j], order[i]
    return order


def run(seed, mode, base):
    start = perf_counter()
    rng = random.Random(seed)
    best = (base['total'], identity)
    model = [[float(i == j) for j in identity] for i in identity]
    trials = []
    updates = []
    winner = base['tree']
    for batch in range(4):
        elite = [best]
        for _ in range(8):
            t = perf_counter()
            order = propose(rng, mode, best[1], model, batch)
            ids = [base['order'][j] for j in order]
            proposal = perf_counter()-t
            row = evaluate(ids, True)
            tree = row.pop('tree')
            row.pop('depths', None)
            row.update(tokens=order, proposal_s=proposal, elapsed=perf_counter()-start)
            trials.append(row)
            if tree is not None:
                elite.append((row['total'], order))
                if row['total'] < min(p[0] for p in elite[:-1]):
                    winner = tree
        t = perf_counter()
        elite.sort(key=lambda p:p[0])
        best = elite[0]
        if mode == 'learned':
            top = elite[:4]
            for i in identity:
                for j in identity:
                    model[i][j] = 0.5*(model[i][j]+sum(p[i] == j for _,p in top)/len(top))
        updates.append(perf_counter()-t)
    return dict(seed=seed, mode=mode, total=best[0], tokens=best[1], tree=winner,
                trials=trials, updates_s=updates, wall_s=perf_counter()-start)


if __name__ == '__main__':
    base = json.loads(Path('results/r758/controls.jsonl').read_text().splitlines()[-1])
    modes = ['random','local','learned']
    with Path(sys.argv[1]).open('x') as f:
        for seed in range(7580,7592):
            j = seed % 3
            for mode in modes[j:]+modes[:j]:
                row = run(seed, mode, base)
                print(json.dumps(row), file=f, flush=True)
                print(seed,mode,row['total'],flush=True)
