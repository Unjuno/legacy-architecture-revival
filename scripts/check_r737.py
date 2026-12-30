"""Rebuild elite counts via signature likelihoods and audit deployed trees."""
from check_r733 import TRUTH, L, FIRST, np, json, Path, coefficients, accuracy, Fraction, product, save, sys
from r737 import METHODS, N

GRID = list(product(range(6,47,10),repeat=2))


def code(bags):
    return np.array([8,4,2,1])@TRUTH[bags]


def context(first):
    prior = L[:,code(first)]
    mass = prior.sum(2)
    total = mass.sum(1)[:,None]
    positive = mass@TRUTH.T
    bins = TRUTH.sum(1)*10+(positive*10)//total
    return prior,positive/total,bins


def verify_training(seed,training):
    rng = np.random.default_rng(seed+100000)
    all_bins = np.zeros(160,dtype=int)
    elites = all_bins.copy()
    assert len(training['first'])==128
    for first in training['first']:
        while True:
            draw = rng.integers(126,size=4)
            if len(set(code(draw)))<15:
                break
        assert draw.tolist()==first
        prior,_,bins = context(first)
        bags = rng.integers(126,size=(16,64,4))
        for i in range(16):
            mass = (L[:,code(bags[i])]*prior[i]).sum(-1)
            best = mass.max(-1).sum(0).argmax()
            ids = bins[i,bags[i]]
            all_bins += np.bincount(ids.ravel(),minlength=160)
            elites += np.bincount(ids[best],minlength=160)
    assert all_bins.tolist()==training['offered'] and elites.tolist()==training['chosen']
    return (elites+1)/(all_bins+1)


def check_seed(seed,raw):
    ratio = verify_training(seed,raw['training'])
    prior,p,bins = context(FIRST)
    report = {}
    for method in METHODS:
        for n in N:
            name = f'{method}_{n}'
            arm = raw['arms'][name]
            (first,second),masks = arm['policy']
            assert first==[FIRST] and len(second)==16 and len(masks)==256
            for i,row in enumerate(second):
                rng = np.random.default_rng([seed,i])
                if method=='uniform':
                    bags = rng.integers(126,size=(n,4))
                else:
                    weights = p[i]*(1-p[i]) if method=='balance' else ratio[bins[i]]
                    bags = rng.choice(126,size=(n,4),p=weights/weights.sum())
                mass = (L[:,code(bags)]*prior[i]).sum(-1)
                j = mass.max(-1).sum(0).argmax()
                assert j==arm['indices'][i] and row==bags[j].tolist()
                for k,v in enumerate(mass[:,j]):
                    assert masks[16*i+k]==sum(1<<q for q,x in enumerate(v) if x==max(v))
            nodes = [v for i,v in enumerate(FIRST) for _ in range(2**i)]
            nodes.extend(s[i] for i in range(4) for s in second for _ in range(2**i))
            poly = coefficients(nodes,masks)
            scores = [accuracy(poly,m,a) for m,a in GRID]
            t = np.array(arm['times']).sum(1)
            assert t.shape==(3,) and t.min()>0
            report[name] = dict(grid=list(map(float,scores)),mean=str(sum(scores)/len(scores)),
                                ns=[int(min(t)),int(np.median(t)),int(max(t))])
    return report


def check(root):
    records = []
    for seed in range(73701,73706):
        raw = json.loads((root/f'{seed}.json').read_text())
        records.append(dict(training=raw['training']['ns'],arms=check_seed(seed,raw)))
    gains = []
    for r in records:
        scores = [Fraction(r['arms'][m+'_16']['mean']) for m in METHODS]
        gains.append([scores[2]-v for v in scores[:2]])
    count = sum(min(g)>=Fraction(1,200) for g in gains)
    status = 'PASS' if count==5 else 'FAIL' if count==0 else 'UNCERTAIN'
    print(status,np.array(gains,dtype=float),np.mean([r['training'] for r in records]))
    for name in records[0]['arms']:
        rows = [r['arms'][name] for r in records]
        print(name,np.mean([float(Fraction(x['mean'])) for x in rows]),np.median([x['ns'][1] for x in rows]))
    save(root/'report.json',dict(records=records,status=status,gains=[list(map(float,g)) for g in gains]))


if __name__=='__main__':
    check(Path(sys.argv[1]))
