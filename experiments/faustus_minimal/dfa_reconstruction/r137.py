import numpy as np
from r130 import b, bounded, clock, agreement, m, Path, random, sys, json
r139 = sys.argv[-1] == "--r139"
r138 = sys.argv[3:] == ['--r138']
out = Path(sys.argv[2])
out.mkdir()
start = clock()
cat = m.build_catalog()
_,_,b.ref.table,b.positive,b.full = m.outcome_table(cat)
b.shortlist = bounded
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


for cycle in range(133,139 if r139 else 138 if r138 else 137):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


arms = ['gap','48']
first_seed = 13901 if r139 else 13801 if r138 else 13701
for seed in range(first_seed,first_seed+3):
    with (out/f'{seed}.jsonl').open('x') as f:
        for i,idx in enumerate(random.Random(seed).choices(sorted(pool),k=512)):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(target=idx,key=key)
            for arm in arms[i%2:]+arms[:i%2]:
                t = clock()
                noise = random.Random(key+900000000)
                def answer(q):
                    return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                chosen,trace = b.packed(key,answer,128,None,calls=48,probe=r139,stop_gap=(4 if r138 or r139 else 3) if arm=='gap' else None)
                model = cat[chosen][:2]
                built = clock()
                outputs = [m.accepts(*model,w) for w in words]
                done = clock()
                row[arm] = dict(chosen=chosen,trace=trace,build_ns=built-t,run_ns=done-built,
                                outputs=outputs,agree=agreement(cat[idx],model),
                                exact=m.equivalent(cat[idx][:2],model))
            print(json.dumps(row),file=f)
            assert b.time.process_time()<300

if r139:
    assert list(m.WORDS)==sorted(m.WORDS,key=lambda w:(len(w),w))
    old = json.loads(Path('results/r138/13803.jsonl').read_text().splitlines()[501])
    idx = old['target']
    key = old['key']
    assert key==13803501
    noise = random.Random(key+900000000)
    chosen,trace = b.packed(key,answer,128,None,calls=48,stop_gap=4,probe=True)
    assert trace[:37]==old['gap']['trace']
    (out/'known.json').write_text(json.dumps(dict(key=key,target=idx,chosen=chosen,trace=trace)))
