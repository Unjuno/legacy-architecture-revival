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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


def encode(trace):
    return np.array([y for q,y in trace],dtype=np.float32)


def acquire(idx,key):
    rng = random.Random(key)
    return [[q,m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(rng.random()<.05)]
            for q in questions]


def minima(trace):
    planes = [0]*5
    for q,y in trace:
        carry = full ^ positive[q] if y else positive[q]
        for i,x in enumerate(planes):
            planes[i],carry = x^carry,x&carry
    keep = full
    for plane in reversed(planes):
        keep = keep & ~plane or keep
    return keep


train = json.loads(Path('results/r144/meta.json').read_text())['train']
ids = random.Random(16300).sample(sorted(pool-set(train)),768)
t = clock()
codes = table[:,questions].astype(np.uint32).T.copy().T @ (1 << np.arange(24,dtype=np.uint32))
meta = dict(code_ns=clock()-t,code_bytes=codes.nbytes,load_ns=[])
t = clock()
features = np.stack([m.encode_target(dict(transitions=c[0],accept_mask=c[1])) for c in cat]).astype(float)
norm = np.square(features).sum(1)
meta.update(projection_ns=clock()-t,projection_bytes=features.nbytes+norm.nbytes)


def predict(trace):
    x = encode(trace)
    for j in range(3):
        x = x @ weights[j] + weights[j+3]
        if j<2:
            x = np.maximum(x,0)
    return x


def decode(arm,trace,key):
    if arm=='A':
        bits = minima(trace)
        return cat[(bits & -bits).bit_length()-1][:2],[],[]
    if arm=='D':
        return m.decode_prediction(predict(trace)),[],[]
    code = np.uint32(sum(y<<i for i,(_,y) in enumerate(trace)))
    if arm=='P':
        scores = norm - 2*(features @ predict(trace))
        ranked = scores.argsort(kind='stable')[:16].tolist()
    elif arm=='H':
        ranked = np.bitwise_count(codes^code).argsort(kind='stable')[:16].tolist()
    else:
        ranked = random.Random(key+800000000).sample(range(len(cat)),16)
    loss = np.bitwise_count(codes[ranked]^code)
    chosen = [ranked[loss[:n].argmin()] for n in (1,4,16)]
    return cat[chosen[-1]][:2],ranked,chosen


arms = 'ADPRH'
for block,seed in enumerate(range(16301,16304)):
    t = clock()
    with np.load(f'results/r162/{seed-100}-8.npz',allow_pickle=False) as z:
        weights = [z[f'arr_{i}'] for i in range(6)]
    meta['load_ns'].append(clock()-t)
    meta['weight_bytes'] = sum(x.nbytes for x in weights)
    with (out/f'{seed}.jsonl').open('x') as file:
        for i,idx in enumerate(ids[256*block:256*(block+1)]):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            start = clock()
            trace = acquire(idx,key)
            row = dict(acquire_ns=clock()-start,key=key,target=idx,trace=trace)
            for arm in arms[i%5:]+arms[:i%5]:
                start = clock()
                machine,ranked,chosen = decode(arm,trace,key)
                valid = m.grammar_valid(*machine)
                built = clock()
                outputs = [m.accepts(*machine,w) for w in words]
                done = clock()
                row[arm] = dict(machine=machine,ranked=ranked,chosen=chosen,valid=valid,outputs=outputs,
                                decode_ns=built-start,run_ns=done-built,
                                exact=m.equivalent(machine,cat[idx][:2]))
            print(json.dumps(row),file=file)
            assert time.process_time()<300
meta['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
(out/'meta.json').write_text(json.dumps(meta))
