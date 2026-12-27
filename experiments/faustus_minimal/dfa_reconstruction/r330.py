"""Rank incomplete transition tables by marginal label evidence."""
from pathlib import Path
import sys
import numpy as np
from r329 import endpoints, score, main


def evidence(t,qs,y):
    state = endpoints(t,qs,y)
    reached = (state[:,:,None]==np.arange(5)).transpose(0,2,1)
    pos = reached@y
    neg = reached@(1-y)
    log_hit,log_miss = np.log(.95),np.log(.05)
    logs = np.logaddexp(pos*log_hit+neg*log_miss,neg*log_hit+pos*log_miss)
    unresolved = (state==5).sum(1)
    loss = (5+unresolved)*np.log(2)-logs.sum(1)
    return np.round(loss,9),None


if __name__=='__main__':
    main(Path(sys.argv[1]),128,dict(C=('C',score),H=('H',score),
                                    B=('C',evidence),G=('H',evidence)))
