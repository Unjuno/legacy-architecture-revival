"""Exhaust bounded adversarial future disagreement counts."""
from itertools import product
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r301 import certified

checks = 0
for n in range(1,5):
    for loss in product(range(4),repeat=n):
        winner = loss.index(min(loss))
        for remaining in range(1,4):
            safe = True
            strict = True
            for future in product(range(remaining+1),repeat=n):
                final = [a+b for a,b in zip(loss,future)]
                safe &= final.index(min(final))==winner
                strict &= final[winner]==min(final) and final.count(min(final))==1
            assert certified(np.array(loss),remaining,'T')==safe
            assert certified(np.array(loss),remaining,'S')==strict
            checks += 2
print(checks,'bounded certificate checks passed')
