"""Replay decoded IDs against WebNLG gold, without embedding caches or classifiers."""
from pathlib import Path
import sys
from r649 import schema,inventory,data
from check_r649 import read


def verify(source,cache):
    known,novel,_ = inventory(source,cache)
    names = sorted(schema(source))
    bank = known+names
    allowed = set(novel)
    truth = [set(row['labels']) for row in data(cache)[1]]
    base = read(650)['prior']
    hit = [{known[j] for j in row}==g for row,g in zip(base,truth,strict=True)]
    assert sum(hit)==267
    for section in read(651).values():
        for run in section['runs']:
            gains = losses = correct = accepted = 0
            for i,j in enumerate(run['best']):
                if j==-1:
                    continue
                assert j in section['unions'][i] and names[j] in allowed
                accepted += 1
                correct += names[j] in truth[i]
                v = {known[k] for k in base[i][:2]}|{names[j]}
                gains += v==truth[i] and not hit[i]
                losses += v!=truth[i] and hit[i]
            assert run['metrics']==[accepted,correct,267+gains-losses,gains,losses]
    for section in read(653).values():
        for run in section['runs']:
            for mode,sizes in [('fixed',list(map(len,base))),('sum',run['expanded']),('oracle',list(map(len,truth)))]:
                pred = [{bank[j] for j in row[:n]} for row,n in zip(run['top'],sizes,strict=True)]
                assert list(map(len,pred))==sizes
                assert all(j<190 or bank[j] in allowed for row in run['top'] for j in row)
                good = [a==b for a,b in zip(pred,truth,strict=True)]
                hits = sum(len(a&b) for a,b in zip(pred,truth))
                assert run[mode]==dict(exact=sum(good),gains=sum(a and not b for a,b in zip(good,hit)),
                     losses=sum(b and not a for a,b in zip(good,hit)),
                     f1=2*hits/(sum(map(len,pred))+sum(map(len,truth))),
                     emitted=sum(len(v&allowed) for v in pred),
                     novel_correct=sum(len(a&b&allowed) for a,b in zip(pred,truth)))
    print('Verified R651 and R653 decisions across both channel sets and five seeds')


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
