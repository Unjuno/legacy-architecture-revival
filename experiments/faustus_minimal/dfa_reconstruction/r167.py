import numpy as np
import r110_family_generalization as m
import random, time, sys, json, resource
from pathlib import Path
clock = time.perf_counter_ns
out = Path(sys.argv[1])
out.mkdir()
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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


train = json.loads(Path('results/r144/meta.json').read_text())['train']
ids = random.Random(16700).sample(sorted(pool-set(train)),768)
t = clock()
codes = table[:,questions].astype(np.uint32) @ (1 << np.arange(24,dtype=np.uint32))
meta = dict(code_ns=clock()-t,code_bytes=codes.nbytes,table_bytes=table.nbytes)


t = clock()
columns = table.T.copy()
meta.update(transpose_ns=clock()-t,transpose_bytes=columns.nbytes)


import ctypes as c
rank = c.CDLL(sys.argv[2]).rank16
rank.argtypes = [c.c_void_p,c.c_uint32,c.c_void_p,c.c_int]
rank.restype = None


def select(loss,arm):
    if arm=='V':
        return loss.argsort(kind='stable')[:16]
    assert loss.dtype==np.uint8 and loss.flags.c_contiguous and 16<=loss.size<2**32
    output = np.empty(16 if arm=='B' else loss.size,dtype=np.uint32)
    rank(loss.ctypes.data,loss.size,output.ctypes.data,arm=='B')
    return output[:16].astype(np.intp)


def construct(arm,answer):
    n = 12
    trace = [[q,answer(q)] for q in questions[:n]]
    code = np.uint32(sum(y<<i for i,(_,y) in enumerate(trace)))
    loss = np.bitwise_count((codes^code)&np.uint32((1<<n)-1))
    top = select(loss,arm)
    short = np.sort(top)
    votes = table[short]
    errors = loss[short]
    gap = abs(2*votes.sum(0,dtype=np.int32)-16)
    for j in range(28-n):
        if j:
            short = np.sort(select(loss,arm))
            votes = table[short]
            errors = loss[short]
            gap = abs(2*votes.sum(0,dtype=np.int32)-16)
        a,b = errors.argsort(kind='stable')[:2]
        opts = np.flatnonzero(votes[a]^votes[b])
        q = int(opts[gap[opts].argmin()])
        y = answer(q)
        trace.append([q,y])
        loss += columns[q]^y
    chosen = loss.argmin()
    return int(chosen),trace,top.tolist()


arms = 'VFB'
for block,seed in enumerate(range(16701,16704)):
    with (out/f'{seed}.jsonl').open('x') as file:
        for i,idx in enumerate(ids[256*block:256*(block+1)]):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(key=key,target=idx)
            for arm in arms[i%3:]+arms[:i%3]:
                start = clock()
                noise = random.Random(key)
                def answer(q):
                    return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                chosen,trace,top = construct(arm,answer)
                machine = cat[chosen][:2]
                assert m.grammar_valid(*machine)
                built = clock()
                outputs = [m.accepts(*machine,w) for w in words]
                done = clock()
                row[arm] = dict(chosen=chosen,trace=trace,top=top,outputs=outputs,
                                build_ns=built-start,run_ns=done-built,
                                exact=m.equivalent(machine,cat[idx][:2]))
            print(json.dumps(row),file=file)
            assert time.process_time()<300
meta['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
(out/'meta.json').write_text(json.dumps(meta))
