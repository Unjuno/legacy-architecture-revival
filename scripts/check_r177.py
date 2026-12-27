"""Independent partition and mismatch checks, followed by paired evaluation."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def catalogue():
    # Generate all reachable BFS transitions in vectorized prefix order.
    t = np.zeros((1,0),np.uint8)
    for i in range(10):
        x = np.repeat(t,5,axis=0)
        y = np.tile(np.arange(5,dtype=np.uint8),len(t))
        seen = x.max(1,initial=0)+1
        t = np.column_stack((x,y))[(seen>i//2)&(y<=seen)]
    t = t[t.max(1)==4]
    masks = np.arange(1,31)
    minimal = np.empty((len(t),30),bool)
    idx = np.arange(len(t))[:,None]
    for j,a in enumerate(masks):
        labels = np.tile((a>>np.arange(5))&1,(len(t),1)).astype(np.int32)
        for _ in range(3):
            labels = (labels&1) + 2*labels[idx,t[:,::2]] + 2*int(labels.max()+1)*labels[idx,t[:,1::2]]
        minimal[:,j] = (np.diff(np.sort(labels,axis=1),axis=1)>0).all(1)
    return t,minimal


def verify_optimum(trace, t, valid):
    count = np.zeros((len(t),5),np.int16)
    idx = np.arange(len(t))
    for q,y in trace:
        h = np.zeros(len(t),np.uint8)
        for ch in m.WORDS[q]:
            h = t[idx,2*h+(ch=='b')]
        count[idx,h] += 1-2*y
    scores = sum(y for q,y in trace)+count@((np.arange(1,31)>>np.arange(5)[:,None])&1)
    scores[~valid] = 49
    i,j = np.unravel_index(scores.argmin(),scores.shape)
    return scores.min(), (scores==scores.min()).sum(), t[i].tolist(), j+1


def agreement(machine, target):
    t,a = machine
    u,b = target
    # Backward recursion for probability of agreement given each state pair.
    p = np.equal.outer((a>>np.arange(len(t)//2))&1,(b>>np.arange(5))&1).astype(float)
    edges = [np.ix_(t[k::2],u[k::2]) for k in (0,1)]
    for _ in range(68):
        p = .5*(p[edges[0]]+p[edges[1]])
    return float(p[0,0])


def loss(machine,trace):
    return sum(m.accepts(*machine,m.WORDS[q])!=y for q,y in trace)


root = Path(sys.argv[1])
lines = (root/'search.txt').read_text().splitlines()
graphs,n,setup,hz = map(int,lines[0].split())
t,valid = catalogue()
assert (graphs,n)==(len(t),valid.sum()) and len(lines)==385
cat = m.build_catalog()
previous = {r['key']:r for r in map(json.loads,open('results/r176/agreement.ndjson'))}
report = dict(setup_s=setup/hz, languages=n, topologies=graphs)
bounds = []
failures = dict(strict=0, four_tie=0, five_tie=0)
lookup = {bytes(row):i for i,row in enumerate(t)}
records = []
for block,seed in enumerate(range(17601,17604)):
    rows = list(map(json.loads,open(f'results/r176/{seed}.jsonl')))[128:]
    assert len(rows)==128
    values = []
    for i,r in enumerate(rows):
        best,ties,ticks,*body = map(int,lines[1+128*block+i].split())
        f = body[:-1],body[-1]
        d = cat[r['chosen']][:2]
        gt = r['gold']
        trace = r['trace']
        if i==0:
            assert verify_optimum(trace,t,valid)==(best,ties,*f)
        assert len(f[0])==10 and all(0<=v<5 for v in f[0]) and 0<f[1]<31
        assert valid[lookup[bytes(f[0])],f[1]-1]
        assert best==loss(f,trace)<=loss(gt,trace) and ties>=1 and ticks>0
        dl = loss(d,trace)
        u = f if best<dl else d
        score = [agreement(x,gt) for x in (d,f,u)]
        assert abs(score[0]-(1-int(previous[r['key']]['D'][1])/2**68))<1e-12
        exact = [m.equivalent(x,gt) for x in (d,f,u)]
        assert not exact[0] and (not exact[1] or best==loss(gt,trace))
        if best==loss(gt,trace) and ties==1:
            assert exact[1]
        if not exact[2]:
            if min(dl,best)<loss(gt,trace):
                failures['strict'] += 1
            elif dl==best:
                failures['four_tie'] += 1
            else:
                assert ties>1
                failures['five_tie'] += 1
        rec = dict(key=r['key'],accuracy_DFU=score,exact_DFU=exact,loss_DFG=[dl,best,loss(gt,trace)],
                   ties=ties,search_s=ticks/hz)
        records.append(rec)
        values.append(rec)
    acc = np.array([v['accuracy_DFU'] for v in values])
    diff = acc[:,2]-acc[:,0]
    draws = np.random.default_rng(seed).choice(diff,(10000,128)).mean(1)
    ci = np.quantile(draws,[.025,.975]).tolist()
    bounds.append(ci)
    dl,fl,gl = np.array([v['loss_DFG'] for v in values]).T
    report[seed] = dict(accuracy_DFU=acc.mean(0).tolist(),
        exact_DFU=np.sum([v['exact_DFU'] for v in values],0).tolist(),
        gain=diff.mean(),ci=ci,strictly_better_than_gold=int(sum(fl<gl)),
        gold_tied=int(sum(fl==gl)),multiple=sum(v['ties']>1 for v in values),
        use_five=int(sum(fl<dl)),wins=int(sum(diff>1e-12)),losses=int(sum(diff< -1e-12)),
        seconds_min_med_max=np.quantile([v['search_s'] for v in values],[0,.5,1]).tolist())
report['union_failures'] = failures
report['decision'] = ('PASS' if all(l>=.05 for l,h in bounds) else
                      'FAIL' if all(h<.05 for l,h in bounds) else 'UNCERTAIN')
with (root/'tasks.jsonl').open('x') as fh:
    for rec in records:
        print(json.dumps(rec),file=fh)
print(json.dumps(report,indent=2))
