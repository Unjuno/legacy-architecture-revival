"""Recompute the ranking and query intervention from R179 artifacts."""
import json, random, sys
from pathlib import Path
import numpy as np
from dfa_five import m, catalogue, verify_optimum, agreement

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
decisions = list(map(json.loads,(root/'decisions.jsonl').open()))
assert len(rows)==len(decisions)==384
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r178/tasks.jsonl')))
panel = json.load(open('results/r152/panels.json'))['panel']
t,valid = catalogue()
lookup = {tuple(row):i for i,row in enumerate(t)}
lines = {n:(root/f'search{n}.txt').read_text().splitlines() for n in (40,48)}
report = {}
for n,v in lines.items():
    g,size,setup,hz = map(int,v[0].split())
    assert len(v)==385 and (g,size,hz)==(len(t),valid.sum(),1000000)
    report[n] = dict(setup_s=setup/hz)
arms = ['E64','E256','L64','L256']
bounds = []
with (root/'scores.jsonl').open('x') as fh:
    for block,seed in enumerate(range(17901,17904)):
        scores = []
        for i in range(128):
            pos = 128*block+i
            r,d = rows[pos],decisions[pos]
            key = seed*1000+i
            gt = r['gold']
            assert r['key']==key and tuple(gt[0]) not in seen
            assert 1<=gt[1]<=30 and valid[lookup[tuple(gt[0])],gt[1]-1]
            seen.add(tuple(gt[0]))
            qs = panel+random.Random(key+1000000).sample([q for q in range(511) if q not in panel],32)
            rng = random.Random(key)
            noise = [int(rng.random()<.05) for _ in range(56)]
            assert noise==r['noise']
            assert r['trace']==[[q,m.accepts(*gt,m.WORDS[q])^z] for q,z in zip(qs[:48],noise)]
            rec = dict(key=key)
            for n in lines:
                ticks,*raw = map(int,lines[n][pos+1].split())
                assert ticks>0
                rec[str(n)] = ticks/1000
                cand = [(x[0],x[1:11],x[11]) for x in np.reshape(raw,(256,12)).tolist()]
                assert cand==sorted(cand) and len(set(map(str,cand)))==256
                if i==0:
                    assert cand==verify_optimum(r['trace'][:n],t,valid,256)
                machines = [(u,a) for s,u,a in cand]
                assert all(1<=a<=30 and valid[lookup[tuple(u)],a-1] for u,a in machines)
                # Expand all words of one length at once, alternating a/b children.
                trans = np.array([u for u,a in machines],np.uint8)
                masks = np.array([a for u,a in machines])
                levels = [np.zeros((256,1),np.uint8)]
                for _ in range(8):
                    idx = 2*levels[-1][:,:,None]+np.array([0,1])
                    levels.append(trans[np.arange(256)[:,None,None],idx].reshape(256,-1))
                table = (masks[:,None]>>np.hstack(levels))&1
                loss = (table[:,qs[:n]]!=[y for _,y in r['trace'][:n]]).sum(1)
                assert loss.tolist()==[s for s,u,a in cand]
                for w in (64,256):
                    arm = ('E' if n==40 else 'L')+str(w)
                    log = d[arm]
                    assert len(log['trace'])==56-n and log['ns']>0
                    err = loss[:w].copy()
                    for j,(q,y) in enumerate(log['trace'],n):
                        top = sorted(range(w),key=err.__getitem__)[:16]
                        v = table[top]
                        count = v.sum(0)
                        assert q==np.argmax(np.where(v[0]!=v[1],count*(16-count),-1))
                        assert y==m.accepts(*gt,m.WORDS[q])^noise[j]
                        err += table[:w,q]!=y
                    assert log['selected']==err.argmin()
                    winner = machines[log['selected']]
                    exact = m.equivalent(winner,gt)
                    assert exact==(winner==tuple(gt))
                    rec[arm] = [int(tuple(gt) in machines[:w]),int(exact),agreement(winner,gt),log['ns']/1e6]
            scores.append(rec)
            print(json.dumps(rec),file=fh)
        b = report[seed] = {}
        for arm in arms:
            inc,exact,acc,ms = np.array([r[arm] for r in scores]).T
            b[arm] = dict(included=int(sum(inc)),exact=int(sum(exact)),accuracy=acc.mean(),
                          ms=np.quantile(ms,[0,.5,1]).tolist())
        for a,c in [('E256','L64'),('E64','L64'),('E256','L256'),('L256','L64'),('E256','E64')]:
            delta = np.array([r[a][1]-r[c][1] for r in scores])
            ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
            b[a+'-'+c] = dict(delta=delta.mean(),ci=ci.tolist(),wins=int(sum(delta>0)),losses=int(sum(delta<0)))
        bounds.append(b['E256-L64']['ci'])
report['decision'] = ('PASS' if all(l>=.03 for l,h in bounds) else
                      'FAIL' if all(h<.03 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
