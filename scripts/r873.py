"""Test sampling bias without exposing changes to the monitor."""
from r872 import (Path,sys,json,random,clock,subprocess,panel,build as standard,
                  schedule,execute,run_arm,universe,cases as original)

cases = (*original,'blind4','blind64')
arms = ('adj','spaced','shift','scan')
moving = [tuple((i+j)%175 for i in schedule['spaced'][0]) for j in range(15)]


def build(seed,first,case):
    if not case.startswith('blind'):
        return standard(seed,first,case)
    rng = random.Random(str(seed)+'blind')
    pool = sorted(set(range(175))-set(schedule['spaced'][0]))
    n = 64 if case.endswith('64') else 4
    banks = [first]
    for _ in range(15):
        old = set(banks[-1])
        new = [(a,b,c) for a,b,c in banks[-1]]
        positions = rng.sample(pool,64)
        choices = rng.sample([t for t in universe if t not in old],64)
        for i,t in zip(positions[:n],choices):
            new[i] = t
        banks.append(new)
    return banks


def route(a,p,data,banks):
    if a in ('spaced','adj'):
        return run_arm(a,p,data,banks)

    def probe(j):
        old,new = banks[j:j+2]
        if a=='shift':
            return sum(old[i]!=new[i] for i in moving[j])>2
        changes = 0
        for x,y in zip(old,new):
            if x!=y:
                changes += 1
                if changes>16:
                    return True
        return False
    return execute('monitor',p,data,banks,probe)


def run(root):
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    rng = random.Random(873)
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(873001,873065):
            p,offline,first,data = panel(s)
            for case in rng.sample(cases,len(cases)):
                banks = build(s,first,case)
                order = rng.sample(arms,len(arms))
                row = dict(seed=s,case=case,p=p,offline=offline,trials=[])
                for j in range(len(order)):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        stop,answers = route(a,p,data,banks)
                        trial[a] = [clock()-start,stop,answers]
                    row['trials'].append(trial)
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
