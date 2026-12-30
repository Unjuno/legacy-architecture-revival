"""Blind disagreement detection and a prior-free impossibility check."""
from itertools import combinations
from r858 import (weights,permutations,np,clock,inputs,infer,grammar,bind,lanes,
                  compile_lanes,random,Path,sys,json,subprocess)

edges = list(combinations(range(12),2))


def setup():
    priors = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    return priors,compile_lanes(grammar(12))


def possible(z,x,q):
    """A degree test can vary only when both Boolean outcomes fit probes."""
    deg = [0]*12
    for (u,v),bit in zip(edges,x):
        deg[u] += bit
        deg[v] += bit
    uncertain = set()
    for u,d in enumerate(deg):
        if 1<=d<=5 and 1 not in z[u][:d] and -1 not in z[u][d-1:]:
            uncertain.add(u)
    if not uncertain:
        return False
    active = {e for e,b in zip(edges,x) if b}
    for a,b,c in q:
        if b in uncertain and (a==b or b==c) and (a,c) not in active:
            return True
    return False


def detect(z,x,q,priors,base,screen):
    if screen and not possible(z,x,q):
        return 0,None
    answers = []
    for prob in priors:
        rules = infer(z,prob)
        answers.append(lanes(x,bytes(len(x)),q,bind(base,rules,12)))
    return answers[0]^answers[1],answers


def control(q,mask,rng):
    pool = [i for i,t in enumerate(q) if len(set(t))<3]
    return sum(1<<j for j in rng.sample(pool,mask.bit_count()))


def run(root):
    start = clock()
    priors,base = setup()
    meta = dict(setup_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,numpy=np.__version__)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    for study,seeds in [(860,range(86001,86129)),(861,range(86151,86183))]:
        rng = random.Random(study)
        with (root/f'r{study}.jsonl').open('x') as dest:
            for seed in seeds:
                for f in range(2):
                    for i,(ks,z,x,q) in enumerate(inputs(seed,f)):
                        row = dict(seed=seed,f=f,i=i,ks=ks,z=z,x=x,q=q,trials=[])
                        for _ in range(1 if study==860 else 3):
                            trial = {}
                            for screen in ([False] if study==860 else rng.sample([False,True],2)):
                                start = clock()
                                mask,answers = detect(z,x,q,priors,base,screen)
                                ns = clock()-start
                                trial['gate' if screen else 'full'] = [ns,mask,answers]
                            row['trials'].append(trial)
                        if study==860:
                            row['control'] = control(q,mask,rng)
                        print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
