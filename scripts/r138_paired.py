"""Post hoc paired stopping counterfactuals on archived fixed-policy traces."""
import json
import sys
from pathlib import Path

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def stops(trace, positive, full):
    # Keep one bit per candidate at its current number of wrong answers.
    levels = [full]
    result = {}
    for n,(q,y) in enumerate(trace,1):
        wrong = positive[q] if not y else full ^ positive[q]
        levels = [(v & ~wrong) | (prev & wrong)
                  for v,prev in zip(levels+[0],[0]+levels)]
        if n < 24:
            continue
        best = next(i for i,v in enumerate(levels) if v)
        bits = levels[best]
        pick = (bits & -bits).bit_length()-1
        second = best if bits & (bits-1) else next(
            i for i in range(best+1,len(levels)) if levels[i])
        for gap in (3,4):
            if second-best >= gap or n==48:
                result.setdefault(gap,(n,pick))
        if len(result)==2:
            return result
    raise ValueError('short trace')


def main():
    _,_,_,positive,full = m.outcome_table(m.build_catalog())
    report = {}
    for cycle in (137,138):
        for seed in range(cycle*100+1,cycle*100+4):
            rows = list(map(json.loads,Path(f'results/r{cycle}/{seed}.jsonl').read_text().splitlines()))
            assert len(rows)==512
            gains,losses,changes = [],[],[]
            extra = 0
            for r in rows:
                z = stops(r['48']['trace'],positive,full)
                assert z[cycle-134]==(len(r['gap']['trace']),r['gap']['chosen'])
                (a,x),(b,y) = z[3],z[4]
                assert a<=b
                extra += b-a
                if x!=y:
                    changes.append([r['key'],a,x,b,y])
                    if y==r['target']:
                        gains.append(r['key'])
                    if x==r['target']:
                        losses.append(r['key'])
            report[seed] = dict(extra_calls=extra,gains=gains,losses=losses,changes=changes)
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
