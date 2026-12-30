import numpy as np


def probability(scores):
    threshold = np.partition(scores,-32,axis=-1)[...,-32,None]
    better = scores>threshold
    equal = scores==threshold
    fraction = (32-better.sum(-1,keepdims=True))/equal.sum(-1,keepdims=True)
    weights = better+fraction*equal
    assert np.allclose(weights.sum(-1),32)
    return weights
