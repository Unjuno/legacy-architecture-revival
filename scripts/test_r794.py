"""Ordered path parity including marker aliases and repeated witnesses."""
import unittest
from r794 import (FIELDS,compile_stream,acquire,events,project_stream,random)
from r787 import propose_collisions,SHAPES


from experiments.faustus_minimal.collision_stream import compile_records,dictionaries


class StreamTest(unittest.TestCase):
    def test_order_and_projection(self):
        rng = random.Random(794)
        table = acquire()
        for _ in range(500):
            accepted = {j:[(rng.randrange(4),rng.choice(SHAPES),(j,k))
                           for k in range(rng.randrange(25))] for j in range(4)}
            expected = propose_collisions(accepted)
            nested = compile_records(table)(accepted)
            self.assertEqual(dictionaries(nested),expected)
            flat = compile_records(table,nested=False)(accepted)
            self.assertEqual([dict(zip(FIELDS,row,strict=True)) for row in flat],expected)
            for tuples in (True,False):
                it = compile_stream(iter(table),tuples=tuples)(accepted)
                self.assertIs(iter(it),it)
                rows = [dict(zip(FIELDS,x,strict=True)) for x in it] if tuples else list(it)
                self.assertEqual(rows,expected)
                self.assertEqual(project_stream(table,tuples=tuples)(accepted),events(expected))

    def test_duplicate_rule(self):
        with self.assertRaises(ValueError):
            compile_stream(acquire()*2)


if __name__=='__main__':
    unittest.main()
