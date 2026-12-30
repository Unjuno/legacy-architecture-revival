"""Check the depth-nine tree and any two-round witness using multiset inclusion."""
import json
from collections import Counter
from r743 import KEYS, BAGS, Path, sys, save

def verify(root):
    a,b,c = [json.loads((root/f'r{i}/report.json').read_text()) for i in range(747,750)]
    assert a['free']['status']=='FAIL' and b['lower'] and b['upper']==9
    assert sum(b['hist'].values())==89937 and b['feasible_count']==0
    witness = b['witness']
    depths = []
    for k,key in enumerate(KEYS):
        def answer(i):
            assert type(i) is int and 0<=i<len(BAGS)
            return str(int(Counter(key)<=Counter(BAGS[i])))
        bits = ''.join(map(answer,witness['first']))
        tree = witness['trees'][bits]
        while type(tree) is list:
            bits += answer(tree[0])
            tree = tree[1+int(bits[-1])]
        assert tree==k and bits==witness['logs'][k]
        depths.append(len(bits))
        if 'decoder' in c:
            prefix = ''.join(map(answer,c['first']))
            suffix = ''.join(map(answer,c['policy'][prefix]))
            assert len(prefix)==4 and len(suffix)==5 and c['decoder'][prefix+suffix]==k
    assert max(depths)==9
    print(Counter(depths),sum(depths)/35,c['status'])

if __name__=='__main__':
    verify(Path(sys.argv[1]))
