import numpy as np
import r110_family_generalization as m
import random, time, sys, json, resource
from pathlib import Path
clock = time.perf_counter_ns
out = Path(sys.argv[1])
out.mkdir()
start = clock()
cat = m.build_catalog()
_,_,_,positive,full = m.outcome_table(cat)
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


for cycle in (*range(133,140),142,143):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


def acquire(idx,key):
    rng = random.Random(key)
    return [[q,m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(rng.random()<.05)]
            for q in rng.sample(range(511),24)]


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


def decode(arm,trace,model):
    if arm!='A':
        x = m.encode_row(dict(observations=trace))
        raw = m.decode_prediction(model.predict(x[None])[0])
        if arm=='B':
            return raw
    bits = minima(trace)
    if arm=='A':
        return cat[(bits & -bits).bit_length()-1][:2]
    def distance(i):
        t,a = cat[i][:2]
        return sum(x!=y for x,y in zip(t,raw[0]))+(a^raw[1]).bit_count()
    return cat[min(m.candidate_indices(bits),key=distance)][:2]


ids = random.Random(14400).sample(sorted(pool),4864)
start = clock()
X,Y = [],[]
for i,idx in enumerate(ids[:4096]):
    X.append(m.encode_row(dict(observations=acquire(idx,14400000+i))))
    Y.append(m.encode_target(dict(transitions=cat[idx][0],accept_mask=cat[idx][1])))
X,Y = np.stack(X),np.stack(Y)
meta = dict(data_ns=clock()-start,train=ids[:4096],versions=[sys.version,np.__version__,m.sklearn.__version__],
            cpu=m.cpu_model_name(),fits={})
arms = 'ABC'
for block,seed in enumerate(range(14401,14404)):
    start = clock()
    model = m.MLPRegressor(hidden_layer_sizes=(128,64),batch_size=128,max_iter=80,
                           tol=1e-5,n_iter_no_change=15,random_state=seed).fit(X,Y)
    meta['fits'][seed] = dict(ns=clock()-start,loss=model.loss_curve_)
    np.savez(out/f'{seed}.npz',*model.coefs_,*model.intercepts_)
    with (out/f'{seed}.jsonl').open('x') as file:
        for i in range(4096+256*block,4352+256*block):
            key,idx = 14400000+i,ids[i]
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            start = clock()
            trace = acquire(idx,key)
            row = dict(acquire_ns=clock()-start,key=key,target=idx,trace=trace)
            for arm in arms[i%3:]+arms[:i%3]:
                start = clock()
                machine = decode(arm,trace,model)
                valid = m.grammar_valid(*machine)
                built = clock()
                outputs = [m.accepts(*machine,w) for w in words]
                done = clock()
                row[arm] = dict(machine=machine,valid=valid,outputs=outputs,
                                decode_ns=built-start,run_ns=done-built,
                                exact=m.equivalent(machine,cat[idx][:2]))
            print(json.dumps(row),file=file)
            assert time.process_time()<300
meta['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
(out/'meta.json').write_text(json.dumps(meta))
