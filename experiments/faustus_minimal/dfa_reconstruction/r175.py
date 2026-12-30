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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168,169,170):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


train = json.loads(Path('results/r144/meta.json').read_text())['train']
ids = random.Random(17500).sample(sorted(pool-set(train)),768)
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



assert len(pool-set(train))==14101
(out/'meta.json').write_text(json.dumps(meta))
for block,seed in enumerate(range(17501,17504)):
    rows = []
    for i,idx in enumerate(ids[256*block:256*(block+1)]):
        key = seed*1000+i
        start = clock()
        noise = random.Random(key)
        def answer(q):
            return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
        chosen,trace,top = construct('V',answer)
        rows.append(dict(target=idx,F=dict(trace=trace,chosen=chosen),acquire_ns=clock()-start))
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
            raw = ''.join(rng.choices('ab',k=67*64)).encode()
            w = fits[best[i]][i]
            t,a = cat[r['F']['chosen']][:2]
            start = clock()
            d = np.array([*t,a],np.uint8)
            d_ns = clock()-start
            start = clock()
            trans = w[:32].reshape(2,4,4).argmax(-1).T.ravel()
            hard = np.array([*trans,sum(1<<j for j in range(4) if w[32+j]>=.5)],np.uint8)
            h_ns = clock()-start
            models = dict(D=d,H=hard,A=fits[0][i],S=w)
            order = rng.sample('DHAS',4)
            buf = (c.c_uint8*64)()
            samples,outputs = [],{}
            for j in range(4):
                for arm in order[j:]+order[:j]:
                    f = lib.indexed if arm in 'DH' else lib.learned
                    ptr = models[arm].ctypes.data
                    assert arm in 'DH' or ptr%16==0
                    start = clock()
                    for _ in range(16):
                        f(ptr,raw,67,buf)
                    samples.append([arm,clock()-start])
                    assert outputs.setdefault(arm,list(buf))==list(buf)
            print(json.dumps(dict(key=key,trace=r['F']['trace'],acquire_ns=r['acquire_ns'],target=r['target'],chosen=r['F']['chosen'],
                  weights=[x[i].tolist() for x in fits],best=int(best[i]),hard=hard.tolist(),
                  mse=[x[i] for x in losses],batch_fit_ns=elapsed,select_ns=select_ns,
                  d_ns=d_ns,h_ns=h_ns,samples=samples,outputs=outputs)),file=fh)
            assert time.process_time()<420
