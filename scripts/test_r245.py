"""Check nested votes against scalar traversal and fixed-scale integer sums."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import library, m, scan

lib = library(sys.argv[2])
lib.verify245.argtypes = [ct.c_void_p,ct.c_char_p,ct.c_char_p,ct.c_int,ct.c_void_p]
lib.verify245.restype = None
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==768
for r,t in zip(rows,map(json.loads,open('results/r242/runs.jsonl')),strict=True):
    key = r['key']
    assert key==t['key']
    pool = scan(lib,t['trace'])
    extra = t['B']['trace']+(t['A']['trace'] if t['gate'] else [])
    questions = b''.join(bytes([len(m.WORDS[q]),y])+m.WORDS[q].encode().ljust(8,b' ') for q,y in extra)
    words = b''.join(bytes(random.Random(key+offset).choices(b'ab',k=n*70))
                     for offset,n in [(400000000,256),(500000000,64)])
    output = ct.create_string_buffer(260)
    lib.verify245(pool.ctypes.data,words,questions,len(extra),output)
    for j,cap in enumerate(('16','64','256','1024')):
        data = output.raw[65*j:65*j+65]
        assert data[:64].hex()==r[cap]['labels'] and data[64]==r[cap]['choice']
print('Verified 3072 teacher outputs and compilation choices')
