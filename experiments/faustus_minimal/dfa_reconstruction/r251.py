"""Fresh words for frozen tasks whose narrow teacher still needs a vote."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

clock = time.perf_counter_ns
routes = dict(g=ord('G'),j=ord('J'),w=ord('c'),d=ord('d'))


def scalar(t,word):
    state = 0
    for symbol in word:
        state = t[2*state+symbol-97]
    return (t[10]>>state)&1


def measure(fn,row,gold):
    key = row['key']
    models = {k:bytes.fromhex(row['model'][k]) for k in 'jwd'}
    bank = models['g'] = models['j']
    n = int.from_bytes(bank[:2],'little')
    if n==0:
        assert len(bank)==13 and bank[2:]==models['d']==models['w']
        tables,weights = [bank[2:]],[1]
    else:
        assert 1<=n<=16 and len(bank)==10+19*n
        tables = [bank[i:i+11] for i in range(10,len(bank),19)]
        weights = [int.from_bytes(bank[i+11:i+19],'little') for i in range(10,len(bank),19)]
        assert tables[0]==models['d'] and models['w'] in tables
        assert sum(weights)==int.from_bytes(bank[2:10],'little')
    raw = bytes(random.Random(key+900000000).choices(b'ab',k=1024*70))
    words = [raw[i:i+70] for i in range(0,len(raw),70)]
    truth = bytes(scalar(gold[0]+[gold[1]],word) for word in words)
    predictions = [bytes(scalar(t,word) for word in words) for t in tables]
    margins = [sum(w if v else -w for w,v in zip(weights,col)) for col in zip(*predictions)]
    vote = bytes(v>0 if v else p for v,p in zip(margins,predictions[0]))
    expected = dict(j=vote,g=vote,w=predictions[tables.index(models['w'])],d=predictions[0])
    rng = random.Random(key+910000000)
    samples = []
    buf = (ct.c_uint8*64)()
    for batch in range(16):
        data = raw[4480*batch:4480*(batch+1)]
        order = rng.sample('gjwd',4)
        for j in range(4):
            for k in order[j:]+order[:j]:
                code,model = routes[k],models[k]
                start = clock()
                for _ in range(16):
                    if fn(code,model,data,buf):
                        raise ValueError(key)
                samples.append((k,clock()-start))
                assert bytes(buf)==expected[k][64*batch:64*(batch+1)]
    return dict(key=key,samples=samples,truth=truth.hex(),
                labels={k:expected[k].hex() for k in 'jwd'},compile_ns=row['w_ns'],
                candidate_correct=[sum(x==y for x,y in zip(p,truth)) for p in predictions])


def main(root,path):
    fn = ct.CDLL(path).vote188
    fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    root.mkdir()
    same = []
    with open('results/r250/inputs.jsonl') as f, open('results/r249/tasks/runs.jsonl') as g, (root/'runs.jsonl').open('x') as out:
        for r,t in zip(map(json.loads,f),map(json.loads,g),strict=True):
            assert r['key']==t['key']
            bank = bytes.fromhex(r['model']['j'])
            if bank[:2]==bytes(2):
                assert len(bank)==13 and bank[2:].hex()==r['model']['w']==r['model']['d']
                same.append(r['key'])
            else:
                print(json.dumps(measure(fn,r,t['gold'])),file=out,flush=True)
            assert time.process_time()<360
    assert len(same)==708
    cpu = next(x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name'))
    meta = dict(cpu=cpu,python=sys.version,compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0],
                cpu_s=time.process_time(),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                identical_keys=same)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
