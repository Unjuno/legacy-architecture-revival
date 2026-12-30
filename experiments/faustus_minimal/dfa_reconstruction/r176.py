import numpy as np
import r110_family_generalization as m
import random, time, sys, json, resource
from pathlib import Path
clock = time.perf_counter_ns
out = Path(sys.argv[1])
out.mkdir()
import ctypes as c
from r173 import fit
lib = c.CDLL(sys.argv[2])
for f in (lib.indexed,lib.learned):
    f.argtypes = [c.c_void_p,c.c_char_p,c.c_uint,c.c_void_p]
    f.restype = None
start = clock()
cat = m.build_catalog()
_,_,table,positive,full = m.outcome_table(cat)
pool = set(range(len(cat)))
for path in [Path('results/r122/tasks.jsonl'),*Path('results/r123').glob('*.jsonl'),
             *Path('results/r124').glob('*.jsonl')]:
    pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())
for s in range(12301,12304):
    pool.difference_update(json.loads(Path(f'results/r123/{s}.fit').read_text())[0])
    pool.difference_update(x[0] for x in json.loads(Path(f'results/r128/{s+500}-128.json').read_text())['rows'])
print('setup_ns',clock()-start,m.cpu_model_name(),sys.version,np.__version__)

for path in Path('results/r130').glob('*.jsonl'):
    pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())
for path in Path('results/r132b').glob('*.jsonl'):
    pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168,169,170,175):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


train = json.loads(Path('results/r144/meta.json').read_text())['train']
topologies = sorted({c[0] for c in cat})
hidden = set(random.Random(17690).sample(topologies,len(topologies)//2))
retained = np.array([i for i,c in enumerate(cat) if c[0] not in hidden])
full_table = table
table = table[retained]
eligible = sorted(i for i in pool-set(train) if cat[i][0] in hidden)
ids = random.Random(17600).sample(eligible,384)


def five_targets():
    rng = random.Random(17699)
    seen = set()
    while len(seen)<384:
        raw = rng.choices(range(5),k=10)
        mask = rng.randrange(1,31)
        order = [0]
        for i in order:
            for v in raw[2*i:2*i+2]:
                if v not in order:
                    order.append(v)
        if len(order)!=5:
            continue
        t = tuple(order.index(raw[2*i+s]) for i in order for s in (0,1))
        a = sum(((mask>>v)&1)<<i for i,v in enumerate(order))
        labels = [(a>>i)&1 for i in range(5)]
        for _ in range(4):
            pairs = [(labels[i],labels[t[2*i]],labels[t[2*i+1]]) for i in range(5)]
            labels = [pairs.index(x) for x in pairs]
        if len(set(labels))==5 and (t,a) not in seen:
            seen.add((t,a))
            yield t,a


five = list(five_targets())
t = clock()
codes = table[:,questions].astype(np.uint32) @ (1 << np.arange(24,dtype=np.uint32))
meta = dict(code_ns=clock()-t,code_bytes=codes.nbytes,table_bytes=table.nbytes)


t = clock()
columns = table.T.copy()
meta.update(transpose_ns=clock()-t,transpose_bytes=columns.nbytes)


def construct(arm,answer):
    n = 12 if arm in 'EV' else 24
    trace = [[q,answer(q)] for q in questions[:n]]
    code = np.uint32(sum(y<<i for i,(_,y) in enumerate(trace)))
    loss = np.bitwise_count((codes^code)&np.uint32((1<<n)-1))
    top = loss.argsort(kind='stable')[:16]
    short = np.sort(top)
    votes = table[short]
    errors = loss[short]
    gap = abs(2*votes.sum(0,dtype=np.int32)-16)
    for j in range(48-n):
        if j and arm in 'UV':
            short = np.sort(loss.argsort(kind='stable')[:16])
            votes = table[short]
            errors = loss[short]
            gap = abs(2*votes.sum(0,dtype=np.int32)-16)
        a,b = errors.argsort(kind='stable')[:2]
        opts = np.flatnonzero(votes[a]^votes[b])
        q = int(opts[gap[opts].argmin()])
        y = answer(q)
        trace.append([q,y])
        if arm in 'SE':
            errors += votes[:,q]^y
        else:
            loss += columns[q]^y
    chosen = short[errors.argmin()] if arm in 'SE' else loss.argmin()
    return int(chosen),trace,top.tolist()



assert len(pool-set(train))==13333
meta.update(eligible=len(eligible),retained=len(retained))
(out/'meta.json').write_text(json.dumps(meta))
for block,seed in enumerate(range(17601,17604)):
    rows = []
    for i in range(256):
        j = block*128+i%128
        idx = ids[j] if i<128 else None
        gold = cat[idx][:2] if i<128 else five[j]
        key = seed*1000+i
        start = clock()
        noise = random.Random(key)
        def answer(q):
            return m.accepts(*gold,m.WORDS[q]) ^ int(noise.random()<.05)
        chosen,trace,top = construct('V',answer)
        acquire_ns = clock()-start
        start = clock()
        q,y = np.array(trace).T
        winner = int((full_table[:,q]!=y).sum(1).argmin())
        rows.append(dict(target=idx,gold=gold,restricted=int(retained[chosen]),
                         F=dict(trace=trace,chosen=winner),acquire_ns=acquire_ns,reopen_ns=clock()-start))
    fits,losses,elapsed = [],[],[]
    for j in range(4):
        t = clock()
        w,loss = fit(rows,seed+1000*j,240)
        elapsed.append(clock()-t)
        assert np.isfinite(w).all()
        fits.append(w)
        losses.append(loss)
        assert time.process_time()<420
    t = clock()
    best = np.argmin(losses[:4],axis=0)
    select_ns = clock()-t
    with (out/f'{seed}.jsonl').open('x') as fh:
        for i,r in enumerate(rows):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            raw = ''.join(rng.choices('ab',k=68*64)).encode()
            w = fits[best[i]][i]
            t,a = cat[r['F']['chosen']][:2]
            start = clock()
            d = np.array([*t,a],np.uint8)
            d_ns = clock()-start
            start = clock()
            trans = w[:32].reshape(2,4,4).argmax(-1).T.ravel()
            hard = np.array([*trans,sum(1<<j for j in range(4) if w[32+j]>=.5)],np.uint8)
            h_ns = clock()-start
            rt,ra = cat[r['restricted']][:2]
            models = dict(D=d,H=hard,R=np.array([*rt,ra],np.uint8),S=w)
            order = rng.sample('DHRS',4)
            buf = (c.c_uint8*64)()
            samples,outputs = [],{}
            for j in range(4):
                for arm in order[j:]+order[:j]:
                    f = lib.indexed if arm in 'DHR' else lib.learned
                    ptr = models[arm].ctypes.data
                    assert arm in 'DHR' or ptr%16==0
                    start = clock()
                    for _ in range(16):
                        f(ptr,raw,68,buf)
                    samples.append([arm,clock()-start])
                    assert outputs.setdefault(arm,list(buf))==list(buf)
            print(json.dumps(dict(key=key,gold=r['gold'],restricted=r['restricted'],reopen_ns=r['reopen_ns'],trace=r['F']['trace'],acquire_ns=r['acquire_ns'],target=r['target'],chosen=r['F']['chosen'],
                  weights=[x[i].tolist() for x in fits],best=int(best[i]),hard=hard.tolist(),
                  mse=[x[i] for x in losses],batch_fit_ns=elapsed,select_ns=select_ns,
                  d_ns=d_ns,h_ns=h_ns,samples=samples,outputs=outputs)),file=fh)
            assert time.process_time()<420
