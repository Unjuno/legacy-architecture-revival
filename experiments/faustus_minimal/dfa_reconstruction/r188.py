"""Generate independent tasks, pass only initial transcripts to search."""
import sys, json, random, subprocess, resource, time
from pathlib import Path
import numpy as np
from five_targets import five_targets
import r110_family_generalization as m

out = Path(sys.argv[1])
options = {f'--r{i}':i*100+1 for i in (196,197,198,200,201,202,203,204,232,237)}
if sys.argv[3:] and (len(sys.argv)!=4 or sys.argv[3] not in options):
    raise SystemExit("optional argument: "+", ".join(options))
short = bool(sys.argv[3:])
first = options[sys.argv[3]] if short else 18801
fast = first >= 19701
steps = 4 if first in (23201,23701) else 8 if short else 16
out.mkdir()
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
panel = json.load(open('results/r152/panels.json'))['panel']
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r178/tasks.jsonl')))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r179/tasks.jsonl')))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r180/tasks.jsonl')))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r183/tasks.jsonl')))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r187/tasks.jsonl')))
if short:
    for cycle in range(188,min(first//100,205)):
        if cycle == 199:  # Reused R198 structures.
            continue
        folder = Path(f'results/r{cycle}')
        if cycle == 203:
            for seed in range(20301,20304):
                seen.update(tuple(t) for t,_,_ in map(json.loads,(folder/f'{seed}.proposals').open()))
        if cycle in (194,195):
            folder /= 'uniform'
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,(folder/'tasks.jsonl').open()))
if first in (23201,23701):
    if first==23701:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r232/tasks.jsonl')))
    for prior in ('r222/tasks','r228/runs'):
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/{prior}.jsonl')))
    for seed in range(22601,22604):
        seen.update(tuple(t) for t,_ in json.load(open(f'results/r226/{seed}.json'))['tasks'])
    for path in Path('results/r204').glob('*.proposals'):
        seen.update(tuple(t) for t,_,_ in map(json.loads,path.open()))
rows = []
start = time.perf_counter_ns()
with (out/'tasks.jsonl').open('x') as fh:
    for seed in range(first,first+3):
        targets = five_targets(seed, seen)
        if first in (20301,20401):
            from r203 import reversed_sample
            targets = reversed_sample(targets,seed,out,include_panel=first==20401)
        for i in range(320 if first==20401 else 256 if fast else 128):
            gold = next(targets)
            key = seed*1000+i
            rng = random.Random(key)
            words = panel+random.Random(key+1000000).sample(sorted(set(range(511))-set(panel)),32)
            flips = [int(rng.random()<.05) for _ in words[:40+steps]]
            trace = [(q,m.accepts(*gold,m.WORDS[q])^z) for q,z in zip(words[:40],flips)]
            rows.append(dict(key=key,gold=gold,trace=trace,noise=flips))
            print(json.dumps(rows[-1]),file=fh)

clock = time.perf_counter_ns
data_ns = clock()-start
import ctypes as ct
import hashlib

rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
lib = ct.CDLL(sys.argv[2])
lib.setup.restype = ct.c_longlong
lib.prepare.restype = ct.c_size_t
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
meta = dict(data_ns=data_ns,cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version)
start = clock()
languages = lib.setup()
assert languages==3705306
meta.update(setup_ns=clock()-start,setup_peak_KiB=rss())
start = clock()
size = lib.prepare()
meta.update(prepare_ns=clock()-start,index_bytes=size,prepare_peak_KiB=rss())
lib.build_panel.argtypes = [ct.c_void_p]
lib.build_panel.restype = ct.c_size_t
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert panel.shape==(24,)
start = clock()
allocated = lib.build_panel(panel.ctypes.data)
assert allocated>0
meta.update(panel_ns=clock()-start,panel_bytes=allocated,panel_peak_KiB=rss())
callback = ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_int)
select = lib.select232 if first in (23201,23701) else lib.select196 if short else lib.select186
select.argtypes = [ct.c_int,ct.c_void_p,callback,ct.c_void_p,ct.c_void_p]

def native(pool,arm,answer):
    start = clock()
    trace = np.empty((steps,2),np.int32)
    stats = np.empty(3,np.int32)
    selected = select(int(arm=='L'),pool.ctypes.data,callback(answer),
                             trace.ctypes.data,stats.ctypes.data)
    assert 0<=selected<1024
    return dict(selected=selected,trace=trace.tolist(),work=stats.tolist(),ns=clock()-start)


with (out/'acquired.jsonl').open('x') as fh:
    for r in rows:
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
        start = clock()
        trace = np.array(r['trace'],np.int32)
        pool = np.empty((1024,12),np.uint8)
        stats = np.empty(6,np.int32)
        count = lib.decode185(2,trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)
        assert count==1024
        log = native(pool,'L',answer)
        model = pool[log['selected'],1:].tobytes()
        log.update(total_ns=clock()-start,model=list(model),key=r['key'],
                   digest=hashlib.sha256(pool.tobytes()).hexdigest())
        start = clock()
        loss = pool[:,0].astype(int)
        for q,y in log['trace']:
            h = np.zeros(1024,int)
            for ch in m.WORDS[q]:
                h = pool[np.arange(1024),1+2*h+(ch=='b')]
            loss += ((pool[:,11]>>h)&1)!=y
        idx = loss.argsort(kind='stable')[:16]
        idx = idx[loss[idx]<=loss[idx[0]]+12]
        assert idx[0]==log['selected']
        tables = pool[idx,1:]
        weights = 19**(loss[idx[-1]]-loss[idx])
        dominant = bool(2*weights[0]>weights.sum())
        bank = bytes([len(idx),dominant])+b''.join(t.tobytes()+int(w).to_bytes(8,'little')
                                                  for t,w in zip(tables,weights))
        log.update(teacher_ns=clock()-start,bank=bank.ljust(306,b'\0').hex(),
                   ranks=idx.tolist(),errors=loss[idx].tolist())
        start = clock()
        if fast and dominant:
            compiled = list(model)
            log.update(compile_ns=clock()-start,mismatch=None,compiled=compiled)
        else:
            rng = random.Random(r['key']+400000000)
            bits = np.array(rng.choices([0,1],k=256*70)).reshape(256,70)
            states = np.zeros((len(idx),256),int)
            for bit in bits.T:
                states = tables[np.arange(len(idx))[:,None],2*states+bit]
            votes = (tables[:,10,None]>>states)&1
            margin = weights@(2*votes.astype(np.int64)-1)
            labels = np.where(margin==0,votes[0],margin>0)
            mismatch = (votes!=labels).sum(1)
            compiled = tables[mismatch.argmin()].tobytes()
            assert not dominant or (mismatch[0]==0 and compiled==model)
            log.update(compile_ns=clock()-start,mismatch=mismatch.tolist(),compiled=list(compiled))
        print(json.dumps(log),file=fh)
        assert time.process_time()<360
meta['peak_KiB'] = rss()
(out/'meta.json').write_text(json.dumps(meta,indent=2))
