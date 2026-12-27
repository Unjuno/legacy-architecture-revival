"""Compare native per-word termination to independent vote completion bounds."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys

root = Path(sys.argv[1])
fn = ct.CDLL(sys.argv[2]).count198
fn.argtypes = [ct.c_char_p, ct.c_char_p, ct.c_void_p, ct.c_void_p]
out, depths = (ct.c_uint8*64)(), (ct.c_uint8*64)()


def run(bank, raw):
    ct.memset(depths,0,64)
    assert fn(bank,raw,out,depths)==0
    assert min(depths)>0


# Exhaustive small equal-weight banks test both possible tie labels.
for n in range(1,9):
    for mask in range(1<<n):
        bits = [(mask>>j)&1 for j in range(n)]
        def decide(yes):
            return bits[0] if 2*yes==n else int(2*yes>n)
        bank = bytes([n,0])+b''.join(bytes(10)+bytes([b])+(1).to_bytes(8,'little') for b in bits)
        run(bank.ljust(306,b'\0'), b'a'*4480)
        stop = next(j for j in range(1,n+1)
                    if decide(sum(bits[:j]))==decide(sum(bits[:j])+n-j))
        assert list(out)==[decide(sum(bits))]*64 and list(depths)==[stop]*64

logs = list(map(json.loads,(root/'acquired.jsonl').open()))
rows = list(map(json.loads,(root/'scores.jsonl').open()))
assert len(logs)==len(rows)==768
for i,(log,row) in enumerate(zip(logs,rows)):
    if i%256==0:
        tests = list(map(json.loads,(root/f'{19801+i//256}.jsonl').open()))
    test = tests[i%256]
    assert log['key']==row['key']==test['key']
    raw = bytes(random.Random(log['key']+500000000).choices(b'ab',k=4480))
    run(bytes.fromhex(log['bank']),raw)
    assert list(depths)==row['depths'] and list(out)==test['outputs']['B']

report = {}
for label, subset in [('overall',rows),('ambiguous',[r for r in rows if not r['dominant']])]:
    report[label] = dict(tasks=len(subset), word_calls=sum(sum(r['depths']) for r in subset),
                         batch_calls=sum(r['prefix']*64 for r in subset),
                         full_calls=sum(r['n']*64 for r in subset),
                         **{k:dict(accuracy=sum(r[k][0] for r in subset)/len(subset),
                                   mean_us=sum(r[k][1] for r in subset)/len(subset)/1000)
                            for k in 'DTBC'})
with (root/'depths.json').open('x') as f:
    json.dump(report,f,indent=2)
