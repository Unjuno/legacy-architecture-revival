"""Certificate uniqueness on the complete signed grammar."""
import unittest
from r472 import ORDERS, certificate


def outcome(rule,x):
    v = tuple(x[i]*d for i,d in zip(*rule))
    return v>(0,0,0)


class TestCertificate(unittest.TestCase):
    def test_unique(self):
        for proposed in ORDERS:
            *probes,tie = certificate(proposed)
            self.assertEqual(tie,(0,0,0))
            self.assertEqual(len(probes),3)
            self.assertEqual([o for o in ORDERS if all(outcome(o,x) for x in probes)],
                             [proposed])


if __name__=='__main__':
    unittest.main()
