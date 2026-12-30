"""Exercise ordered duplicates, all directed labels and repeated slot changes."""
import unittest
from r588 import factory
from r585 import bind,propose_collisions
from experiments.faustus_minimal.marker_states import TRANSITIONS


class Replacements(unittest.TestCase):
    modes = ('evict','patch','mask')

    def test_duplicate_slots(self):
        for mode in self.modes:
            with self.subTest(mode=mode):
                graph = {'s':[('I',False,'a'),('I',False,'b'),('I',False,'a')],
                         'a':[('D',False,'c')],'b':[('D',False,'c')]}
                origins = {'left':'s','right':'a'}
                search = factory(graph,mode)
                search.replace('a',0,('D',False,'c'))
                def check():
                    got = search(origins)
                    expected = bind(graph,'stock')(origins)
                    self.assertEqual(list(got.items()),list(expected.items()))
                    self.assertEqual(propose_collisions(got),propose_collisions(expected))
                    return got['c'][0][-1]
                self.assertEqual(check(),('s','a','c'))
                search.replace('s',0,('X',True,'a'))
                self.assertEqual(check(),('s','b','c'))
                search.replace('s',0,('I',False,'a'))
                self.assertEqual(check(),('s','a','c'))
                for k in (-1,3):
                    with self.assertRaises(IndexError):
                        search.replace('s',k,('D',False,'c'))
                check()

    def test_high_slot_and_target_changes(self):
        for mode in self.modes:
            graph = {'u':[('X',False,'t') for _ in range(513)]}
            origins = {'x':'u','y':'u'}
            search = factory(graph,mode)
            search(origins)
            for i in [512,255,63,31,0,32,64,256,511]:
                for label,v in [('I','a'),('I','b'),('D','a'),('I',str(i))]:
                    search.replace('u',i,(label,False,v))
                    gold = bind(graph,'stock')(origins)
                    self.assertEqual(list(search(origins).items()),list(gold.items()))

    def test_all_labels(self):
        labels = sorted({edge for _,edge in TRANSITIONS}|{('X',False)})
        for mode in self.modes:
            g = {'s':[(a,b,'s') for a,b in labels]*3}
            fn = factory(g,mode)
            origins = {'x':'s','y':'s'}
            fn(origins)
            for i in range(len(labels)):
                for a,b in labels:
                    fn.replace('s',i,(a,b,'t'))
                    expected = bind(g,'stock')(origins)
                    self.assertEqual(list(fn(origins).items()),list(expected.items()))


if __name__=='__main__':
    unittest.main()
