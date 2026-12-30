"""Discard the private partial bank when the change count crosses 16."""
from r873 import Path,sys,json,random,clock,subprocess,panel,build,cases,route
from r869 import compile_bank,evaluate,posterior,adjacency
from experiments.faustus_minimal.output_masks import INDEX

arms = ('adj','scan','shift','integrated')


def toggle(bank,j,old,new):
    cross,repeated = bank
    bit = 1<<j
    for a,b,c in (old,new):
        if a!=b:
            cross[INDEX[a,b]] ^= bit
        if b!=c:
            cross[INDEX[b,c]] ^= bit
        if a==b or b==c:
            repeated[b] ^= bit
        else:
            cross[INDEX[a,c]] ^= bit


def integrate(p,data,banks):
    ks = posterior(data[0][0][1],p)
    initial = []
    for i,(old,new) in enumerate(zip(banks[0],banks[1])):
        if old!=new:
            if len(initial)==16:
                return 0,[adjacency(x,q,ks,None) for (_,x),q in zip(data,banks)]
            initial.append((i,old,new))
    bank = compile_bank(banks[0])
    masks = [evaluate(data[0][1],banks[0],ks,bank)]
    for i,old,new in initial:
        toggle(bank,i,old,new)
    masks.append(evaluate(data[1][1],banks[1],ks,bank))
    for j in range(2,len(banks)):
        count = 0
        for i,(old,new) in enumerate(zip(banks[j-1],banks[j])):
            if old!=new:
                if count==16:
                    del bank
                    masks.extend(adjacency(data[k][1],banks[k],ks,None) for k in range(j,len(banks)))
                    return j,masks
                toggle(bank,i,old,new)
                count += 1
        masks.append(evaluate(data[j][1],banks[j],ks,bank))
    return len(banks),masks


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    rng = random.Random(874)
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(874001,874065):
            p,offline,first,data = panel(s)
            for case in rng.sample(cases,len(cases)):
                banks = build(s,first,case)
                order = rng.sample(arms,len(arms))
                row = dict(seed=s,case=case,p=p,offline=offline,trials=[])
                for j in range(len(order)):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        stop,answers = integrate(p,data,banks) if a=='integrated' else route(a,p,data,banks)
                        trial[a] = [clock()-start,stop,answers]
                    row['trials'].append(trial)
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
