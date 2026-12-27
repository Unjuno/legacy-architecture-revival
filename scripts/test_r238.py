"""Exercise the grouped single-table paths independently of stored tasks."""
import ctypes as ct
import random
import sys

vote = ct.CDLL(sys.argv[1]).vote188
vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
buf = (ct.c_uint8*64)()
rng = random.Random(23800)
for i in range(128):
    t = bytes(rng.choices(range(5),k=10)+[rng.randrange(32)])
    bank = (bytes([1,1])+t+(1).to_bytes(8,'little')).ljust(306,b'\0')
    raw = bytes(rng.choices(b'ab',k=4480))
    expected = []
    for offset in range(0,4480,70):
        h = 0
        for symbol in raw[offset:offset+70]:
            h = t[2*h+symbol-97]
        expected.append((t[10]>>h)&1)
    for a,model in [('c',t),('d',t),('J',bank)]:
        assert vote(ord(a),model,raw,buf)==0 and list(buf)==expected
        for j in (0,1,2,3,69,4479):
            assert vote(ord(a),model,raw[:j]+b'x'+raw[j+1:],buf)!=0
for j in range(11):
    bad = t[:j]+b'\xff'+t[j+1:]
    assert vote(ord('c'),bad,raw,buf)!=0
print('384 direct comparisons, 2304 invalid inputs, 11 malformed tables passed')
