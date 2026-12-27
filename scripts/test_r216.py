"""Regression checks for one-word tie selection, independent of the sampler."""
import itertools
import sys
import unittest

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r215 import separate, predict


def chain(mask):
    return [k for j in range(5) for k in (j,min(j+1,4))]+[mask]


class TestSeparator(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(separate(chain(1),chain(2)),0)

    def test_equivalent(self):
        with self.assertRaises(ValueError):
            separate(chain(1),chain(1))

    def test_first_difference(self):
        for a,b in itertools.combinations(range(32),2):
            # Each one advances a state. The first differing mask bit
            # determines the minimum number of ones in any separator.
            k = min(i for i in range(5) if ((a^b)>>i)&1)
            word = separate(chain(a),chain(b))
            self.assertEqual(word,2**(k+1)-2)
            self.assertNotEqual(predict(chain(a),word),predict(chain(b),word))

    def test_reversed_edges(self):
        a,b = chain(0),chain(16)
        for row in (a,b):
            row[:10:2],row[1:10:2] = row[1:10:2],row[:10:2]
        self.assertEqual(separate(a,b),15)


if __name__=='__main__':
    unittest.main()
