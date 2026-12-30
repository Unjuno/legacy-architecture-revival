import numpy as np
from r130 import b, bounded, clock, agreement, m, Path, random, sys, json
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


for cycle in (*range(133,140),142,143,144,147,150,152,154):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        pool.difference_update(json.loads(line)['target'] for line in path.read_text().splitlines())


pool.difference_update(json.loads(Path('results/r144/meta.json').read_text())['train'])


meta = json.loads(Path('results/r152/panels.json').read_text())
arms = ['continue','selected','uniform','length']
info = {}
for seed in range(15601,15604):
    panels = dict(selected=meta['panel'][:12])
    info[seed] = dict(selected=meta['fit_ns'], **{'continue':0})
    start = clock()
    panels['uniform'] = random.Random(seed+700000000).sample(range(511),12)
    info[seed]['uniform'] = clock()-start
    start = clock()
    draw = random.Random(seed+800000000)
    panels['length'] = []
    for q in panels['selected']:
        options = [i for i,w in enumerate(m.WORDS) if len(w)==len(m.WORDS[q])
                   and i not in panels['length']]
        panels['length'].append(draw.choice(options))
    info[seed]['length'] = clock()-start
    with (out/f'{seed}.jsonl').open('x') as f:
        for i,idx in enumerate(random.Random(seed).sample(sorted(pool),512)):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(target=idx,key=key)
            for arm in arms[i%4:]+arms[:i%4]:
                t = clock()
                noise = random.Random(key+900000000)
                def answer(q):
                    return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                chosen,trace = b.packed(key,answer,128,None,fixed=panels.get(arm))
                model = cat[chosen][:2]
                built = clock()
                outputs = [m.accepts(*model,w) for w in words]
                done = clock()
                row[arm] = dict(chosen=chosen,trace=trace,build_ns=built-t,run_ns=done-built,
                                topology=cat[idx][0]==model[0],outputs=outputs,agree=agreement(cat[idx],model),
                                exact=m.equivalent(cat[idx][:2],model))
            print(json.dumps(row),file=f)
            assert b.time.process_time()<300
(out/'offline.json').write_text(json.dumps(info))
