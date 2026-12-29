"""Mutation fixtures beyond the random replacement benchmark."""
import unittest
from r585 import bind,propose_collisions
from r586 import methods,factory


class Changes(unittest.TestCase):
    def test_updates(self):
        for name in methods[1:]:
            with self.subTest(name=name):
                graph = {'a':[('I',False,'b')],'z':[('I',False,'b')]}
                origins = {'m':'a','n':'z'}
                search = factory(graph,name)
                def check():
                    current = search(origins)
                    reference = bind(graph,'stock')(origins)
                    self.assertEqual(list(current.items()),list(reference.items()))
                    self.assertEqual(propose_collisions(current),propose_collisions(reference))
                check()
                # b was reached and empty. Add a cycle and duplicate links.
                graph['b'] = [('D',False,'b'),('D',False,'c'),('D',False,'c')]
                search.invalidate(['b'])
                check()
                graph['a'].append(('I',False,'c'))
                graph['b'].clear()
                search.invalidate({'a','b'})
                check()
                del graph['a']
                search.invalidate(['a'])
                check()
                graph.clear()
                search.invalidate()
                check()
                graph['z'] = [('F',True,'a')]
                graph['a'] = [('S',True,'b')]
                graph['b'] = [('I',False,'z')]
                search.invalidate()
                check()


if __name__=='__main__':
    unittest.main()
