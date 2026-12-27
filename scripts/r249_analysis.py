"""Two independent gate reports from identical timing rotations."""
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r249_deploy import arms, order

root = Path(sys.argv[1])
probes = sys.argv[2:]==['--r268']
replication = sys.argv[2:] in (["--r285"],["--r286"])
width = 768 if replication else 128 if probes else 256
conditional = sys.argv[2:]==['--r265']
matched = sys.argv[2:]==["--r283"]
stopped = replication or sys.argv[2:]==["--r284"] or matched or probes or conditional or sys.argv[2:]==['--r264']
seeds = range(26301,26304) if stopped else range(24901,24904)
if replication:
    seeds = range(38601,38604)
if sys.argv[2:]==["--r286"]:
    seeds = range(38701,38704)
if matched:
    seeds = range(38401,38404)
if sys.argv[2:]==["--r284"]:
    seeds = range(38501,38504)
if conditional:
    seeds = range(26501,26504)
if probes:
    seeds = range(26701,26704)
if sys.argv[2:]==["--r299"]:
    seeds, width, stopped = range(39901,39904), 128, True
if sys.argv[2:]==["--r344"]:
    seeds, stopped = range(44401,44404), True
paired = sys.argv[2:]==['--r250']
if paired:
    arms += 'w'
build_keys = ('shared_ns','J_ns','c_ns','j_ns','w_ns') if paired else (
    'shared_ns','wide_ns','compile_ns','narrow_pack_ns')


comparisons = [('wide',0,'J'),('narrow',2,'j')]
if stopped:
    arms = 'gjdc'
    build_keys = ('build_ns',)
    comparisons = [('narrow',0,'j')]


def read(name):
    with (root/name).open() as f:
        return list(map(json.loads,f))


rows = read('inputs.jsonl')
if probes:
    with open('results/r267/selected.jsonl') as f:
        assert [r['key'] for r in rows]==[json.loads(line)['key'] for line in f]
    assert [r['key']//10000 for r in rows]==[s for s in seeds for _ in range(width)]
elif conditional:
    screen = read('screen.jsonl')
    assert [r['key'] for r in rows]==[x['key'] for x in screen if x['n']]
    assert [r['key']//10000 for r in rows]==[s for s in seeds for _ in range(256)]
    assert all(len(bytes.fromhex(r['model']['j']))>13 for r in rows)
else:
    assert [r['key'] for r in rows]==[s*1000+i for s in seeds for i in range(width)]
timings = []
for run in range(2):
    data = []
    for r,t in zip(rows,read(f'run{run}.jsonl'),strict=True):
        assert r['key']==t['key']
        _,seq = order(r['key'],run,arms)
        assert [a for a,v in t['samples']]==sum([seq[i:]+seq[:i] for i in range(len(arms))],[])
        assert min(v for a,v in t['samples'])>0
        data.append([np.mean([v for a,v in t['samples'] if a==k])/16 for k in arms])
    timings.append(data)
timings = np.array(timings)
times = timings.mean(0)
accuracy = {}
for k in ('Jjdcw' if paired else 'jdc' if stopped else 'Jjdc'):
    accuracy[k] = np.array([sum(x==y for x,y in zip(bytes.fromhex(r['truth']),
                         bytes.fromhex(r['labels'][k]),strict=True))/64 for r in rows])
assert all(len(r['truth'])==128 for r in rows)
report = dict(accuracy={k:v.mean() for k,v in accuracy.items()},
              mean_us=dict(zip(arms,times.mean(0)/1000)),
              exact={k:sum(r[k] for r in rows) for k in ('direct_exact','compiled_exact')},
              build_ms={k:np.mean([r[k] for r in rows])/1e6 for k in build_keys})
for name,first,label in comparisons:
    student = 'w' if paired and name=='narrow' else 'c'
    pos = arms.index(student)
    blocks = []
    sizes = [len(bytes.fromhex(r['model'][label])) for r in rows]
    assert min(sizes)>=13 and all(len(r['model'][student])==22 for r in rows)
    for i,seed in enumerate(seeds):
        s = slice(width*i,width*(i+1))
        peak_id = rows[s.start]['key']//1000
        peaks = sum([json.loads((root/f'{peak_id}.{run}.peak').read_text()) for run in range(2)],[])
        mem = {}
        for a in arms:
            readings = [v for k,v in peaks if k==a]
            assert len(readings)==6 and min(readings)>0
            mem[a] = np.median(readings)
        ix = np.random.default_rng(seed).integers(width,size=(10000,width))
        block = dict(seed=seed,peak_KiB=mem)
        flags = []
        t = accuracy[label][s]
        for field,v,cut in [('quality',t,.95),('gain',t-accuracy['d'][s],0),
                            ('transfer',accuracy[student][s]-t,-.01)]:
            lo,hi = np.quantile(v[ix].mean(1),[.00625,.99375])
            block[field] = [v.mean(),lo,hi]
            good = lo>cut if field=='gain' else lo>=cut
            bad = hi<=cut if field=='gain' else hi<cut
            flags.append(1 if good and lo<hi else -1 if bad else 0)
        pair = slice(first,first+2)
        draws = times[s][ix].sum(1)
        lo,hi = np.quantile(draws[:,pos]/draws[:,pair].min(1),[.00625,.99375])
        means = times[s].mean(0)
        block['ratio'] = [means[pos]/means[pair].min(),lo,hi]
        block['fastest'] = arms[first+means[pair].argmin()]
        flags.extend([1 if lo<hi<=.5 else -1 if lo>.5 else 0,
                      1 if mem[student]<=min(mem[k] for k in arms[pair]) else -1,1])
        block['checks'] = flags
        blocks.append(block)
    gates = np.array([b['checks'] for b in blocks])
    decision = 'PASS' if np.all(gates==1) else 'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN'

    def speed(t):
        means = t.reshape(3,width,len(arms)).mean(1)
        return means[:,pair].min(1).sum()/means[:,pos].sum()

    report[name] = dict(H2=decision,blocks=blocks,speed=speed(times),
                        runs=[speed(t) for t in timings],mean_bytes=np.mean(sizes),
                        majority=sizes.count(13))
    if stopped:
        for group,mask in [('collapsed',np.array(sizes)==13),('voting',np.array(sizes)>13)]:
            if not mask.any():
                continue
            means = times[mask].mean(0)
            report[group] = dict(tasks=int(mask.sum()),mean_us=dict(zip(arms,means/1000)),
                                 accuracy={k:v[mask].mean() for k,v in accuracy.items()},
                                 speed=means[pair].min()/means[pos])
        report['batches_per_second'] = {k:1e6/v for k,v in report['mean_us'].items()}
        report['changed_students'] = sum(r['model']['c']!=r['model']['d'] for r in rows)
    print(name,decision,speed(times))
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
