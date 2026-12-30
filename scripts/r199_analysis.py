"""Full scalar reference and paired bootstrap for frozen R198 deployment."""
import json
import random
import sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
source = Path('results/r198')
arms = 'DTCdtc'


def labels(table, words):
    result = []
    for word in words:
        h = 0
        for bit in word:
            h = table[2*h+bit]
        result.append((table[10] >> h) & 1)
    return np.array(result)


def replay(task, model, run):
    key = task['key']
    assert key == model['key'] == run['key']
    seen = set()
    for offset, count in [(4,256),(5,64),(6,64)]:
        rng = random.Random(key+offset*100000000)
        raw = bytes(rng.choices([0,1], k=70*count))
        words = [raw[j:j+70] for j in range(0,len(raw),70)]
        assert len(set(words)) == count and not seen.intersection(words)
        seen.update(words)
    order = rng.sample(arms,6)
    assert [k for k,_ in run['samples']] == sum((order[j:]+order[:j] for j in range(6)),[])
    t,a = task['gold']
    gold = labels(t+[a],words)
    bank = bytes.fromhex(model['bank'])
    votes = [labels(bank[j:j+11],words) for j in range(2,2+19*bank[0],19)]
    weights = [int.from_bytes(bank[j:j+8],'little') for j in range(13,13+19*bank[0],19)]
    yes = np.array(weights)@votes
    teacher = np.where(2*yes==sum(weights),votes[0],2*yes>sum(weights))
    expected = dict(T=teacher,D=labels(model['model'],words),C=labels(model['compiled'],words))
    row = dict(key=key)
    for k in arms:
        pred = expected[k.upper()]
        assert pred.tolist() == run['outputs'][k]
        times = [ns/16 for name,ns in run['samples'] if name==k]
        assert len(times)==6 and min(times)>0
        row[k] = [float(np.mean(pred==gold)),float(np.mean(times))]
    return row


def decision(flags):
    array = np.array(flags)
    if (array==1).all():
        return 'PASS'
    if (array==-1).all(axis=0).any():
        return 'FAIL'
    return 'UNCERTAIN'


tasks, models = [list(map(json.loads,(source/name).open())) for name in ('tasks.jsonl','acquired.jsonl')]
assert len(tasks)==len(models)==768
report, scores, speed, transfer = {}, [], [], []
for block in range(3):
    seed = 19801+block
    runs = list(map(json.loads,(root/f'{seed}.jsonl').open()))
    peaks = json.loads((root/f'{seed}.peak').read_text())
    assert len(runs)==256
    rows = []
    for i,run in enumerate(runs):
        assert run['key']==seed*1000+i
        j = block*256+i
        rows.append(replay(tasks[j],models[j],run))
    scores.extend(rows)
    b = report[seed] = {}
    acc, time = {}, {}
    for k in arms:
        acc[k], time[k] = np.array([r[k] for r in rows]).T
        mem = [v for arm,v in peaks if arm==k]
        assert len(mem)==3 and min(mem)>0
        b[k] = dict(accuracy=acc[k].mean(), mean_us=time[k].mean()/1000,
                    range_us=(np.quantile(time[k],[0,.5,1])/1000).tolist(),
                    peak_KiB=np.median(mem), payload=306 if k.upper()=='T' else 11)
    ix = np.random.default_rng(seed+100).integers(256,size=(10000,256))
    speed.append([])
    transfer.append([])
    for pair in ('cC','tT','dD','ct'):
        x,y = map(time.get,pair)
        q = .00625 if pair=='ct' else .0125
        lo,hi = np.quantile(x[ix].sum(1)/y[ix].sum(1),[q,1-q])
        b[pair] = [x.mean()/y.mean(),lo,hi]
        if pair!='dD':
            cut,flags = (.5,transfer) if pair=='ct' else (.8,speed)
            flags[-1].append(1 if lo<hi<=cut else -1 if lo>cut else 0)
    for key,x,cut in [('quality',acc['t'],.95),('gain',acc['t']-acc['d'],0),
                      ('loss',acc['c']-acc['t'],-.01)]:
        lo,hi = np.quantile(x[ix].mean(1),[.00625,.99375])
        b[key] = [x.mean(),lo,hi]
        passed = lo>cut if key=='gain' else lo>=cut
        failed = hi<=cut if key=='gain' else hi<cut
        transfer[-1].append(1 if passed and hi>lo else -1 if failed else 0)
    for field in ('peak_KiB','payload'):
        transfer[-1].append(1 if b['c'][field]<=b['t'][field] else -1)
subgroups = {}
dominant = [bool(bytes.fromhex(r['bank'])[1]) for r in models]
for flag,name in [(True,'dominant'),(False,'ambiguous')]:
    group = [r for r,f in zip(scores,dominant) if f==flag]
    subgroups[name] = dict(tasks=len(group), mean_us={
        k: np.mean([r[k][1] for r in group])/1000 for k in arms})
report.update(speed=decision(speed),H2=decision(transfer),speed_flags=speed,H2_flags=transfer)
with (root/'scores.jsonl').open('x') as f:
    for r in scores:
        print(json.dumps(r),file=f)
with (root/'audit.json').open('x') as f:
    json.dump(report,f,indent=2)
with (root/'subgroups.json').open('x') as f:
    json.dump(subgroups,f,indent=2)
