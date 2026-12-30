"""Check all 16 candidates against scalar signed sums."""
from test_r277 import audit


def check(r,tables,costs,score):
    for arm,k in [('raw',0),('penalty',1)]:
        best = max(range(16),key=lambda i:score(tables[i])-k*costs[i])
        assert tables[best].hex()==r['arms'][arm]['table']


if __name__=='__main__':
    audit(27801,('r277',),check)
