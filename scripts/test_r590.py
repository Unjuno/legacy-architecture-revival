"""Ensure early reservation preserves the earliest witness under reconvergence."""
import unittest
from r590 import factory,measure
from r585 import prepare
from r585 import bind


class Discovery(unittest.TestCase):
    def test_paths(self):
        edges = [('root','I',False,x) for x in ('b','a','b')]
        edges += [(u,'D',False,'join') for u in ('a','b','join')]
        origins = {0:'root',1:'root'}
        tape = edges,[origins,origins],[[],[('b',0,('X',False,'join'))]]
        late,reference = measure(tape,'late')
        for mode in ('early','split'):
            counts,out = measure(tape,mode)
            self.assertEqual(out,reference)
            self.assertEqual(counts[0][0],8)
            self.assertLess(counts[0][0],late[0][0])
            for k,node in enumerate(('b','a')):
                entries = dict(out[k][0])['join']
                self.assertEqual([m for m,_,_ in entries],[0,1])
                self.assertTrue(all(path==('root',node,'join') for _,_,path in entries))

    def test_distinct_states(self):
        edges = [(0,'I',False,0),(0,'S',False,0),(0,'C',False,0),(0,'D',False,0)]
        graph = prepare(edges)
        for mode in ('early','split'):
            for origins in ({},{0:0},{1:1}):
                self.assertEqual(factory(graph,mode)(origins),bind(graph,'stock')(origins))


if __name__=='__main__':
    unittest.main()
