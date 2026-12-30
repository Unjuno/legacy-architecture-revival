"""Adapt collision rankings using unlabeled task bags."""
from math import log
import random
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.neural_network import MLPRegressor
from r696 import PAIRS,compile_rule,facts,features,likelihood,noisy,make_pipeline,StandardScaler,save

SELF = [i for i,(a,b) in enumerate(PAIRS) if a==b]
OTHER = sorted(set(range(15))-set(SELF))
NODES,WEIGHTS = np.polynomial.legendre.leggauss(20)
NODES = (1+NODES)/2
PROGRAMS = list(map(compile_rule,range(15)))
GRID = (.05,.25,.50,.75,.95)


def task(rng,p):
    key = rng.choice(SELF if rng.random()<p else OTHER)
    bags = {}
    while len(bags)<8:
        bag = tuple(sorted(rng.choices(range(5),k=rng.randint(3,6))))
        if bag not in bags:
            bags[bag] = (bag,bool(PROGRAMS[key](facts(bag))),rng.random())
    return key,list(bags.values()),rng.sample(range(15),15)


def scores(rows,rates):
    return np.array(features(noisy(rows,rates)))@likelihood(*rates)


def ratios(batch,rates):
    values = np.exp([scores(rows,rates) for _,rows,_ in batch])
    return np.sort(np.log(values[:,SELF].mean(1)/values[:,OTHER].mean(1)))


def posterior(x):
    mass = WEIGHTS*np.prod(1+np.expm1(x[:,None])*NODES,axis=0)
    return float(mass@NODES/mass.sum())


def train(seed):
    rng = random.Random(seed)
    start = now()
    x,y = [],[]
    for _ in range(600):
        p = rng.random()
        x.append(ratios([task(rng,p) for _ in range(32)],(.2,.2)))
        y.append(p)
    mid = now()
    net = make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(16,),random_state=seed,
                                                       max_iter=200)).fit(x,y)
    return net,[mid-start,now()-mid]


def evaluate(net,cal,test,p,rates):
    start = now()
    x = ratios(cal,rates)
    mid = now()
    prior = posterior(x)
    end = now()
    neural = float(net.predict(x[None])[0])
    ns = [mid-start,end-mid,now()-end]
    estimates = [1/3,prior,neural,p]
    estimates = [min(.999,max(.001,v)) for v in estimates]
    result = []
    for key,rows,order in test:
        s = scores(rows,rates)
        winners = []
        for v in estimates:
            delta = log(2*v/(1-v))
            top = sorted(order,key=lambda i:-round(s[i]+delta*(i in SELF),10))[:2]
            pick = top[0] if key==top[0] else top[1]
            compile_rule(pick)
            winners.append(top)
        result.append([key,winners])
    return dict(ns=ns,priors=estimates,x=x.tolist(),test=result)


def run(seed):
    net,cost = train(seed)
    rng = random.Random(seed+1000)
    episodes = []
    for p in GRID:
        for _ in range(30):
            batch = [task(rng,p) for _ in range(52)]
            episodes.append(evaluate(net,batch[:32],batch[32:],p,(.2,.2)))
    return dict(seed=seed,offline=cost,epochs=net[-1].n_iter_,episodes=episodes)


if __name__=='__main__':
    for seed in range(70701,70706):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
