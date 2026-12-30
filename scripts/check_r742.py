"""Audit all leaf masks, choices, and paired median overruns."""
from r742 import select, ARMS, CAP, json, sys, Path, save
from check_r739 import np, verify_arms, Fraction


def check(root):
    choices = json.loads((root/'selection.json').read_text())
    assert choices==select()
    values,details = [],[]
    for seed in range(74301,74351):
        i = (seed-74301)%5
        train = json.loads(Path(f'results/r737/{73701+i}.json').read_text())['training']
        ratio = (np.array(train['chosen'])+1)/(np.array(train['offered'])+1)
        raw = json.loads((root/f'{seed}.json').read_text())
        assert raw['training_ns']==train['ns']
        counts = {a:sorted(set(choices[i].get(a,[]))-{0}) for a in ARMS}
        report = verify_arms(seed,raw,ratio,counts)
        details.append(report)
        for j,arm in enumerate(ARMS[:2]):
            for n in choices[i][arm]:
                if not n:
                    values.append([np.nan,np.nan])
                    continue
                rec = report[f'{arm}_{n}']
                values.append([float(Fraction(rec['mean'])),rec['ns'][1]+j*train['ns']/1000])
    data = np.array(values).reshape(10,5,2,2,2)
    summary = {}
    for j,arm in enumerate(ARMS[:2]):
        q,t = data[:,:,j].transpose(3,0,1,2)
        if not np.isfinite(q).all():
            summary[arm] = dict(status='UNCERTAIN')
            continue
        delta = q[:,:,0]-q[:,:,1]
        over = t>CAP
        change = over[:,:,0].astype(int)-over[:,:,1]
        status = 'PASS' if over[:,:,0].sum()<=5 and delta.mean()>=-.005 else 'FAIL'
        summary[arm] = dict(status=status,mean=q.mean((0,1)).tolist(),
                            median_ns=np.median(t,(0,1)).tolist(),
                            over=over.sum((0,1)).tolist(),per_fit=over.sum(0).tolist(),
                            flips=[int((change==i).sum()) for i in (-1,1,0)],
                            delta=delta.mean(),fit_delta=delta.mean(0).tolist())
    print(summary)
    save(root/'report.json',dict(summary=summary,details=details))


if __name__=='__main__':
    check(Path(sys.argv[1]))
