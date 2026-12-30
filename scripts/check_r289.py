"""Scalar oracle for all stream positions on a stratified model sample."""
import ctypes as ct
import json
import random
import sys


def predict(table, word):
    state = 0
    for symbol in word:
        state = table[2*state+symbol-97]
    return (table[10] >> state) & 1


def unpack(model):
    if len(model) == 11:
        return [(model,1)]
    if model[:2] == bytes(2):
        return [(model[2:],1)]
    return [(model[i:i+11],int.from_bytes(model[i+11:i+19],'little'))
            for i in range(10,len(model),19)]


def vote(bank, word):
    margin = sum(weight*(2*predict(table,word)-1) for table,weight in bank)
    return int(margin>0) if margin else predict(bank[0][0],word)


fn = ct.CDLL(sys.argv[1]).stream289
fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
buf = (ct.c_uint8*1024)()
count = 0
with open('results/r287/inputs.jsonl') as src:
    for i,row in enumerate(map(json.loads,src)):
        if i%96:
            continue
        rng = random.Random(row['key']+900000000)
        raw = bytes(97+(v%2) for v in rng.randbytes(71680))
        for source,arm in zip('Jjcw','JJcc'):
            model = bytes.fromhex(row['model'][source])
            bank = unpack(model)
            assert fn(ord(arm),model,raw,buf)==0
            assert list(buf)==[vote(bank,raw[j:j+70]) for j in range(0,len(raw),70)]
            count += len(buf)
for i in range(16):
    j = (i+1)*4480-1
    assert fn(ord('c'),model,raw[:j]+b'x'+raw[j+1:],buf)!=0
assert count==98304
print(count,'scalar labels and 16 malformed batches passed')
