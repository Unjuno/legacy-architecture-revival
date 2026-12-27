"""Benchmark dispatch and unconditional voting using the same packed teacher."""
import ctypes as ct
import json,random,subprocess,sys,time
from pathlib import Path

root = Path(sys.argv[1])
fn = ct.CDLL(sys.argv[2]).vote188
fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
logs = list(map(json.loads,(root/'acquired.jsonl').open()))
clock = time.perf_counter_ns
first = logs[0]['key']//1000
size = {18801:128,19601:128,19701:256,19801:256}[first]
arms = 'DTBC' if first==19801 else 'DTUC'
assert len(logs)==3*size
for block,seed in enumerate(range(first,first+3)):
    payload = {k:bytearray() for k in arms}
    expected = {k:bytearray() for k in payload}
    inputs = bytearray()
    with (root/f'{seed}.jsonl').open('x') as fh:
        for i,r in enumerate(logs[size*block:size*(block+1)]):
            key = seed*1000+i
            assert key==r['key']
            rng = random.Random(key+500000000)
            raw = bytes(rng.choices(b'ab',k=70*64))
            inputs.extend(raw)
            bank = bytes.fromhex(r['bank'])
            models = dict(D=bytes(r['model']),T=bank,C=bytes(r['compiled']),**{arms[2]:bank})
            for k,v in models.items():
                payload[k].extend(v)
            buf = (ct.c_uint8*64)()
            order = rng.sample(arms,4)
            samples,outputs = [],{}
            for j in range(4):
                for k in order[j:]+order[:j]:
                    arm,model = ord(k),models[k]
                    start = clock()
                    for _ in range(16):
                        if fn(arm,model,raw,buf): raise ValueError(k)
                    samples.append([k,clock()-start])
                    assert outputs.setdefault(k,list(buf))==list(buf)
            assert outputs['T']==outputs[arms[2]]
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
