import ctypes as c
import itertools
import json
import random
import resource
import sys
import time
import warnings
from pathlib import Path
import numpy as np
from sklearn.neural_network import MLPClassifier
import r110_family_generalization as m

clock = time.perf_counter_ns
root = Path(sys.argv[1])
root.mkdir()
lib = c.CDLL(sys.argv[2])
funcs = dict(D=lib.indexed,M=lib.mlp,L=lib.lookup)
for f in funcs.values():
    f.argtypes = [c.c_void_p,c.c_char_p,c.c_uint,c.c_void_p]
    f.restype = None
cat = m.build_catalog()


def features(words):
    x = np.zeros((len(words),16))
    for i,w in enumerate(words):
        for j,ch in enumerate(w[-8:][::-1]):
            x[i,14-2*j+int(ch=='b')] = 1
    return x


def fresh(p,key):
    old = random.Random(p['key']+500000000)
    seen = {''.join(old.choices('ab',k=64)) for _ in range(64)}
    prior = random.Random(key-100000)
    prior.sample('DNS',3)
    for n in prior.sample([16,64,256],3):
        batch = set()
        while len(batch)<64:
            w = ''.join(prior.choices('ab',k=n))
            if w not in seen:
                batch.add(w)
                seen.add(w)
        prior.shuffle(list(range(6)))
    rng = random.Random(key)
    words = []
    while len(words)<64:
        w = ''.join(rng.choices('ab',k=64))
        if w not in seen:
            words.append(w)
            seen.add(w)
    return words


for seed in range(17201,17204):
    source = Path(f'results/r170/{seed-200}.jsonl')
    with (root/f'{seed}.jsonl').open('x') as fh:
        for i,line in enumerate(source.read_text().splitlines()):
            p = json.loads(line)
            key = seed*1000+i
            trace = p['F']['trace']
            t,a = cat[p['F']['chosen']][:2]
            begin = clock()
            d = np.array([*t,a],np.uint8)
            convert = clock()-begin
            begin = clock()
            x = features([m.WORDS[q] for q,y in trace])
            y = np.array([y for q,y in trace])
            with warnings.catch_warnings(record=True) as notes:
                warnings.simplefilter('always')
                model = MLPClassifier(hidden_layer_sizes=(16,),solver='lbfgs',alpha=.01,
                                      max_iter=300,random_state=key).fit(x,y)
            w = np.concatenate([model.coefs_[0].ravel(),model.intercepts_[0],
                                model.coefs_[1].ravel(),model.intercepts_[1]])
            assert w.size==289 and np.isfinite(w).all()
            fit = clock()-begin
            begin = clock()
            table = model.predict(features(m.WORDS[255:])).astype(np.uint8)
            compile_ns = clock()-begin
            words = fresh(p,key)
            raw = ''.join(words).encode()
            assert np.array_equal(table,model.predict(features(m.WORDS[255:])))
            ref = dict(D=bytes(m.accepts(t,a,s) for s in words),
                       M=model.predict(features(words)).astype(np.uint8).tobytes())
            ref['L'] = ref['M']
            buf = (c.c_uint8*64)()
            orders = list(itertools.permutations('DML'))
            random.Random(key+700000000).shuffle(orders)
            samples = []
            for arm in itertools.chain.from_iterable(orders):
                f = funcs[arm]
                ptr = dict(D=d,M=w,L=table)[arm].ctypes.data
                cpu = time.thread_time_ns()
                start = clock()
                for _ in range(16):
                    f(ptr,raw,64,buf)
                wall = clock()-start
                samples.append([arm,wall,time.thread_time_ns()-cpu])
                assert bytes(buf)==ref[arm]
            row = dict(key=key,target=p['target'],chosen=p['F']['chosen'],words=words,
                       w=w.tolist(),table=table.tolist(),outputs={k:list(v) for k,v in ref.items()},
                       samples=samples,convert_ns=convert,fit_ns=fit,compile_ns=compile_ns,
                       iterations=model.n_iter_,warnings=[n.category.__name__ for n in notes])
            print(json.dumps(row),file=fh)
            assert time.process_time()<300
print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,m.cpu_model_name(),sys.version,np.__version__,m.sklearn.__version__)
