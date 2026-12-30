"""R397 input scaling, learned only from the training split."""
import ctypes as ct
from pathlib import Path
import sys
from time import perf_counter_ns as clock
import numpy as np
from r397 import main,base


class Encoder:
    def fit(self,train,meta):
        tick = clock()
        marginal = np.stack([base.features(t)[0] for t in train])
        assert all(len(set(t[3][:,0]))==48 for t in train)
        self.scale = float(np.sqrt(np.square(marginal).sum()/(48*len(train))))
        meta.update(scale=self.scale,scale_ns=clock()-tick)

    def __call__(self,rows,i,a):
        x = np.zeros(575)
        if a!='M':
            q,y = rows[i-1 if a in 'UV' else i][3].T
            x[q] = (2*y-1)*(self.scale if a in 'EU' else 1.)
        x[511:520] = rows[i][4]/5000.
        x[520:] = base.features(rows[i])[0]
        return x


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    encoder = Encoder()
    main(Path(sys.argv[1]),arms='MJEUV',encoder=encoder,prepare=encoder.fit)
