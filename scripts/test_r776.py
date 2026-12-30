"""Exhaustive index checks and completion edge cases."""
import unittest
from itertools import combinations
from r776 import prepare, index_pairs, finish_factory
from r769 import pairs
from check_r755 import keys, hits


class IndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        support = prepare()
        cls.bits = [sum(1<<i for i in row) for row in support]
        cls.panels,cls.cover = index_pairs(support)
        cls.finish = staticmethod(finish_factory(cls.panels,cls.cover))

    def test_all_pair_rows(self):
        self.assertEqual(self.panels,list(combinations(range(126),2)))
        for j,(a,b) in enumerate(pairs):
            cut = [int((keys[a] in h)!=(keys[b] in h)) for h in hits]
            expected = sum(1<<i for i,(x,y) in enumerate(self.panels) if cut[x] or cut[y])
            self.assertEqual(self.cover[j],expected)

    def test_single_probe_avoids_redundancy(self):
        for j in range(len(pairs)):
            panel = self.finish(1<<j,2,None)
            self.assertEqual(len(panel),1)
            self.assertTrue(self.bits[j]>>panel[0]&1)

    def test_impossible(self):
        self.assertIsNone(self.finish((1<<len(pairs))-1,2,None))


if __name__=='__main__':
    unittest.main()
