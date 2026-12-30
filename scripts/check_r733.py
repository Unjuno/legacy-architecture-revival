"""Independently score complete batches via four-bit truth signatures."""
from itertools import product
from r733 import ARMS, FIRST, RATES, np, batches, sys, Path, save
from check_r729 import TRUTH
from r730 import json, coefficients, accuracy, Fraction

GRID = list(product(range(7,48,10),repeat=2))
BITS = np.array(list(product((0,1),repeat=4)))
M,A = np.rint(20*np.array(RATES)).astype(np.int64).T
P = np.where(BITS[:,:,None],20-M,A)
L = np.where(BITS[:,None,:,None],P,20-P).prod(2)


def check_seed(seed,raw,greedy,arms=ARMS):
    probs = []
    for i in range(16):
        rng = np.random.default_rng([seed,i])
        bags = rng.integers(126,size=(504,4))
        codes = np.array([8,4,2,1])@TRUTH[bags]
        prior = L[i,np.array([8,4,2,1])@TRUTH[FIRST]]
        mass = (L[:,codes]*prior).sum(-1)
        values = mass.max(-1).sum(0)
        probs.append((bags,mass,values))
    rows = []
    for n in arms:
        rec = raw['arms'][str(n)]
        (first,second),masks = rec['policy']
        assert first==[FIRST] and len(second)==16 and len(masks)==256
        if not n:
            assert json.loads(json.dumps(batches(greedy[0],(4,4))))==[first,second]
            assert greedy[1]==masks
        else:
            for i,(bags,mass,values) in enumerate(probs):
                j = values[:n].argmax()
                assert j==rec['indices'][i] and second[i]==bags[j].tolist()
                for h,row in enumerate(mass[:,j]):
                    assert masks[16*i+h]==sum(1<<k for k,v in enumerate(row) if v==max(row))
        nodes = [v for i,v in enumerate(FIRST) for _ in range(2**i)]
        nodes.extend(s[i] for i in range(4) for s in second for _ in range(2**i))
        poly = coefficients(nodes,masks)
        scores = [accuracy(poly,m,a) for m,a in GRID]
        t = np.array(rec['times']).sum(1)
        assert t.shape==(3,) and min(t)>0
        rows.append((sum(scores)/len(scores),dict(grid=list(map(float,scores)),
                     build_ns=[int(min(t)),int(np.median(t)),int(max(t))])))
    return rows


def check(root):
    greedy = json.loads(Path('results/r731/policies.json').read_text())['policies'][1]
    records = [check_seed(s,json.loads((root/f'{s}.json').read_text()),greedy)
               for s in range(73301,73306)]
    means = [[a for a,b in r] for r in records]
    def verdict(i):
        gains = [r[i]-r[0] for r in means]
        return 'PASS' if min(gains)>=Fraction(1,100) else 'FAIL' if max(gains)<Fraction(1,100) else 'UNCERTAIN'
    report = dict(primary=verdict(3),secondary=verdict(2),means=[list(map(float,r)) for r in means],
                  details=[[b for a,b in r] for r in records])
    print(report['primary'],report['secondary'],report['means'])
    print(np.mean(report['means'],0),np.median([[b['build_ns'][1] for a,b in r] for r in records],0))
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
