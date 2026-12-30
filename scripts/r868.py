"""R854 prior and R867 bank, measured through acquisition."""
from r867 import Path,sys,json,clock,random,subprocess,adjacency,compile_bank,evaluate
from r854 import sample,posterior,task,grammar,sqrt,combinations


def panel(s,count=16):
    rng = random.Random(s)
    start = clock()
    train = [sample(rng,7,.8)[0] for _ in range(1024)]
    ready = clock()
    matched = sum(a==b for y in train for a,b in combinations(y,2))
    p = sqrt((6*matched/(21*1024)-1)/5)
    times = [ready-start,clock()-ready]
    q = rng.sample(sorted(grammar(12)),175)
    data = [(sample(rng,12,.8),task(rng,12,48)[0]) for _ in range(count)]
    return p,times,q,data


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    rng = random.Random(868)
    with (root/'runs.jsonl').open('x') as dest:
        for seed in range(868001,868065):
            p,times,q,data = panel(seed)
            row = dict(seed=seed,p=p,offline_ns=times)
            for mode in rng.sample(['stable','changing'],2):
                stable = mode=='stable'
                trials = []
                for _ in range(3):
                    order = rng.sample(['adj','bank'],2)
                    for sequence in (order,order[::-1]):
                        trial = {}
                        for a in sequence:
                            fn = adjacency if a=='adj' else evaluate
                            start = clock()
                            program = compile_bank(q) if a=='bank' else None
                            if stable:
                                rules = posterior(data[0][0][1],p)
                            masks = []
                            for (_,z),x in data:
                                if not stable:
                                    rules = posterior(z,p)
                                masks.append(fn(x,q,rules,program))
                            trial[a] = [clock()-start,masks]
                            del program,rules,masks
                        trials.append(trial)
                row[mode] = trials
            print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
