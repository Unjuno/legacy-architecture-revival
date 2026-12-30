"""Reconstruct sequential proposals from pair membership, then enumerate histories."""
from itertools import combinations
from check_r737 import (TRUTH, L, FIRST, np, json, Path, coefficients, accuracy,
                        Fraction, product, save, sys, context, code, verify_training)
from r739 import N, ARMS

GRID = list(product(range(4,45,10),repeat=2))
DIST = np.count_nonzero(TRUTH[:,None]!=TRUTH[None,:],axis=2)


def draw(seed,i,weights,div,size=N[-1]):
    uniforms = np.random.default_rng([seed,i]).random((size,4))
    w = np.tile(weights,(size,1))
    columns = []
    for u in uniforms.T:
        cdf = np.cumsum(w/w.sum(1,keepdims=True),axis=1)
        ids = (cdf<=u[:,None]).sum(1)
        columns.append(ids)
        if div:
            distances = DIST[ids]
            w *= np.where(distances<8,distances,15-distances)
    return np.stack(columns,axis=1)


def verify_arms(seed,raw,ratio,counts):
    prior,p,bins = context(FIRST)
    report = {}
    for arm in ARMS:
        weights = p*(1-p) if arm.startswith('balance') else ratio[bins]
        sizes = counts[arm]
        if not sizes:
            continue
        bags = np.stack([draw(seed,i,row,arm.endswith('_div'),max(sizes)) for i,row in enumerate(weights)])
        for n in sizes:
            name = f'{arm}_{n}'
            rec = raw['arms'][name]
            (first,second),masks = rec['policy']
            assert first==[FIRST] and len(second)==16 and len(masks)==256
            for i,row in enumerate(second):
                mass = (L[:,code(bags[i,:n])]*prior[i]).sum(-1)
                j = mass.max(-1).sum(0).argmax()
                assert j==rec['indices'][i] and row==bags[i,j].tolist()
                for h,v in enumerate(mass[:,j]):
                    assert masks[16*i+h]==sum(1<<k for k,x in enumerate(v) if x==max(v))
            nodes = [v for i,v in enumerate(FIRST) for _ in range(2**i)]
            nodes.extend(s[i] for i in range(4) for s in second for _ in range(2**i))
            poly = coefficients(nodes,masks)
            scores = [accuracy(poly,m,a) for m,a in GRID]
            repeats = sum(DIST[row[i],row[j]] in (0,15) for row in second
                          for i,j in combinations(range(4),2))
            t = np.array(rec['times']).sum(1)
            assert t.shape==(3,) and t.min()>0
            report[name] = dict(grid=list(map(float,scores)),mean=str(sum(scores)/len(scores)),
                                redundant=int(repeats),ns=[int(min(t)),int(np.median(t)),int(max(t))])
    return report


def audit(seed,root):
    raw = json.loads((root/f'{seed}.json').read_text())
    training = json.loads(Path(f'results/r737/{seed-200}.json').read_text())['training']
    assert raw['training_ns']==training['ns']
    ratio = verify_training(seed-200,training)
    report = verify_arms(seed,raw,ratio,{a:N for a in ARMS})
    menu = {}
    for reuse in (1,100,1000):
        choices = []
        for arm in ARMS:
            cost = training['ns'] if arm.startswith('learned') else 0
            pick = max((n for n in N if report[f'{arm}_{n}']['ns'][1]*reuse+cost<=7650746*reuse),default=0)
            choices.append(pick)
        menu[str(reuse)] = choices
    return dict(arms=report,menu=menu)


def check(root):
    records = [audit(seed,root) for seed in range(73901,73906)]
    for name in records[0]['arms']:
        rows = [r['arms'][name] for r in records]
        print(name,round(np.mean([float(Fraction(x['mean'])) for x in rows])*100,3),
              sum(x['redundant'] for x in rows),np.median([x['ns'][1] for x in rows]))
    tests = []
    for i,j,t in ((2,0,1),(3,1,1),(3,2,2)):
        def value(r,k):
            return Fraction(r['arms'][ARMS[k]+'_1']['mean'])
        gains = [value(r,i)-value(r,j) for r in records]
        count = sum(g>=Fraction(1,100*t) for g in gains)
        tests.append(dict(gains=list(map(float,gains)),
                          status='PASS' if count==5 else 'FAIL' if not count else 'UNCERTAIN'))
    print(tests,[r['menu'] for r in records])
    save(root/'report.json',dict(records=records,tests=tests))


if __name__=='__main__':
    check(Path(sys.argv[1]))
