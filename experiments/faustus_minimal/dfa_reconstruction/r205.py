"""Store the two possible outcomes. Only the first is used for allocation."""
import sys
from pathlib import Path
from acquisition import acquire


def record(log,n,pool,key,updated,k):
    if n==48:
        log['loss'] = updated.tolist()
    ids = updated.argsort(kind='stable')[:16]
    log['tied'] = pool[ids[updated[ids]==updated[k]],1:].tolist()


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],20501,56,
            [i for i in range(189,205) if i!=199],record)
