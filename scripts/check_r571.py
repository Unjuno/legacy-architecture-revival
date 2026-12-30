"""Independently score words, verify mask truth, trees and execution logs."""
from pathlib import Path
import sys,json,random
import numpy as np
from r571 import compact,setup,summary,draw,arms


def truth():
    ctx = setup()
    orders = np.array(ctx[0])
    ranks = orders.argsort(axis=1)
    assert len(set(ctx[0]))==2520 and (ranks[:,::2]<ranks[:,1::2]).all()
    scores = ((np.arange(256)[:,None]>>np.arange(8))&1) @ (1<<(7-ranks)).T
    for c in [ctx,compact(),compact(True)]:
        assert c[1:4]==ctx[1:4]
        for x in range(256):
            bits = np.packbits(scores[x]>scores,axis=1,bitorder='little')
            assert all(c[4][x][v]==int.from_bytes(b,'little') for v,b in enumerate(bits))
    return scores,ranks,ctx[1]


def verify(tree,ids,gold,ranks,pairs):
    assert len(ids)
    if type(tree) is int:
        assert (gold[ids]==tree).all()
        return
    q,a,b = tree
    assert type(q) is int and 0<=q<len(pairs)
    i,j = pairs[q]
    left = ranks[ids,i]<ranks[ids,j]
    verify(a,ids[left],gold,ranks,pairs)
    verify(b,ids[~left],gold,ranks,pairs)


if __name__=='__main__':
    root = Path(sys.argv[1])
    scores,ranks,pairs = truth()
    blocks = [json.loads((root/f'block{i}.json').read_text()) for i in range(8)]
    data = list(draw(571))[128:]
    for i,b in enumerate(blocks):
        assert list(b)==random.Random(57100+i).sample(arms,3)
        for m in arms:
            assert b[m]['peak']>=b[m]['before'] and len(b[m]['rows'])==64
        for k,(seed,j,g) in enumerate(data[i*64:i*64+64]):
            gold = np.array(g)[scores[g].argmax(axis=0)]
            ks = random.Random(f'{seed}/{j}').sample(range(2520),90)
            tree = b['original']['rows'][k]['tree']
            verify(tree,np.arange(2520),gold,ranks,pairs)
            for m in arms:
                r = b[m]['rows'][k]
                assert r['tree']==tree and r['answers']==gold[ks].tolist()
    assert summary(blocks)==json.loads((root/'report.json').read_text())
    print('3 x 65536 masks, 1536 trees verified')
