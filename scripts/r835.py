"""R835 timing and R836 fresh-process lifecycle."""
from r833 import fixture, Path, sys, random, json, subprocess, LABELS
from r829 import acquire, labels, memory, compile_sources
from experiments.faustus_minimal.snapshots import Snapshot
from time import perf_counter_ns as clock
import gc

table = acquire()
arms = ('full','cow','clone','lazy')


def case(seed,i):
    g,o,q = fixture(seed,i,labels(table),level=(0,25,75)[i%3])
    rng = random.Random(f'{seed}/{i}/patch')
    degree = len(g[0])
    slots = rng.sample(range(len(g)*degree),512)
    edits = [(*divmod(k,degree),(rng.choice(LABELS),bool(rng.getrandbits(1)),rng.randrange(len(g))))
             for k in slots]
    return g,o,q,edits


def stage(g,edits):
    h = g.copy()
    delta = []
    for u,j,e in edits:
        if h[u] is g[u]:
            h[u] = g[u].copy()
        delta.append((u,h[u][j],e))
        h[u][j] = e
    return h,delta


def update(g,parent,edits,arm):
    h,d = stage(g,edits)
    if arm=='lazy':
        return h,compile_sources(h,table,lazy=True)
    plan = Snapshot(h,table) if arm=='full' else parent.patch(d,arm=='clone')
    return h,plan


def timing(seed,i,source=case,counts=(1,32,512)):
    g,o,q,edits = source(seed,i)
    start = clock()
    parent = Snapshot(g,table)
    before = parent.run(o,q)
    setup = clock()-start
    rng = random.Random(seed*100+i)
    for n in counts:
        samples = {a:[] for a in arms}
        answers = {}
        for _ in range(5):
            for a in rng.sample(arms,len(arms)):
                start = clock()
                h,p = update(g,parent,edits[:n],a)
                ans = (p if a=='lazy' else p.run)(o,q)
                elapsed = clock()-start
                samples[a].append(elapsed)
                assert answers.setdefault(a,ans)==ans
                del p,h
        assert parent.run(o,q)==before
        yield dict(seed=seed,i=i,n=n,setup_ns=setup,ns=samples,before=before,answers=answers)


def child(seed,arm):
    assert 'numpy' not in sys.modules
    old,new,answers = [],[],[]
    gc.collect()
    samples = [memory()]
    for i in range(32):
        g,o,q,e = case(seed,i)
        p = Snapshot(g,table)
        answers.append([p.run(o,q)])
        old.append((g,p,e[:32],o,q))
        del g,p,e
    gc.collect()
    samples.append(memory())
    for i,(g,p,e,o,q) in enumerate(old):
        h,s = update(g,p,e,arm)
        new.append((h,s))
        answers[i].append(s.run(o,q))
        assert p.run(o,q)==answers[i][0]
        del g,p,e
    gc.collect()
    samples.append(memory())
    old.clear()
    gc.collect()
    samples.append(memory())
    return dict(seed=seed,arm=arm,samples=samples,answers=answers)


if __name__=='__main__':
    gc.disable()
    if len(sys.argv)==3:
        print(json.dumps(child(int(sys.argv[1]),sys.argv[2])))
    else:
        root = Path(sys.argv[1])
        with (root/'r835.jsonl').open('x') as f:
            for seed in range(83501,83517):
                for i in range(3):
                    for row in timing(seed,i):
                        print(json.dumps(row),file=f)
        with (root/'r836.jsonl').open('x') as f:
            for seed in range(83601,83617):
                for arm in (('cow','full') if seed%2 else ('full','cow')):
                    print(subprocess.check_output([sys.executable,__file__,str(seed),arm],
                                                  text=True).strip(),file=f,flush=True)
