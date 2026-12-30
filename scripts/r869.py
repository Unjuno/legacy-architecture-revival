"""Complete input streams for mutable, private query banks."""
from r868 import (Path,sys,json,clock,random,subprocess,adjacency,compile_bank,
                  evaluate,panel,posterior,grammar)
from experiments.faustus_minimal.output_masks import patch_bank

levels = (0,1,4,16,64)
arms = ('adj','rebuild','patch')
universe = sorted(grammar(12))


def stream(seed,first,n):
    rng = random.Random(str(seed)+'churn')
    banks = [first]
    for revision in range(15 if isinstance(n,int) else len(n)):
        old = set(banks[-1])
        positions = rng.sample(range(175),64)
        choices = rng.sample([t for t in universe if t not in old],64)
        new = [(a,b,c) for a,b,c in banks[-1]]
        count = n if isinstance(n,int) else n[revision]
        for j,t in zip(positions[:count],choices):
            new[j] = t
        banks.append(new)
    return banks


def session(a,p,data,banks):
    start = clock()
    ks = posterior(data[0][0][1],p)
    bank = None
    masks = []
    for j,((_,x),q) in enumerate(zip(data,banks)):
        if a=='adj':
            masks.append(adjacency(x,q,ks,None))
        else:
            if j==0 or a=='rebuild':
                bank = compile_bank(q)
            else:
                patch_bank(bank,banks[j-1],q)
            masks.append(evaluate(x,q,ks,bank))
    del bank,ks
    return clock()-start,masks


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                                                python=sys.version)))
    rng = random.Random(869)
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(869001,869065):
            p,offline,first,data = panel(s)
            for n in rng.sample(levels,len(levels)):
                banks = stream(s,first,n)
                row = dict(seed=s,n=n,offline=offline,p=p,trials=[])
                for _ in range(3):
                    order = rng.sample(arms,len(arms))
                    for sequence in (order,order[::-1]):
                        row['trials'].append({a:session(a,p,data,banks) for a in sequence})
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
