"""Benchmark dispatch and unconditional voting using the same packed teacher."""
import ctypes as ct
import json,random,subprocess,sys,time
from pathlib import Path

root = Path(sys.argv[1])
fn = ct.CDLL(sys.argv[2]).vote188
fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
paired = sys.argv[4:] == ['--r199']
interleaved = sys.argv[4:] == ['--r236']
if paired:
    root.mkdir()
source = Path('results/r198') if paired else root
if interleaved:
    root.mkdir()
    source = Path('results/r232')
repeat = sys.argv[4:] == ['--r237-repeat']
if repeat:
    source = root
    root = source/'repeat'
    root.mkdir()
replay = len(sys.argv)==6 and sys.argv[4] in ('--r244','--r244-repeat')
grouped = replay or sys.argv[4:] in (['--r238'],['--r238-repeat'])
if grouped:
    source = Path(sys.argv[5]) if replay else Path('results/r237')
    repeat = sys.argv[4].endswith('-repeat')
    if repeat:
        root = root/'repeat'
    root.mkdir()
logs = list(map(json.loads,(source/'acquired.jsonl').open()))
clock = time.perf_counter_ns
first = logs[0]['key']//1000
size = {18801:128,19601:128,19701:256,19801:256,20001:256,20101:256,20201:256,20301:256,23201:256,23701:256,24201:256}[first]
arms = {19801:'DTBC',20001:'DTtAC',20101:'DTtAC',20201:'DTtAC',20301:'DTtAC',23201:'DTtAC',23701:'DIPAGC'}.get(first,'DTUC')
if paired:
    assert first==19801
    arms = 'DTCdtc'
if interleaved:
    arms = 'DIPAC'
if grouped:
    arms = 'DGJCdc'
assert len(logs)==3*size
for block,seed in enumerate(range(first,first+3)):
    payload = {k:bytearray() for k in arms}
    expected = {k:bytearray() for k in payload}
    inputs = bytearray()
    with (root/f'{seed}.jsonl').open('x') as fh:
        for i,r in enumerate(logs[size*block:size*(block+1)]):
            if first==23701 or replay:
                assert time.process_time()<360
            key = seed*1000+i
            assert key==r['key']
            rng = random.Random(key+(600000000 if paired else 500000000))
            raw = bytes(rng.choices(b'ab',k=70*64))
            inputs.extend(raw)
            bank = bytes.fromhex(r['bank'])
            models = dict(D=bytes(r['model']),T=bank,C=bytes(r['compiled']))
            if grouped:
                models.update(d=models["D"],c=models["C"],G=bank,J=bank)
            elif paired:
                models.update({k.lower():v for k,v in models.items()})
            else:
                models.update({k:bank for k in arms if k not in models})
            for k in arms:
                v = models[k]
                payload[k].extend(v)
            buf = (ct.c_uint8*64)()
            if repeat:
                assert first==23701 or replay
                rng = random.Random(key+700000000)
            order = rng.sample(arms,len(arms))
            samples,outputs = [],{}
            for j in range(len(arms)):
                for k in order[j:]+order[:j]:
                    arm,model = ord(k),models[k]
                    start = clock()
                    for _ in range(16):
                        if fn(arm,model,raw,buf): raise ValueError(k)
                    samples.append([k,clock()-start])
                    assert outputs.setdefault(k,list(buf))==list(buf)
            if grouped:
                assert all(outputs[x]==outputs[y] for x,y in ("GJ","Dd","Cc"))
            elif paired:
                assert all(outputs[k]==outputs[k.lower()] for k in 'DTC')
            else:
                assert all(outputs[arms[1]]==outputs[k] for k in arms[2:-1])
            for k,v in outputs.items():
                expected[k].extend(v)
            print(json.dumps(dict(key=key,samples=samples,outputs=outputs)),file=fh)
    peaks = []
    for j in range(3):
        for k in arms[j:]+arms[:j]:
            run = subprocess.run([sys.argv[3],k],input=payload[k]+inputs,capture_output=True,check=True)
            assert run.stdout==expected[k]
            peaks.append([k,int(run.stderr)])
    with (root/f'{seed}.peak').open('x') as fh:
        json.dump(peaks,fh)
