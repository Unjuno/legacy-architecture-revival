"""Ablate auxiliary query presence and answer alignment."""
import ctypes as ct
from pathlib import Path
import random
import sys
import numpy as np
from r398 import Encoder,base,main


class Support(Encoder):
    def __call__(self,rows,i,a):
        x = super().__call__(rows,i,'M')
        if a=='M':
            return x
        q,y = rows[i-1 if a=='Z' else i][3].T
        if a in 'PZ':
            x[q] = self.scale
        else:
            signs = 2*y-1
            if a=='T':
                rng = random.Random(rows[i][0]+399000000)
                for start,end in ((0,24),(24,36),(36,42),(42,48)):
                    signs[start:end] = rng.sample(signs[start:end].tolist(),end-start)
            x[q] = signs*self.scale
        return x


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    encoder = Support()
    main(Path(sys.argv[1]),arms='MEPTZ',encoder=encoder,prepare=encoder.fit)
