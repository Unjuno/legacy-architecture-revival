import numpy as np
from itertools import permutations
import r110_family_generalization as m
import random, time, sys, json, resource
from pathlib import Path
clock = time.perf_counter_ns
out = Path(sys.argv[1])
cache = Path(sys.argv[3])
mode = sys.argv[4]
if mode=='prepare':
    out.mkdir()
    cache.mkdir()
start = clock()
cat = m.build_catalog()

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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168,169):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


train = json.loads(Path('results/r144/meta.json').read_text())['train']
ids = random.Random(17000).sample(sorted(pool-set(train)),768)
def peak():
    return int(next(x for x in Path('/proc/self/status').read_text().splitlines()
                    if x.startswith('VmHWM:')).split()[1])


if mode=='prepare':
    t = clock()
    table = m.outcome_table(cat)[2]
    codes = table[:,questions].astype(np.uint32) @ (1 << np.arange(24,dtype=np.uint32))
    columns = table.T.copy()
    meta = dict(dense_ns=clock()-t,code_bytes=codes.nbytes)
    np.save(cache/'codes',codes)
    for name in 'BP':
        t = clock()
        rows,cols = ((table,columns) if name=='B' else
                     (np.packbits(table,axis=1),np.packbits(columns,axis=1)))
        convert = clock()-t
        t = clock()
        np.save(cache/(name+'rows'),rows)
        np.save(cache/(name+'cols'),cols)
        meta[name] = dict(convert_ns=convert,save_ns=clock()-t,bytes=rows.nbytes+cols.nbytes)
    assert np.array_equal(np.unpackbits(rows,axis=1,count=511),table)
    assert np.array_equal(np.unpackbits(cols,axis=1,count=len(cat)),columns)
    meta['offline_peak_kib'] = peak()
    (out/'meta.json').write_text(json.dumps(meta))
    sys.exit()

assert mode=='paired'
arms = 'BPF'
t = clock()
codes = np.load(cache/'codes.npy')
layouts = {a:tuple(np.load(cache/(a+k+'.npy')) for k in ('rows','cols')) for a in 'BP'}
load_ns = clock()-t


import ctypes as c
lib = c.CDLL(sys.argv[2])
rank = lib.rank16
update = lib.accumulate
update.argtypes = [c.c_void_p,c.c_void_p,c.c_size_t,c.c_uint]
update.restype = None
lib.init_lookup.restype = None
t = clock()
lib.init_lookup()
lookup_ns = clock()-t
rank.argtypes = [c.c_void_p,c.c_uint32,c.c_void_p,c.c_int]
rank.restype = None


def select(loss):
    assert loss.dtype==np.uint8 and loss.flags.c_contiguous and 16<=loss.size<2**32
    output = np.empty(16,dtype=np.uint32)
    rank(loss.ctypes.data,loss.size,output.ctypes.data,1)
    return output.astype(np.intp)


def construct(arm,answer):
    table,columns = layouts['P' if arm=='F' else arm]
    n = 12
    trace = [[q,answer(q)] for q in questions[:n]]
    code = np.uint32(sum(y<<i for i,(_,y) in enumerate(trace)))
    loss = np.bitwise_count((codes^code)&np.uint32((1<<n)-1))
    top = select(loss)
    short = np.sort(top)
    votes = table[short] if arm=='B' else np.unpackbits(table[short],axis=1,count=511)
    errors = loss[short]
    gap = abs(2*votes.sum(0,dtype=np.int32)-16)
    for j in range(28-n):
        if j:
            short = np.sort(select(loss))
            votes = table[short] if arm=='B' else np.unpackbits(table[short],axis=1,count=511)
            errors = loss[short]
            gap = abs(2*votes.sum(0,dtype=np.int32)-16)
        a,b = errors.argsort(kind='stable')[:2]
        opts = np.flatnonzero(votes[a]^votes[b])
        q = int(opts[gap[opts].argmin()])
        y = answer(q)
        trace.append([q,y])
        if arm=='F':
            update(loss.ctypes.data,columns[q].ctypes.data,loss.size,y)
        else:
            loss += (columns[q] if arm=='B' else np.unpackbits(columns[q],count=len(cat)))^y
    chosen = loss.argmin()
    return int(chosen),trace,top.tolist()



for block,seed in enumerate(range(17001,17004)):
    prefix = ''
    with (out/f'{prefix}{seed}.jsonl').open('x') as file:
        for i,idx in enumerate(ids[256*block:256*(block+1)]):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(key=key,target=idx)
            orders = list(permutations(arms))
            random.Random(key+700000000).shuffle(orders)
            row['order'] = ''.join(''.join(p) for p in orders)
            for arm in row['order']:
                cpu = time.thread_time_ns()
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
                elapsed_cpu = time.thread_time_ns()-cpu
                result = dict(chosen=chosen,trace=trace,top=top,outputs=outputs,
                              exact=m.equivalent(machine,cat[idx][:2]))
                if arm not in row:
                    row[arm] = dict(result,samples=[])
                assert all(row[arm][k]==v for k,v in result.items())
                row[arm]['samples'].append([built-start,done-built,elapsed_cpu])
            print(json.dumps(row),file=file)
            assert time.process_time()<300
    (out/f'{prefix}{seed}.memory').write_text(json.dumps(dict(peak_kib=peak(),load_ns=load_ns,lookup_ns=lookup_ns)))
