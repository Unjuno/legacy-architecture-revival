"""Independent partition and mismatch checks, followed by paired evaluation."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


from dfa_five import agreement, catalogue, loss, verify_optimum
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
