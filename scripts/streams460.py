"""Four successive independent R440 streams for each R460 fit."""
import numpy as np
from r440 import inputs


def retained_inputs(seed):
    assert 46001<=seed<=46024
    first = 46051+4*(seed-46001)
    return tuple(np.concatenate(parts) for parts in zip(*(inputs(first+i) for i in range(4))))
