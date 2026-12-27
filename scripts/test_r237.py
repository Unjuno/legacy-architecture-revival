"""Compare all optimized votes with unconditional U on mixed random banks."""
import ctypes as ct
import random
import sys

vote = ct.CDLL(sys.argv[1]).vote188
vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
buf = (ct.c_uint8*64)()
rng = random.Random(23700)
for n in range(1,17):
    for trial in range(16):
        weights = sorted([19**rng.randint(0,12) for _ in range(n)],reverse=True)
        if trial%2:
            weights = [19**12]*n
        bank = bytes([n,2*weights[0]>sum(weights)])
        for w in weights:
            bank += bytes(rng.choices(range(5),k=10)+[rng.randrange(32)])+w.to_bytes(8,'little')
        bank = bank.ljust(306,b'\0')
        raw = bytes(rng.choices(b'ab',k=4480))
        assert vote(ord('U'),bank,raw,buf)==0
        expected = bytes(buf)
        for arm in 'IPAG':
            assert vote(ord(arm),bank,raw,buf)==0 and bytes(buf)==expected
        for pos in (0,1,69,4479):
            bad = raw[:pos]+b'x'+raw[pos+1:]
            assert vote(ord('G'),bank,bad,buf)!=0
print('256 mixed banks, 1024 vote comparisons and 1024 malformed inputs passed')
