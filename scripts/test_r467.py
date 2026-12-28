"""Small independent checks of the R467 optimized width rule and executor."""
import unittest
import numpy as np
from r467 import coefficients, fast, execute


def reference(a,b,price):
    rates = sorted([a/100]*64+[b/100]*16,reverse=True)
    live = []
    z,u = 1.,0.
    for j,p in enumerate(rates):
        live.append(u+(z if j<79 else 0))
        z,u = z*(1-p),u*(1-p)+z*p
    return min(range(1,17),key=lambda d:sum(
        live[j]*(min(d,80-j)+price/10) for j in range(0,80,d)))


class TestWidth(unittest.TestCase):
    def test_grid(self):
        x = np.array([(a,b,w) for a in [1,3,18,35] for b in [1,3,18,35]
                      for w in [1,10,30]],float)
        np.testing.assert_array_equal(fast(x,coefficients()),[reference(*row) for row in x])

    def test_certificates(self):
        # Earliest decisive prefixes are 79, 80, 2 and 80 respectively.
        tape = np.zeros((4,80),bool)
        tape[1,0] = True
        tape[2,:2] = True
        tape[3,[0,79]] = True
        for swapped in [False,True]:
            raw = np.roll(tape,-16,axis=1) if swapped else tape
            for width in range(1,17):
                n,r,y = execute(raw,np.full(4,swapped),np.full(4,width))
                rounds = np.ceil(np.array([79,80,2,80])/width)
                np.testing.assert_array_equal(r,rounds)
                np.testing.assert_array_equal(n,np.minimum(rounds*width,80))
                np.testing.assert_array_equal(y,[False,False,True,True])


if __name__=='__main__':
    unittest.main()
