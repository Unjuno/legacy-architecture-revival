"""Select by time alone, then independently replay every terminal policy."""
from check_r733 import check_seed, Path, np, sys, json, Fraction, save
from r735 import SIZES


def check(root):
    cap = json.loads(Path('results/r734/report.json').read_text())['cap_ns']
    assert cap==7650746
    greedy = json.loads(Path('results/r731/policies.json').read_text())['policies'][1]
    rows = []
    for seed in range(73501,73506):
        raw = json.loads((root/f'{seed}.json').read_text())
        g = np.array(raw['greedy'])
        assert g.shape==(3,2) and raw['payload']==493410
        profile = int(g.sum())
        arms = raw['arms']
        cases = {}
        for reuse in (1,100):
            greedy_ns = float(np.median(g[:,0]/reuse+g[:,1]))
            for method in ('plain','cached'):
                times = []
                for n in SIZES:
                    t = np.array(arms[str(n)][method])
                    assert t.shape==(3,4) and t.min()>0
                    if reuse==1:
                        profile += int(t.sum())
                    cost = t[:,:2].sum(1)/reuse+t[:,2:].sum(1)
                    times.append([float(f(cost)) for f in (min,np.median,max)])
                for label,limit in [('historical',cap),('current',greedy_ns)]:
                    pick = max((n for n,t in zip(SIZES,times) if t[1]<=limit),default=0)
                    cases[f'{label}_{reuse}_{method}'] = dict(limit=limit,n=pick,times=times)
        for rec in arms.values():
            rec['times'] = rec['cached']
        arms['0'] = dict(policy=raw['policy'],times=g.tolist())
        verified = check_seed(seed,raw,greedy,(0,*SIZES))
        quality = {n:r[0] for n,r in zip((0,*SIZES),verified)}
        for case in cases.values():
            n = case['n']
            gain = quality[n]-quality[0]
            case.update(gain=float(gain) if n else None,passes=n>16 and gain>=Fraction(1,100))
        rows.append(dict(seed=seed,profile_ns=profile,cases=cases,
                         quality=[float(q) for q in quality.values()]))
    decisions = {}
    for name in rows[0]['cases']:
        cases = [row['cases'][name] for row in rows]
        count = sum(c['passes'] for c in cases)
        decisions[name] = 'PASS' if count==5 else 'FAIL' if count==0 else 'UNCERTAIN'
        print(name,decisions[name],[(c['n'],round(100*c['gain'],3) if c['n'] else None) for c in cases])
    print('profile ns',sum(row['profile_ns'] for row in rows))
    save(root/'report.json',dict(rows=rows,status=decisions))


if __name__=='__main__':
    check(Path(sys.argv[1]))
