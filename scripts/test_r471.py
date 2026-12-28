import unittest
from r471 import bind, recover, filter_orders, ORDERS, records


class Descriptor(unittest.TestCase):
    def test_invalid(self):
        for p,d in [([0,1,1],[1]*3),([0,1,3],[1]*3),([0,1,2],[1,1,0]),
                    ([0,1,2],[True,1,1]),([0,1],[1,1])]:
            with self.assertRaises(ValueError):
                bind((p,d))

    def test_contradiction(self):
        with self.assertRaises(ValueError):
            recover(lambda _:1,'direct')
        with self.assertRaises(ValueError):
            filter_orders(ORDERS,(0,0,0),2)

    def test_reordered_tie(self):
        run = bind(((2,0,1),(-1,1,1)))
        self.assertEqual(run(records([(3,4,1),(9,9,2),(3,4,1)])),'DRD')


if __name__=='__main__':
    unittest.main()
