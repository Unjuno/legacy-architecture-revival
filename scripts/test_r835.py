import unittest
from r835 import Snapshot, table, stage
from check_r835 import expected


class Versions(unittest.TestCase):
    def test_parallel_and_reversal(self):
        edge = ('I',False,2)
        skip = ('X',False,2)
        g = {0:[edge,edge],1:[edge],2:[]}
        o,q = {0:0,1:1},[(2,'Reference Resolution')]
        plan = Snapshot(g,table)
        versions = [(plan,True)]
        self.assertEqual(plan.run(o,q),[True])
        for j,e,answer in [(0,skip,True),(1,skip,False),(0,edge,True)]:
            g,delta = stage(g,[(0,j,e)])
            plan = plan.patch(delta)
            self.assertEqual(expected(g,o,q),[answer])
            versions.append((plan,answer))
            for saved,value in versions:
                self.assertEqual(saved.run(o,q),[value])
                self.assertEqual(saved.run({0:1,1:0},q),[value])

    def test_order(self):
        with self.assertRaises(ValueError):
            Snapshot({1:[],0:[]},table)


if __name__=='__main__':
    unittest.main()
