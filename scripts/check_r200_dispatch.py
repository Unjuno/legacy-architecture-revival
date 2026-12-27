"""Check both branches, tie labels and uneven weights on mixed words."""
import ctypes as ct
import sys

vote = ct.CDLL(sys.argv[1]).vote188
vote.argtypes = [ct.c_int, ct.c_char_p, ct.c_char_p, ct.c_void_p]
out = (ct.c_uint8*64)()
raw = (b'a'*70+b'b'*70)*32
cases = [0,0]
for n in range(1,7):
    for mask in range(1<<n):
        for weights in ([1]*n,[19]+[1]*(n-1),[19]*min(n,2)+[1]*max(0,n-2)):
            bits = [(mask>>j)&1 for j in range(n)]
            # Switch between state 0 and state 1 by the last input symbol.
            majority = int(2*weights[0]>sum(weights))
            bank = bytes([n,majority])
            for bit,w in zip(bits,weights):
                bank += bytes([0,1]*5+[1 if bit else 2])+w.to_bytes(8,'little')
            margin = sum(w*(2*b-1) for w,b in zip(weights,bits))
            first = int(margin>0) if margin else bits[0]
            for arm in ('TtAIPG' if sys.argv[2:]==['--r237'] else 'TtAIP' if sys.argv[2:]==['--r236'] else 'TtA'):
                assert vote(ord(arm),bank.ljust(306,b'\0'),raw,out)==0
                assert list(out)==[first,1-first]*32
            cases[majority]+=1
print('no majority, strict majority:',cases)
