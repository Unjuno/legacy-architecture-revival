"""Independent panel, all minima, timed output and timing-account audits."""
import gzip
import json
from pathlib import Path
import random
import sys
from check_r390 import verify
from check_r403 import check
from r403_analysis import report
from test_r310 import run


def rows(path):
    with gzip.open(path) as src:
        yield from map(json.loads,src)


def main(root,folder):
    panel = verify(root,str(folder/'audit.so'),compact=True,panel404=True)
    refs = list(rows(root/'tasks.jsonl.gz'))
    assert len({tuple(r['gold'][0]) for r in refs})==384
    audit = list(check(root,str(folder/'check.so'),refs))
    with (root/'audit.jsonl').open('x') as dst:
        for r in audit:
            print(json.dumps(r),file=dst)
    stats = report(audit)
    stats['panel'] = panel
    costs(root,refs,stats)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(stats,indent=2),file=dst)


def costs(root,refs,stats):
    runs = json.loads((root/'meta.json').read_text())['runs']
    cal = sum(r['cal_ns'] for r in refs)
    base = [cal+sum(r['setup_ns'] for r in runs if r['arm']=='H' and r['rep']==i)
            for i in range(3)]
    arms = ['B','T','R1','R2','R3']
    totals = {a:base.copy() for a in arms+['native']}
    correct = dict.fromkeys(arms,0)
    timings = rows(root/'times.jsonl.gz')
    with (root/'tasks.jsonl').open() as src:
        for r,z in zip(refs,map(json.loads,src),strict=True):
            key = r['key']
            rng = random.Random(key+981000000)
            test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            gold = r['gold'][0]+[r['gold'][1]]
            truth = bytes(run(gold,x) for x in test)
            for h in r['runs']:
                if h['arm']!='H':
                    continue
                i = h['rep']
                totals['native'][i] += h['total']
                seen = set()
                for _ in arms:
                    t = next(timings)
                    a = t['arm']
                    seen.add(a)
                    assert (t['key'],t['rep'],t['q'])==(key,i,z['choices'][a])
                    entry = z['finals'][str(t['q'])]
                    assert t['y']==entry['actual']
                    assert t['model']==entry['cases'][t['y']]['model']
                    table = bytes.fromhex(t['model'])
                    labels = bytes(run(table,x) for x in test)
                    assert t['labels']==labels.hex()
                    if not i:
                        correct[a]+=sum(x==y for x,y in zip(labels,truth,strict=True))
                    assert t['total']==t['select']+t['build']+t['execute']
                    totals[a][i]+=h['retrieval']+h['selection']+t['total']
                assert seen==set(arms)
    assert next(timings,None) is None
    stats.update(cal_ns=cal,correct=correct,total_ns=totals)
    stats['median_ms_per_task'] = {
        a:{wait:sorted(v)[1]/384e6+wait*(3 if a in ('B','native') else 4)
           for wait in (0,3,30)} for a,v in totals.items()}


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
