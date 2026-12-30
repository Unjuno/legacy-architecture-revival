"""Unrestricted readout with and without observed mismatch penalty."""
from pathlib import Path
import sys
import numpy as np
from r277 import features, main, readout


def decode(e,w,arm):
    if arm not in ('raw','penalty'):
        return readout(e,w,arm)
    z = features(e)@w
    pool = np.frombuffer(bytes.fromhex(e['final']),np.uint8).reshape(16,12)
    dest = z[:50].reshape(10,5)[np.arange(10),pool[:,1:11]]
    signs = 2*((pool[:,11,None]>>np.arange(5))&1)-1
    scores = dest.sum(1)+signs@(z[50:]-.5)
    if arm=='penalty':
        scores -= e['loss']
    return pool[scores.argmax(),1:].tobytes()


if __name__=='__main__':
    assert len(sys.argv)==4 or sys.argv[4:]==['--classical']
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3],seed0=27801,
         prior=('r277',),additional=('raw','penalty'),decoder=decode)
