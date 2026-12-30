"""Paired intervention on repeated probes, holding unaffected draws fixed."""
from check_r739 import GRID, TRUTH, DIST, FIRST, context, code, L, np, Path, sys, json, save
from check_r733 import BITS
from r730 import SCALE

PRIOR,P,BINS = context(FIRST)


def test_mass():
    # Axis order: first answers, key, second truth code, second answers.
    total = np.zeros((16,15,16,16),dtype=np.int64)
    for miss,alarm in GRID:
        p = np.where(BITS,100-miss,alarm)
        likelihood = np.where(BITS[:,None,:],p,100-p).prod(2)
        total += likelihood[:,code(FIRST),None,None]*likelihood.T
    return total


def evaluate(bags,table):
    codes = code(bags)
    scores = (L[:,codes]*PRIOR).sum(3).transpose(1,2,0)
    best = scores==scores.max(1,keepdims=True)
    mass = table[np.arange(16)[:,None],np.arange(15),codes]
    assert np.all(mass.sum((0,2))==len(GRID)*100**8)
    correct = (mass*best).sum(1)
    return sum(int(v)*(SCALE//int(n)) for v,n in zip(correct.flat,best.sum(1).flat))


def run(seed,ratio,table):
    result = []
    for weights in (P*(1-P),ratio[BINS]):
        original = np.stack([np.random.default_rng([seed,i]).choice(126,size=4,p=w/w.sum())
                             for i,w in enumerate(weights)])
        fixed,control = original.copy(),original.copy()
        changes = []
        for i,w in enumerate(weights):
            u = np.random.default_rng([seed,i,1]).random(4)
            for j in range(1,4):
                allowed = (DIST[fixed[i,:j]]!=0).all(0)
                if not allowed[fixed[i,j]]:
                    for branch,prob in ((fixed,w*allowed),(control,w)):
                        cdf = prob.cumsum()
                        branch[i,j] = np.searchsorted(cdf,u[j]*cdf[-1],side='right')
                    changes.append([i,j])
            assert len(set(map(tuple,TRUTH[fixed[i]])))==4
        arms = [original,fixed,control]
        result.append(dict(changes=changes,bags=[a.tolist() for a in arms],
                           totals=[evaluate(a,table) for a in arms]))
    return result


if __name__=='__main__':
    table = test_mass()
    for fit in range(5):
        raw = json.loads(Path(f'results/r737/{73701+fit}.json').read_text())['training']
        ratio = (np.array(raw['chosen'])+1)/(np.array(raw['offered'])+1)
        save(Path(sys.argv[1])/f'{73701+fit}.json',
             [run(74001+40*fit+i,ratio,table) for i in range(40)])
