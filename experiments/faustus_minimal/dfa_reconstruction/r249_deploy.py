"""Interleave both teacher widths, direct and compiled routes."""
import ctypes as ct
import json
from pathlib import Path
import random
import subprocess
import sys
import time

arms = 'GJgjdc'
route = dict(G='G',J='J',g='G',j='J',d='d',c='c',w='c')
source = dict(G='J',J='J',g='j',j='j',d='d',c='c',w='w')
clock = time.perf_counter_ns


def order(key,run,arms=arms):
    rng = random.Random(key+500000000)
    raw = bytes(rng.choices(b'ab',k=4480))
    if run:
        rng = random.Random(key+700000000)
    return raw,rng.sample(arms,len(arms))


def deploy(root,lib,peak,run,arms=arms,block=256):
    fn = ct.CDLL(lib).vote188
    fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    rows = list(map(json.loads,(root/'inputs.jsonl').open()))
    assert len(rows)==3*block
    with (root/f'run{run}.jsonl').open('x') as f:
        for start in range(0,len(rows),block):
            payload = {k:bytearray() for k in arms}
            expected = {k:bytearray() for k in arms}
            inputs = bytearray()
            for r in rows[start:start+block]:
                raw,seq = order(r['key'],run,arms)
                inputs.extend(raw)
                models = {k:bytes.fromhex(r['model'][source[k]]) for k in arms}
                for k in arms:
                    payload[k].extend(models[k])
                    expected[k].extend(bytes.fromhex(r['labels'][source[k]]))
                buf = (ct.c_uint8*64)()
                samples = []
                for j in range(len(arms)):
                    for k in seq[j:]+seq[:j]:
                        arm,model = ord(route[k]),models[k]
                        t = clock()
                        for _ in range(16):
                            if fn(arm,model,raw,buf):
                                raise ValueError(k)
                        samples.append([k,clock()-t])
                        assert bytes(buf).hex()==r['labels'][source[k]]
                print(json.dumps(dict(key=r['key'],samples=samples)),file=f)
                assert time.process_time()<360
            peaks = []
            for j in range(3):
                for k in arms[j:]+arms[:j]:
                    result = subprocess.run([peak,route[k]],input=payload[k]+inputs,capture_output=True,check=True)
                    assert result.stdout==expected[k]
                    peaks.append([k,int(result.stderr)])
            with (root/f"{rows[start]['key']//1000}.{run}.peak").open('x') as out:
                json.dump(peaks,out)


if __name__=='__main__':
    deploy(Path(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4]),arms+"w" if sys.argv[5:]==["--r250"] else arms)
