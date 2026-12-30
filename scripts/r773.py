"""Diagnose irrecoverable panel prefixes without oracle feedback."""
from r772 import (np, json, Path, sys, conditional, features, compile_panel,
                  fit, masks, combinations, now)
from check_r755 import hits, keys


def filtered(ids,models,mode,prefix=()):
    panel = list(prefix)
    cells = [sum(1<<i for i in ids)]
    for slot in range(len(panel),4):
        if mode=='gain':
            scores = [sum((c&m).bit_count()*(c&~m).bit_count() for c in cells) for m in masks]
        elif mode=='marginal':
            scores = models[mode][0][features(ids)].sum(axis=0)
        else:
            scores = models['joint'][slot][conditional(ids,panel)].sum(axis=0)
        for i in sorted(range(126),key=lambda j:-scores[j]):
            if i in panel:
                continue
            if mode=='forced':
                panel.append(i)
                break
            nxt = [v for c in cells for v in (c&masks[i],c&~masks[i]) if v]
            if len(nxt)==len(cells) and len(cells)<len(ids):
                continue
            if max(v.bit_count() for v in nxt)<=2**(3-slot):
                panel.append(i)
                cells = nxt
                break
        else:
            return panel
    return panel


def diagnose(ids,panels):
    pairs = list(combinations(ids,2))
    cols = [sum(((keys[i] in h)!=(keys[j] in h))<<b for b,(i,j) in enumerate(pairs))
            for h in hits]
    pool = set(cols)
    two = {x|y for x in pool for y in pool}

    def failure(panel):
        left = (1<<len(pairs))-1
        for j,i in enumerate(panel):
            left &= ~cols[i]
            if not left:
                return 0
            if j==0:
                ok = any((x|y)&left==left for x in pool for y in two)
            elif j==1:
                ok = any(x&left==left for x in two)
            elif j==2:
                ok = any(x&left==left for x in pool)
            else:
                ok = False
            if not ok:
                return j+1
        raise AssertionError('extendible prefix abandoned')
    return {m:failure(p) for m,p in panels.items()}


def run(root,dst):
    stats = {}
    boot = []
    rng = np.random.default_rng(773)
    with dst.open('x') as f:
        for size in [8,10]:
            outcomes = []
            for seed in range(7721,7724):
                tr = json.loads((root/f'train{size}_{seed}.json').read_text())
                train = [(i,p) for i,p in zip(tr['ids'],tr['labels']) if p]
                models = {m:fit(train,m=='joint') for m in ('marginal','joint')}
                for line in (root/f'test{size}_{seed}.jsonl').read_text().splitlines():
                    task = json.loads(line)
                    ids = task['ids']
                    teacher = task['rows']['rare']['panel']
                    if teacher is None:
                        outcomes.append(None)
                        continue
                    panels = {'base':task['rows']['joint']['proposal']}
                    assert filtered(ids,models,'forced')==panels['base']
                    for m in ('joint','marginal','gain'):
                        panels[m] = filtered(ids,models,m)
                    for n in (1,2,3):
                        panels[f'oracle{n}'] = filtered(ids,models,'forced',teacher[:n])
                    errors = diagnose(ids,panels)
                    for m,p in panels.items():
                        assert (errors[m]==0)==(len(p)==4 and compile_panel(ids,p) is not None)
                    print(json.dumps(dict(ids=ids,seed=seed,panels=panels,errors=errors)),file=f)
                    outcomes.append(errors)
            stats[size] = {m:np.bincount([o[m] for o in outcomes if o],minlength=5).tolist()
                           for m in panels}
            valid = np.array([o is not None for o in outcomes])
            delta = np.array([int(o['joint']==0)-int(o['base']==0) if o else 0 for o in outcomes])
            ix = (rng.integers(100,size=(10000,3,100))+np.arange(3)[None,:,None]*100).reshape(10000,300)
            boot.append(np.r_[delta.sum()/valid.sum(),delta[ix].sum(1)/valid[ix].sum(1)])
    diff = np.mean(boot,axis=0)
    lo,hi = np.quantile(diff[1:],[.025,.975])
    stats['difference'] = [diff[0],lo,hi,'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
    return stats


if __name__=='__main__':
    result = run(Path(sys.argv[1]),Path(sys.argv[2]))
    print(result)
    with Path(sys.argv[3]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)
