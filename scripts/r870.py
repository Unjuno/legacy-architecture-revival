"""One-shot route by estimated edit density, fixed and shifting workloads."""
from itertools import permutations
from r869 import Path,sys,json,random,clock,subprocess,panel,stream,session

arms = ('adj','patch','route')
patterns = {'low':[4]*15,'high':[64]*15,'rise':[4]*7+[64]*8,'fall':[64]*7+[4]*8}


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    rng = random.Random(870)
    with (root/'runs.jsonl').open('x') as dest:
        for seed in range(870001,870065):
            p,offline,first,data = panel(seed)
            for mode in rng.sample(list(patterns),4):
                banks = stream(seed,first,patterns[mode])
                row = dict(seed=seed,mode=mode,p=p,offline=offline,trials=[])
                for order in rng.sample(list(permutations(arms)),6):
                    trial = {}
                    for a in order:
                        start = clock()
                        choice = a
                        if a=='route':
                            changes = sum(banks[0][i]!=banks[1][i] for i in range(16))
                            choice = 'patch' if changes<=2 else 'adj'
                        _,masks = session(choice,p,data,banks)
                        trial[a] = [clock()-start,choice,masks]
                    row['trials'].append(trial)
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
