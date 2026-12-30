"""Exhaust constant votes, both signs of equality and invalid inputs."""
import ctypes as ct
import itertools
import struct
import sys

fn = ct.CDLL(sys.argv[1]).vote188
fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
out = (ct.c_uint8*64)()
raw = b'ab'*2240
cases = 0
for n in range(2,7):
    for weights in itertools.combinations_with_replacement((1,2,3),n):
        for bits in itertools.product((0,1),repeat=n):
            bank = struct.pack('<HQ',n,sum(weights))
            margin = 0
            for b,w in zip(bits,reversed(weights)):
                bank += bytes(10)+bytes([b])+struct.pack('<Q',w)
                margin += (2*b-1)*w
            expected = bits[0] if margin==0 else int(margin>0)
            for arm in b'GJ':
                assert fn(arm,bank,raw,out)==0 and list(out)==[expected]*64
                cases += 1
for arm in b'GJ':
    for model in (bank,bytes(13)):
        for i in (0,1,69,70,4479):
            assert fn(arm,model,raw[:i]+b'x'+raw[i+1:],out)!=0
    for model in (b'\xff\xff',bank[:10]+b'\x05'+bank[11:],bytes(2)+b'\x05'+bytes(10)):
        assert fn(arm,model,raw,out)!=0
print(cases,'vote cases and 26 rejection cases passed')
