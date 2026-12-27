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


for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24


train = json.loads(Path('results/r144/meta.json').read_text())['train']
ids = random.Random(16510).sample(sorted(pool-set(train)),768)
t = clock()
codes = table[:,questions].astype(np.uint32) @ (1 << np.arange(24,dtype=np.uint32))
meta = dict(code_ns=clock()-t,code_bytes=codes.nbytes,table_bytes=table.nbytes)


t = clock()
columns = table.T.copy()
meta.update(transpose_ns=clock()-t,transpose_bytes=columns.nbytes)


def construct(arm,answer):
    trace = [[q,answer(q)] for q in questions]
    code = np.uint32(sum(y<<i for i,(_,y) in enumerate(trace)))
    loss = np.bitwise_count(codes^code)
    top = loss.argsort(kind='stable')[:16]
    short = np.sort(top)
    votes = table[short]
    errors = loss[short]
    gap = abs(2*votes.sum(0,dtype=np.int32)-16)
    for j in range(4):
        if j and arm in 'TU':
            short = np.sort(loss.argsort(kind='stable')[:16])
            votes = table[short]
            errors = loss[short]
            gap = abs(2*votes.sum(0,dtype=np.int32)-16)
        a,b = errors.argsort(kind='stable')[:2]
        opts = np.flatnonzero(votes[a]^votes[b])
        q = int(opts[gap[opts].argmin()])
        y = answer(q)
        trace.append([q,y])
        if arm in 'SF':
            errors += votes[:,q]^y
        if arm!='S':
            loss += columns[q]^y
    if arm=='S':
        chosen = short[errors.argmin()]
    elif arm=='T':
        initial = np.sort(top)
        chosen = initial[loss[initial].argmin()]
    else:
        chosen = loss.argmin()
    return int(chosen),trace,top.tolist()


arms = 'SFTU'
for block,seed in enumerate(range(16511,16514)):
    with (out/f'{seed}.jsonl').open('x') as file:
        for i,idx in enumerate(ids[256*block:256*(block+1)]):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(key=key,target=idx)
            for arm in arms[i%4:]+arms[:i%4]:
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
