"""Apply the R640 gates without dropping unknown predicates from the reference."""
import sys
from pathlib import Path
import numpy as np
from check_r640 import check,read,publish


def audit(source,ref,root):
    info = read(source/'targets.json')
    report = read(ref/'report.json')['report']

    def matrix(rows):
        y = np.zeros((768,190+report['unknown']),dtype=int)
        for i,row in enumerate(rows):
            y[i,row] = 1
        return y

    info['truth'] = matrix(report['gold'])
    arms = ('fusion','sparse')
    data = {arm:dict(pred=matrix(report[arm]['learned']['ids'])) for arm in arms}
    return check(info,data,root,arms)


if __name__=='__main__':
    source,ref,root = map(Path,sys.argv[1:])
    publish(root/'report.json',audit(source,ref,root))
