"""Check the direct list boundary including malformed late words."""
import ctypes as ct
import sys

fn = ct.PyDLL(sys.argv[1]).direct290
fn.argtypes = [ct.c_int,ct.c_char_p,ct.py_object,ct.c_void_p]
out = (ct.c_uint8*1024)()
model = bytes([0,1]*5+[2])
words = [b'a'*69+bytes([97+i%2]) for i in range(1024)]
cases = 0
for arm in b'cGJ':
    table = model if arm==99 else bytes(2)+model
    assert fn(arm,table,words,out)==0
    assert bytes(out)==bytes([0,1])*512
    for bad in [words[:-1],words+[words[0]],tuple(words),None]:
        assert fn(arm,table,bad,out)==-3
        cases += 1
    for index in [0,63,64,1023]:
        for value,status in [(b'b'*69,-3),(b'a'*71,-3),('a'*70,-3),
                             (bytearray(70),-3),(b'b'*69+b'x',-2)]:
            bad = words.copy()
            bad[index] = value
            assert fn(arm,table,bad,out)==status
            cases += 1
print(cases,'list and word rejection checks passed')
