"""Finite safety check for repeated triples under noiseless support."""
from itertools import combinations,product
import json
import sys


def census(monotone):
    counts = dict(total=0,fix=0,harm=0,witness=None)
    for truth in range(1,7):
        for probes in combinations(range(1,6),3):
            valid = [k for k in range(1,7) if all((d>=k)==(d>=truth) for d in probes)]
            for row in product((0,1),repeat=5):
                if monotone and tuple(sorted(row))!=row:
                    continue
                first = (row+(1,)).index(1)+1
                clip = min(valid,key=lambda k:abs(k-first))
                for degree,cross in product(range(12),(False,True)):
                    counts['total'] += 1
                    gold = cross or degree>=truth
                    before = cross or bool(((0,)+row+(1,)*6)[degree])
                    after = cross or degree>=clip
                    if before!=after:
                        counts['fix' if gold==after else 'harm'] += 1
                        if gold!=after and counts['witness'] is None:
                            counts['witness'] = dict(truth=truth,probes=probes,row=row,
                                                     degree=degree,cross=cross,clip=clip)
    counts['status'] = 'FAIL' if counts['harm'] else 'PASS'
    return counts


if __name__=='__main__':
    with open(sys.argv[1],'x') as f:
        json.dump(dict(monotone=census(True),general=census(False)),f,indent=2)
