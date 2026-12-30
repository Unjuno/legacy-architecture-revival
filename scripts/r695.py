"""Separate firing frequency from evidence for candidate agreement."""
import json
from pathlib import Path
import random
import sys
from r694 import train,rank,PAIRS,observations,features,make_pipeline,StandardScaler,LogisticRegression,save


def diagnose(seed):
    data = json.loads(Path(f'results/r694/{seed}.json').read_text())
    original,_ = train(seed)
    rng = random.Random(seed)
    x,y = [],[]
    for i,(a,b) in enumerate(PAIRS):
        if a!=b:
            for _ in range(100):
                cells = features(observations(rng,i))
                x.extend([[c[0]+c[3]] for c in cells])
                y.extend(j==i for j in range(15))
    model = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)).fit(x,y)
    slope = float(model[-1].coef_[0,0]/model[0].scale_[0])
    tp,fp,fn,tn = data['coef']
    match = (tp-fp-fn+tn)/2
    fire = fp-tn+match
    observed = fn-tn+match
    rng = random.Random(seed+100)
    rows = []
    for target,obs,arms,_ in data['tasks']:
        assert observations(rng,target)==obs
        priority = rng.sample(range(15),15)
        rng.sample(['learned','match','random'],3)
        cells = features(obs)
        scores = [sum(v*w for v,w in zip(c,data['coef'])) for c in cells]
        adjusted = []
        for c,s in zip(cells,scores):
            assert abs(s-(8*(tn-match)+match*(c[0]+c[3])+fire*sum(c[:2])+observed*(c[0]+c[2])))<1e-8
            adjusted.append(round(s-fire*sum(c[:2]),10))
        ordered = sorted(priority,key=lambda i:-adjusted[i])
        one = sorted(priority,key=lambda i:-slope*(cells[i][0]+cells[i][3]))
        assert rank("learned",obs,priority,original)[:4]==arms["learned"][0]
        assert [sum(cells[j][::3]) for j in arms["learned"][0]]==[sum(cells[j][::3]) for j in one[:4]]
        assert all(abs(scores[i]-s)<1e-8 for i,s in zip(arms['learned'][0],sorted(scores,reverse=True)))
        rows.append([one[:4]==arms['match'][0],ordered[:4]==arms['match'][0],
                     target in ordered[:2],target in arms['learned'][0][:2]])
    return dict(seed=seed,slope=slope,match=match,fire=fire,rows=rows)


if __name__=='__main__':
    runs = [diagnose(s) for s in range(69401,69406)]
    passed = all(r['slope']>0 and all(v[0] for v in r['rows']) for r in runs)
    save(Path(sys.argv[1]),dict(runs=runs,status='PASS' if passed else 'FAIL'))
    for r in runs:
        print(r['slope'],r['match'],r['fire'],list(map(sum,zip(*r['rows']))))
