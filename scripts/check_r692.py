"""Score all 50 paired faults per seed, reusing disjoint proposal strata."""
from pathlib import Path
import sys
import json
from r665 import save


def validate(batch,idx,candidate):
    fired = [labels[idx] for counts,labels in batch if counts[idx]]
    return bool(fired) and all(candidate==labels for labels in fired)


def audit(data):
    rows = {(r['seed'],r['j'],r['kind']):r['batches'] for r in data['rows']}
    assert len(rows)==64 and all(len(v)==16 for v in rows.values())
    classes = data['labels']
    for batches in rows.values():
        for counts,labels in batches:
            assert len(counts)==len(labels)==15
            assert labels==[ls if n else [] for n,ls in zip(counts,classes+[[]]*10)]
    report = {}
    for kind in ('dense','copies'):
        for budget in (1,4,16):
            results = []
            for seed in range(69201,69217):
                calibration = rows[seed,0,kind][:budget]
                accepted = set()
                for counts,labels in calibration:
                    accepted.update(i for i,ls in enumerate(labels) if ls)
                test = rows[seed,1,'copies']+rows[seed,1,'dense']
                totals = [sum(counts[i] for counts,_ in test) for i in range(15)]
                needed = restored = false = naive = 0
                for i,ls in enumerate(classes):
                    for k in range(5,15):
                        good = validate(calibration,i,ls)
                        bad = validate(calibration,k,ls)
                        assert good==(i in accepted) and bad==(k in accepted)
                        needed += totals[i]*len(ls)
                        restored += good*totals[i]*len(ls)
                        false += bad*totals[k]*len(ls)
                        naive += totals[k]*len(ls)
                results.append(dict(seed=seed,covered=sorted(accepted),needed=needed,
                                    restored=restored,false=false,union_false=naive))
            flags = [r['restored']>=.9*r['needed'] and not r['false'] for r in results]
            report[f'{kind}-{budget}'] = dict(results=results,passes=sum(flags),
                 status='PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(json.loads((root/'run.json').read_text()))
    save(root/'report.json',report)
    for k,v in report.items():
        print(k,v['status'],v['passes'],[sum(r[f] for r in v['results'])
              for f in ('needed','restored','false','union_false')])
