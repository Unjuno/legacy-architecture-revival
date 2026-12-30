"""Position schedules for R871's permanent fallback."""
from r871 import Path,sys,json,random,clock,subprocess,panel,stream,execute
from r869 import universe,session

arms = ('adj','patch','prefix','spaced','rotate')
cases = ('cluster4','cluster64','uniform4','uniform64')
schedule = dict(prefix=[tuple(range(16))]*15,
                spaced=[tuple(i*175//16 for i in range(16))]*15,
                rotate=[tuple((16*j+i)%175 for i in range(16)) for j in range(15)])


def build(seed,first,case):
    n = 64 if case.endswith('64') else 4
    if case.startswith('uniform'):
        return stream(seed,first,n)
    rng = random.Random(str(seed)+'cluster')
    offset = rng.randrange(175)
    banks = [first]
    for _ in range(15):
        old = set(banks[-1])
        choices = rng.sample([t for t in universe if t not in old],64)
        new = [(a,b,c) for a,b,c in banks[-1]]
        for j in range(n):
            new[(offset+j)%175] = choices[j]
        banks.append(new)
    return banks


def run_arm(a,p,data,banks):
    if a in ('adj','patch'):
        return (0 if a=='adj' else 16),session(a,p,data,banks)[1]
    positions = schedule[a]

    def probe(j):
        old,new = banks[j:j+2]
        return sum(old[i]!=new[i] for i in positions[j])>2
    return execute('monitor',p,data,banks,probe)


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version)
    (root/'meta.json').write_text(json.dumps(meta))
    rng = random.Random(872)
    with (root/'runs.jsonl').open('x') as dest:
        for s in range(872001,872065):
            p,offline,first,data = panel(s)
            for case in rng.sample(cases,4):
                banks = build(s,first,case)
                order = rng.sample(arms,len(arms))
                row = dict(seed=s,case=case,p=p,offline=offline,trials=[])
                for j in range(len(order)):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        stop,answers = run_arm(a,p,data,banks)
                        trial[a] = [clock()-start,stop,answers]
                    row['trials'].append(trial)
                print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
