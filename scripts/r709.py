"""Marginalize episode noise before selecting one executable rule."""
import random
import sys
from pathlib import Path
import numpy as np
from r707 import GRID, SELF, OTHER, task, noisy, features, likelihood, save, NODES, WEIGHTS, compile_rule

RATES = ((.2,.2),(.05,.05),(.4,.4),(.05,.4),(.4,.05))
LOG = np.array([likelihood(*r) for r in RATES]).T


def predict(obs, actual):
    values = np.exp(np.array([features(x) for x in obs]) @ LOG)
    a = values[:32, SELF].mean(1)
    b = values[:32, OTHER].mean(1)
    mass = WEIGHTS * np.prod(b[...,None] + (a-b)[...,None]*NODES, axis=0)
    weights = mass.sum(1)
    p = (mass @ NODES)/weights
    raw = values[32:]
    adjusted = raw.copy()
    adjusted[:, SELF] *= p/5
    adjusted[:, OTHER] *= (1-p)/10
    return weights/weights.sum(), [raw[:,:,0], adjusted[:,:,0],
                                    adjusted @ (weights/weights.sum()), adjusted[:,:,actual]]


def run(seed):
    rng = random.Random(seed)
    for p in GRID:
        for j, rates in enumerate(RATES):
            for _ in range(10):
                batch = [task(rng,p) for _ in range(52)]
                weights, arms = predict([noisy(rows,rates) for _,rows,_ in batch],j)
                rankings = np.round(np.log(arms),10)
                outputs = []
                for t,(key,_,order) in enumerate(batch[32:]):
                    tops = [sorted(order,key=lambda i:-row[i])[:2] for row in rankings[:,t]]
                    for top in tops:
                        compile_rule(top[0])
                    outputs.append([key,tops])
                yield [weights.tolist(),outputs]


if __name__ == '__main__':
    for seed in range(70901,70906):
        save(Path(sys.argv[1])/f'{seed}.json',list(run(seed)))
