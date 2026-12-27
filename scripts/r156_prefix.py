"""Post hoc prefix ambiguity and final transfer on archived R156 draws."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
_,_,_,pos,full = m.outcome_table(cat)


def prefix(trace,target):
    clean = full
    levels = [full]
    for q,y in trace[:12]:
        bits = pos[q]
        clean &= bits if (bits>>target)&1 else full^bits
        diff = bits if not y else full^bits
        levels = [(here & ~diff)|(prior & diff)
                  for here,prior in zip(levels+[0],[0]+levels)]
    best = next(filter(bool,levels))
    assert (clean>>target)&1
    return [clean.bit_count(),best.bit_count(),(best>>target)&1,
            int((best & -best).bit_length()-1==target)]


report = {}
for seed in range(15601,15604):
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==512
    block = report[seed] = {}
    for arm in ('continue','selected','uniform','length'):
        clean,ties,in_set,correct = np.array([prefix(r[arm]['trace'],r['target']) for r in rows]).T
        final = np.array([r[arm]['exact'] for r in rows],dtype=int)
        block[arm] = dict(clean_median=float(np.median(clean)),clean_mean=float(clean.mean()),
                          noisy_median=float(np.median(ties)),in_set=int(in_set.sum()),
                          prefix_exact=int(correct.sum()),final_exact=int(final.sum()),
                          rescued=int(sum((1-correct)*final)),lost=int(sum(correct*(1-final))))
print(json.dumps(report,indent=2))
