"""Share projections over output permutations, including byte translation."""
from pathlib import Path
import sys
from r619 import run, Sparse, Persistent

seeds = range(62001,62013)


class Canonical(Sparse):
    def __init__(self,lemmas,graph):
        super().__init__(lemmas,graph)
        self.decoders = {}

    def update(self,targets,patch):
        if len(set(targets))!=5:
            raise ValueError('expected five distinct targets')
        ordered = sorted(targets)
        super().update(ordered,patch)
        order = tuple(ordered.index(w) for w in targets)
        if order not in self.decoders:
            self.decoders[order] = bytes(sum(16>>i for i,j in enumerate(order) if b&(16>>j))
                                         for b in range(32))+bytes(224)
        self.decoder = self.decoders[order]

    def decode(self,answers):
        return answers.translate(self.decoder)

    def clear_targets(self):
        super().clear_targets()
        self.decoder = None
        self.decoders.clear()


engines = dict(cached=Persistent,sparse=Sparse,canonical=Canonical)

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),seeds,['churn'],engines)
