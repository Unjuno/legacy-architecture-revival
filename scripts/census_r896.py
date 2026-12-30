"""Independent version-space check with zero or one misreported probe."""
from itertools import product,combinations
from r896 import json
from experiments.faustus_minimal.partial_repair import consequences


def census(noisy,budget):
    total = fixes = harms = 0
    witness = None
    for k in range(1,7):
        for probes in combinations(range(1,6),3):
            for flip in (None,*probes) if noisy else (None,):
                z = [(1 if (d>=k)^(d==flip) else -1) if d in probes else 0
                     for d in range(1,6)]
                forced = consequences(z,budget)
                possible = [sorted(row) for row in product((0,1),repeat=5)
                            if tuple(sorted(row))==row and
                            sum(row[d-1]!=int(z[d-1]>0) for d in probes)<=budget]
                for j,v in enumerate(forced):
                    votes = {r[j] for r in possible}
                    assert v==(next(iter(votes)) if len(votes)==1 else None)
                for row in product((0,1),repeat=5):
                    fixed = [x if y is None else int(y) for x,y in zip(row,forced)]
                    for d,cross in product(range(12),(False,True)):
                        total += 1
                        before = cross or bool(((0,)+row+(1,)*6)[d])
                        after = cross or bool(([0]+fixed+[1]*6)[d])
                        if before!=after:
                            if after==(d>=k):
                                fixes += 1
                            else:
                                harms += 1
                                if witness is None:
                                    witness = dict(k=k,z=z,flip=flip,row=row,d=d,cross=cross)
    return dict(total=total,fixes=fixes,harms=harms,witness=witness,
                status='FAIL' if harms else 'PASS')


if __name__=='__main__':
    print(json.dumps(dict(clean=census(False,0),robust=census(True,1),
                          mismatch=census(True,0)),indent=2))
