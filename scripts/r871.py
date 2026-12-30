"""Monitor active banks and switch permanently after a high sample."""
from itertools import permutations
from r869 import Path,sys,json,random,clock,subprocess,panel,stream,adjacency,compile_bank,patch_bank,evaluate,posterior

arms = ('adj','monitor','route')
patterns = {'low':[4]*15,'high':[64]*15,'rise':[4]*7+[64]*8,'fall':[64]*7+[4]*8}



def high(old,new):
    return sum(old[i]!=new[i] for i in range(16))>2


def execute(a,p,data,banks,probe=None):
    direct = a=='adj' or (probe(0) if probe else high(banks[0],banks[1]))
    ks = posterior(data[0][0][1],p)
    bank = None if direct else compile_bank(banks[0])
    stop = 0 if direct else len(banks)
    masks = []
    for j,((_,x),q) in enumerate(zip(data,banks)):
        if not direct and j>1 and a=='monitor' and (probe(j-1) if probe else high(banks[j-1],q)):
            stop = j
            direct = True
            bank = None
        if direct:
            masks.append(adjacency(x,q,ks,None))
        else:
            if j:
                patch_bank(bank,banks[j-1],q)
            masks.append(evaluate(x,q,ks,bank))
    return stop,masks


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    rng = random.Random(871)
    with (root/'runs.jsonl').open('x') as dest:
        for seed in range(871001,871065):
            p,offline,first,data = panel(seed)
            for mode in rng.sample(list(patterns),4):
                banks = stream(seed,first,patterns[mode])
                row = dict(seed=seed,mode=mode,p=p,offline=offline,trials=[])
                for order in rng.sample(list(permutations(arms)),6):
                    trial = {}
                    for a in order:
                        start = clock()
                        choice,masks = execute(a,p,data,banks)
                        trial[a] = [clock()-start,choice,masks]
                    row['trials'].append(trial)
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
