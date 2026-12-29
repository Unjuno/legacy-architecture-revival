"""Independent scalar first-consistent rule audit and amortization."""
import json
from pathlib import Path
from statistics import median
import sys
from r677 import tasks
from r665 import save


def audit(root):
    report = {}
    for d in (10,12,14,16):
        bank = [i for i in range(1<<d) if i.bit_count()==5]
        result = {}
        for seed in range(67701,67704):
            examples = list(tasks(d,seed))
            ref = [next(m for m in bank if all(((x&m).bit_count()>2)==t
                    for x,t in zip(ids,y))) for _,ids,y in examples]
            result[str(seed)] = dict(exact=sum(m==p for (m,_,_),p in zip(examples,ref)))
            for arm in ['scan','packed','lazy','factored']:
                r = json.loads((root/f'{d}-{arm}-{seed}.json').read_text())
                assert (r['d'],r['method'],r['seed'])==(d,arm,seed)
                picks,t = zip(*r['rows'])
                assert list(picks)==ref and min(t)>0
                result[str(seed)][arm] = dict(ns=[min(t),median(t),max(t)],peak=r['peak'],
                    logical=r['logical'],cold=r['cold'],
                    projected={str(n):median(t)+r['cold']/n for n in (1,100,10000)})
        report[str(d)] = result
        for arm in ['scan','packed','lazy','factored']:
            rows = [r[arm] for r in result.values()]
            print(d,arm,rows[0]['logical'],max(r['peak'] for r in rows),
                  median(r['ns'][1] for r in rows),round(median(r['cold'] for r in rows)/1e6,3),
                  round(median(r['projected']['10000'] for r in rows)))
    runs = list(report['14'].values())
    ratios = [r['scan']['projected']['10000']/r['packed']['projected']['10000'] for r in runs]
    mem = max(r['packed']['peak'] for r in runs)<=max(r['scan']['peak'] for r in runs)
    report['ratios'] = ratios
    report['status'] = 'FAIL' if not mem or max(ratios)<2 else 'PASS' if min(ratios)>=2 else 'UNCERTAIN'
    print(ratios,report['status'])
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    save(root/'report.json',audit(root))
