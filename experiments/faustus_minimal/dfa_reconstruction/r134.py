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


fit_start = clock()
counts = np.ones(128,dtype=np.int32)
for path in Path('results/r133').glob('*.jsonl'):
    for line in path.read_text().splitlines():
        r = json.loads(line)
        pool.discard(r['target'])
        loss = np.zeros(len(cat),np.uint8)
        for j,(q,y) in enumerate(r['continue']['trace']):
            if j>=20:
                rank = int((loss < loss[r['target']]).sum() +
                           (loss[:r['target']] == loss[r['target']]).sum())
                if rank<128:
                    counts[rank] += 1
            loss += b.ref.table[:,q]^y
(out/'fit.json').write_text(json.dumps(dict(counts=counts.tolist(),ns=clock()-fit_start)))


def policy(weights):
    def choose(trace, ids):
        table = b.ref.table[ids]
        options = np.flatnonzero(table[0]^table[1])
        votes = weights @ table
        return int(options[abs(2*votes[options]-weights.sum()).argmin()])
    return choose


arms = ['continue','fixed','learned']
policies = dict(continue_=None, fixed=policy(1024//np.arange(1,129,dtype=np.int32)),
                learned=policy(counts))
policies['continue'] = policies.pop('continue_')
for seed in range(13401,13404):
    with (out/f'{seed}.jsonl').open('x') as f:
        for i,idx in enumerate(random.Random(seed).sample(sorted(pool),256)):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            words = [''.join(rng.choices('ab',k=64)) for _ in range(64)]
            row = dict(target=idx,key=key)
            for arm in arms[i%3:]+arms[:i%3]:
                t = clock()
                noise = random.Random(key+900000000)
                def answer(q):
                    return m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(noise.random()<.05)
                chosen,trace = b.packed(key,answer,128,None,revisit=policies[arm])
                model = cat[chosen][:2]
                built = clock()
                outputs = [m.accepts(*model,w) for w in words]
                done = clock()
                row[arm] = dict(chosen=chosen,trace=trace,build_ns=built-t,run_ns=done-built,
                                outputs=outputs,agree=agreement(cat[idx],model),
                                exact=m.equivalent(cat[idx][:2],model))
            print(json.dumps(row),file=f)
            assert b.time.process_time()<180
