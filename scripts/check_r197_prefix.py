"""Check equality boundaries, then compare actual call counts to independent replay."""
import ctypes as ct
import json
import random
import sys
from pathlib import Path

root = Path(sys.argv[1])
prefix = ct.CDLL(sys.argv[2]).prefix197
prefix.argtypes = [ct.c_char_p, ct.c_char_p, ct.c_void_p]
out = (ct.c_uint8*64)()


def constant_tests(bits, expected, count):
    # Synthetic constant tables isolate tie resolution from the target grammar.
    slot = lambda bit: bytes(10)+bytes([bit])+(1).to_bytes(8, 'little')
    bank = bytes([len(bits), 0])+b''.join(map(slot,bits))
    assert prefix(bank.ljust(306,b'\0'),b'a'*4480,out)==count
    assert list(out)==[expected]*64


for first in (0,1):
    constant_tests([first,1-first],first,1)
    constant_tests([first,first,1-first,1-first],first,2)
    constant_tests([first,1-first,1-first,first],first,4)
    constant_tests([first,1-first,1-first,1-first],1-first,4)

logs = list(map(json.loads,(root/'acquired.jsonl').open()))
scores = list(map(json.loads,(root/'scores.jsonl').open()))
assert len(logs)==len(scores)==768
for i,(log,score) in enumerate(zip(logs,scores)):
    if i%256==0:
        tests = list(map(json.loads,(root/f'{19701+i//256}.jsonl').open()))
    test = tests[i%256]
    assert log['key']==score['key']==test['key']
    raw = bytes(random.Random(log['key']+500000000).choices(b'ab',k=4480))
    assert prefix(bytes.fromhex(log['bank']),raw,out)==score['prefix']
    assert list(out)==test['outputs']['U']
print('8 tie tests and 768 native prefixes verified')
