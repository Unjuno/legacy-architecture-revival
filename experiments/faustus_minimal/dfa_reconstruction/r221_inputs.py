"""Screen fresh tables before timing."""
from pathlib import Path
import sys
from acquisition import acquire


def retain(rec,pool,trace):
    n = int((pool[:,0]==pool[0,0]).sum())
    rec['ties'] = n
    if n==4:
        rec['tables'] = pool[:4,1:].tolist()


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],22101,40,
            [i for i in range(189,220) if i!=199],None,initial_policy=retain)
