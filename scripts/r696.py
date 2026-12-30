"""Compare compiled linear and fitted channel scores on identical noisy bags."""
from math import log
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
from r694 import (PAIRS, compile_rule, facts, features, make_pipeline,
                  StandardScaler, LogisticRegression, save)

CHANNELS = dict(miss=(.35,.05),alarm=(.05,.35),symmetric=(.1,.1))


def draw(seed,test):
    rng = random.Random(seed+1000*test)
    for i,(a,b) in enumerate(PAIRS):
        if (a==b)!=test:
            continue
        program = compile_rule(i)
        for _ in range(100):
            rows = []
            while len(rows)<8:
                bag = sorted(rng.choices(range(5),k=rng.randint(3,6)))
                if any(bag==v[0] for v in rows):
                    continue
                rows.append((bag,bool(program(facts(bag))),rng.random()))
            yield i,rows,rng.sample(range(15),15)


def noisy(rows,rates):
    return [[bag,int(y^(u<rates[0 if y else 1]))] for bag,y,u in rows]


def likelihood(miss,alarm):
    return list(map(log,[1-miss,miss,alarm,1-alarm]))


def train(tasks,rates):
    start = now()
    x,y = [],[]
    for i,rows,_ in tasks:
        x.extend(features(noisy(rows,rates)))
        y.extend(j==i for j in range(15))
    mid = now()
    model = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)).fit(x,y)
    learned = (model[-1].coef_[0]/model[0].scale_).tolist()
    step = now()
    tp,fp,fn,tn = map(sum,zip(*(c for c,ok in zip(x,y) if ok)))
    estimates = [(fp+1)/(tp+fp+2),(fn+1)/(fn+tn+2)]
    fitted = likelihood(*estimates)
    return dict(learned=learned,fitted=fitted,estimates=estimates,
                ns=[mid-start,step-mid,now()-step])


def study(seed):
    start = now()
    training = list(draw(seed,False))
    synth = now()-start
    fits = {k:train(training,v) for k,v in CHANNELS.items()}
    rng = random.Random(seed+2000)
    probes = list(map(facts,PAIRS))
    data = {}
    for k,rates in CHANNELS.items():
        opposite = dict(miss='alarm',alarm='miss',symmetric='symmetric')[k]
        weights = dict(match=[1,0,0,1],learned=fits[k]['learned'],fitted=fits[k]['fitted'],
                       oracle=likelihood(*rates),shift=fits[opposite]['fitted'])
        results = []
        for target,rows,priority in draw(seed,True):
            obs = noisy(rows,rates)
            arms = {}
            for name in rng.sample(list(weights),len(weights)):
                t = now()
                scores = [round(sum(a*b for a,b in zip(c,weights[name])),10) for c in features(obs)]
                order = sorted(priority,key=lambda i:-scores[i])
                selected = order[0] if order[0]==target else order[1]
                program = compile_rule(selected)
                elapsed = now()-t
                for idx,fn in [(selected,program),(order[0],compile_rule(order[0]))]:
                    assert [j for j,p in enumerate(probes) if fn(p)]==[idx]
                arms[name] = [order[:4],selected,elapsed]
            results.append([target,obs,priority,arms])
        data[k] = results
    return dict(seed=seed,synthesis_ns=synth,fits=fits,data=data)


if __name__=='__main__':
    for s in range(69601,69606):
        save(Path(sys.argv[1])/f'{s}.json',study(s))
