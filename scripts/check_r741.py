"""Verify signatures first, then compute paired held-out quality and costs."""
from check_r739 import verify_arms, verify_training, Fraction
from r741 import MENU, CAP, ARMS, Path, np, json, sys, save


def check(root):
    picks = json.loads((root/'selection.json').read_text())
    costs,quality,details,profiles = [],[],[],[]
    for i in range(5):
        fit = json.loads(Path(f'results/r737/{73701+i}.json').read_text())['training']
        ratio = verify_training(73701+i,fit)
        raw = json.loads((root/f'{74101+i}.json').read_text())
        assert raw['training_ns']==fit['ns']
        report = verify_arms(74101+i,raw,ratio,{a:MENU for a in ARMS})
        profiles.append(report)
        for reuse in (1,100,1000):
            counts = []
            for arm in ARMS:
                fee = fit['ns'] if arm.startswith('learned') else 0
                counts.append(max((n for n in MENU if
                    report[f'{arm}_{n}']['ns'][1]*reuse+fee<=CAP*reuse),default=0))
            assert counts==picks[str(74101+i)][str(reuse)]
        if not all(counts):
            raise ValueError('UNCERTAIN: missing primary arm')
        for j in range(5):
            seed = 74201+i+5*j
            raw = json.loads((root/f'{seed}.json').read_text())
            assert raw['training_ns']==fit['ns']
            rows = verify_arms(seed,raw,ratio,{a:[n] for a,n in zip(ARMS,counts)})
            details.append(dict(seed=seed,arms=rows))
            quality.append([float(Fraction(r['mean'])) for r in rows.values()])
            costs.append([r['ns'][1]+(fit['ns']/1000 if a.startswith('learned') else 0)
                          for a,r in rows.items()])
    q = np.array(quality).reshape(5,5,4)
    t = np.array(costs).reshape(5,5,4)
    fit_cost = np.median(t,axis=1)
    rng = np.random.default_rng(74199)
    samples = q[np.arange(5)[:,None],rng.integers(5,size=(10000,5,5))].mean((1,2))
    tests = []
    for a,b in ((0,2),(1,3),(1,0)):
        gain = (q[:,:,a]-q[:,:,b]).mean(1)
        feasible = fit_cost[:,[a,b]]<=CAP
        status = ('descriptive' if a==1 and b==0 else
                  'PASS' if min(gain)>=.005 and feasible.all() else
                  'FAIL' if max(gain)<.005 or not feasible.any(0).all() else 'UNCERTAIN')
        tests.append(dict(gains=gain.tolist(),mean=gain.mean(),status=status,
                          interval=np.quantile(samples[:,a]-samples[:,b],[.025,.975]).tolist()))
    summary = dict(tests=tests,quality=q.mean((0,1)).tolist(),median_ns=np.median(t,(0,1)).tolist(),
                   fit_cost=fit_cost.tolist(),overruns=(t>CAP).sum((0,1)).tolist())
    print(summary)
    save(root/'report.json',dict(summary=summary,details=details,profiles=profiles))


if __name__=='__main__':
    check(Path(sys.argv[1]))
