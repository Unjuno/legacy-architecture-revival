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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161):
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


def decode(arm,trace,model):
    if arm!='A':
        x = encode(trace)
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


base = Path('results/r144')
train = json.loads((base/'meta.json').read_text())['train']
pool.difference_update(train)
for path in base.glob('*.jsonl'):
    pool.difference_update(r['target'] for r in map(json.loads,path.read_text().splitlines()))
ids = train+random.Random(16200).sample(sorted(pool),768)
meta = dict(train=train,versions=[sys.version,np.__version__,m.sklearn.__version__],
            cpu=m.cpu_model_name(),fits={},panel_ns=[])
start = clock()
Y = np.stack([m.encode_target(dict(transitions=cat[idx][0],accept_mask=cat[idx][1])) for idx in train])
meta['labels_ns'] = clock()-start
panels = []
for panel in range(8):
    start = clock()
    key = 16200000+10000*panel
    panels.append(np.stack([encode(acquire(idx,key+i))
                            for i,idx in enumerate(train)]))
    meta['panel_ns'].append(clock()-start)

arms = 'ABCDE'
for block,seed in enumerate(range(16201,16204)):
    models = {}
    for count in (1,8):
        start = clock()
        rng = np.random.default_rng(seed+100000)
        model = m.MLPRegressor(hidden_layer_sizes=(128,64),batch_size=128,
                               random_state=seed,shuffle=False)
        for epoch in range(80):
            ix = rng.permutation(len(train))
            model.partial_fit(panels[epoch%count][ix],Y[ix])
        assert model.t_==80*4096 and model._optimizer.t==2560
        models[count] = model
        meta['fits'][f'{seed}-{count}'] = dict(ns=clock()-start,loss=model.loss_curve_,
                                                updates=model._optimizer.t)
        np.savez(out/f'{seed}-{count}.npz',*model.coefs_,*model.intercepts_)
    with (out/f'{seed}.jsonl').open('x') as file:
        for i in range(4096+256*block,4352+256*block):
            key,idx = 16200000+i,ids[i]
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            start = clock()
            trace = acquire(idx,key)
            row = dict(acquire_ns=clock()-start,key=key,target=idx,trace=trace)
            for arm in arms[i%5:]+arms[:i%5]:
                start = clock()
                machine = decode("ABCBC"[arms.index(arm)],trace,models[8 if arm in "DE" else 1])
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
