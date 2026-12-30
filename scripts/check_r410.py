"""Validate the fresh panel, all policy outputs and serial cost estimates."""
import json
from pathlib import Path
import random
import sys
from check_r390 import verify
from check_r404 import rows
from check_r409 import audit
from r408_limits import classify
from r409_analysis import report
from test_r310 import run


def check(root,refs):
    with (root/'audit.jsonl').open('x') as out:
        for ref,row in zip(refs,rows(root/'policies.jsonl.gz'),strict=True):
            key = ref['key']
            assert key==row['key'] and len(row['runs'])==12
            subset = dict(key=key,runs=[z[:7] for z in row['runs'] if z[0]!='C'])
            item = audit(ref,subset,dict(key=key,reason=classify(ref)))
            h = next(z for z in ref['runs'] if z['arm']=='H')
            baseline = bytes.fromhex(ref['pool'])[12*h['index']+1:12*h['index']+12]
            rng = random.Random(key+981000000)
            words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = bytes(run(ref['gold'][0]+[ref['gold'][1]],x) for x in words)
            cache = {}
            for a in 'CATR':
                trials = [z for z in row['runs'] if z[0]==a]
                assert [z[1] for z in trials]==[40901,40902,40903]
                item[a+'_total'] = []
                item[a+'_long'] = []
                for _,_,q,y,t,prep,build,labels,execute,total in trials:
                    if a=='C':
                        assert q==y==-1 and t==baseline.hex()
                    assert 0<prep<=build and 0<execute<=total-build
                    if t not in cache:
                        model = bytes.fromhex(t)
                        cache[t] = bytes(run(model,x) for x in words)
                    assert cache[t].hex()==labels
                    item[a+'_total'].append(total)
                    item[a+'_long'].append(sum(i==j for i,j in zip(truth,cache[t])))
            print(json.dumps(item),file=out)
            yield item


def costs(root,refs,data,stats):
    runs = json.loads((root/'meta.json').read_text())['runs']
    initial = sum(r['cal_ns'] for r in refs)
    base = [initial+sum(r['setup_ns'] for r in runs if r['arm']=='H' and r['rep']==i)
            for i in range(3)]
    totals = {a:base.copy() for a in 'HCATR'}
    for ref,row in zip(refs,data,strict=True):
        for h in ref['runs']:
            if h['arm']=='H':
                i = h['rep']
                totals['H'][i]+=h['total']
                for a in 'CATR':
                    totals[a][i]+=h['retrieval']+h['selection']+row[a+'_total'][i]
    stats['total_ns'] = totals
    stats['long_correct'] = {a:[sum(r[a+'_long'][i] for r in data) for i in range(3)] for a in 'CATR'}
    stats['serial_s'] = {}
    delta = stats['expected']['A']-stats['expected']['C']
    for ms in (0,3,30):
        serial = {a:sorted(t)[1]/1e9+ms*(384*3+(stats['asked'] if a in 'ATR' else 0))/1000
                  for a,t in totals.items()}
        if delta>0:
            serial['extra_per_recovery'] = (serial['A']-serial['C'])/delta
        stats['serial_s'][ms] = serial


if __name__=='__main__':
    root = Path(sys.argv[1])
    panel = verify(root,sys.argv[2],compact=True,panel410=True)
    refs = list(rows(root/'tasks.jsonl.gz'))
    assert len({tuple(r['gold'][0]) for r in refs})==384
    data = list(check(root,refs))
    stats = report(data)
    stats['panel'] = panel
    costs(root,refs,data,stats)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(stats,indent=2),file=dst)
