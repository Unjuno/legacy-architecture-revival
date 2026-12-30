"""Verify triple membership by counts and likelihoods by eight-bit paths."""
from collections import Counter
from fractions import Fraction
from check_r740 import probabilities, GRID
from check_r733 import L
from r743 import BAGS, FIRST, KEYS, N, METHODS, np, Path, sys, json, save, compile_triple
from r735 import run as pair_run

T = np.array([[Counter(k)<=Counter(bag) for k in KEYS] for bag in BAGS])
BITS = np.array([8,4,2,1])


def evaluate(first,second,masks,train,test):
    sig = (16*(BITS@T[first])+np.repeat(BITS@T[second],16,axis=0))
    ix = np.arange(256)[:,None],sig
    values = train[ix]
    best = values==values.max(1,keepdims=True)
    assert (best@(1<<np.arange(35))).tolist()==masks
    assert np.all(test[ix].sum(0)==len(GRID)*100**8)
    numerator = (test[ix]*best).sum(1)
    ties = best.sum(1)
    expected = sum(Fraction(int(v),int(n)) for v,n in zip(numerator,ties))/(35*len(GRID)*100**8)
    clean = sig==np.arange(256)[:,None]
    assert np.all(clean.sum(0)==1)
    clean_score = sum(Fraction(int(v),int(n)) for v,n in zip((clean*best).sum(1),ties))/35
    return expected,clean_score,int(clean.any(1).sum())


def check(root):
    train,test = probabilities()
    assert len(KEYS)==35 and len(set(KEYS))==35
    for i,k in enumerate(KEYS):
        assert [b for b in KEYS if compile_triple(i)(b)]==[k]
    # Replay the previous pair implementation on one archived stream.
    pair = pair_run(73501)
    ref = json.loads(Path('results/r735/73501.json').read_text())
    assert all(json.loads(json.dumps(r['policy']))==ref['arms'][n]['policy'] for n,r in pair['arms'].items())
    prior = L[:,BITS@T[FIRST]]
    mass = prior.sum(2)
    total = mass.sum(1)[:,None]
    fired = mass@T.T
    p = fired/total
    bins = 10*T.sum(1)+10*fired//total
    records,gains = [],[]
    for seed in range(74351,74356):
        raw = json.loads((root/f'{seed}.json').read_text())
        training = json.loads(Path(f'results/r737/{seed-650}.json').read_text())['training']
        offered = np.array(training['offered'])
        assert raw['unsupported']==int((offered[bins]==0).sum())
        ratio = (np.array(training['chosen'])+1)/(offered+1)
        arms = {}
        for method in METHODS:
            proposals = []
            for i in range(16):
                rng = np.random.default_rng([seed,i])
                if method=='uniform':
                    bags = rng.integers(126,size=(236,4))
                else:
                    weights = p[i]*(1-p[i]) if method=='balance' else ratio[bins[i]]
                    bags = rng.choice(126,size=(236,4),p=weights/weights.sum())
                scores = (L[:,BITS@T[bags]]*prior[i]).sum(-1).max(-1).sum(0)
                proposals.append((bags,scores))
            for n in N:
                name = f'{method}_{n}'
                rec = raw['arms'][name]
                (first,second),masks = rec['policy']
                assert first==[FIRST] and len(second)==16
                for i,(bags,scores) in enumerate(proposals):
                    idx = scores[:n].argmax()
                    assert idx==rec['indices'][i] and bags[idx].tolist()==second[i]
                quality,clean,capacity = evaluate(FIRST,second,masks,train,test)
                times = np.array(rec['times']).sum(1)
                assert times.shape==(3,) and min(times)>0
                arms[name] = dict(quality=str(quality),clean=str(clean),capacity=capacity,
                                  ns=[int(min(times)),int(np.median(times)),int(max(times))])
        gains.append(Fraction(arms['learned_16']['quality'])-Fraction(arms['balance_16']['quality']))
        records.append(dict(arms=arms,unsupported=raw['unsupported'],training=raw['training_ns']))
    status = 'PASS' if min(gains)>=Fraction(1,200) else 'FAIL' if max(gains)<Fraction(1,200) else 'UNCERTAIN'
    report = dict(records=records,status=status,gains=list(map(float,gains)))
    print(status,report['gains'],Counter(BITS@T[FIRST]),[r['unsupported'] for r in records])
    for name in arms:
        rows = [r['arms'][name] for r in records]
        print(name,*[np.mean([float(Fraction(r[k])) for r in rows]) for k in ('quality','clean','capacity')],
              np.median([r['ns'][1] for r in rows]))
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
