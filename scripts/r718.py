"""Exact collision search for the R717 sufficient-statistic conjecture."""
from itertools import combinations, product
from math import prod
from r707 import PAIRS,SELF,OTHER,Path,sys,save
from r709 import RATES

BAGS = list(combinations(range(5),3))[:8]


def evidence(bits):
    rows = []
    for miss,alarm in RATES:
        m,a = round(20*miss),round(20*alarm)
        assert m/20==miss and a/20==alarm
        rows.append([prod((20-m if y else m) if k in set(combinations(bag,2))
                          else (a if y else 20-a) for bag,y in zip(BAGS,bits))
                     for k in PAIRS])
    return rows


def weights(bits):
    result = []
    for row in evidence(bits):
        a,b = 2*sum(row[k] for k in SELF),sum(row[k] for k in OTHER)
        # Uniform mixing cancels the binomial coefficient in the beta integral.
        terms = [a**i*b**(32-i) for i in range(33)]
        s = sum((i+1)*t for i,t in enumerate(terms))
        d = sum((33-i)*t for i,t in enumerate(terms))
        result.append([2*s if k in SELF else d for k in range(15)])
    return result


def search(scale=None):
    panels = []
    for pos in combinations(range(8),3):
        bits = [int(i in pos) for i in range(8)]
        panels.append((bits,weights(bits)))
    for query in product(range(2),repeat=8):
        v = evidence(query)
        witnesses = []
        for bits,w in panels:
            scores = [sum(a[k]*b[k] for a,b in zip(v,w)) for k in range(15)]
            hi,second = sorted(scores,reverse=True)[:2]
            if hi==second or (scale and (hi-second)*scale < sum(scores)):
                continue
            k = scores.index(hi)
            if witnesses and k==witnesses[0]['key']:
                continue
            witnesses.append(dict(bits=bits,key=k,pair=list(PAIRS[k]),margin=str(hi-second),
                                  total=str(sum(scores))))
            if len(witnesses)==2:
                assert all(sum(x['bits'])==3 for x in witnesses)
                assert all(len(set(bag))==3 for bag in BAGS)
                return dict(status='PASS',bags=list(map(list,BAGS)),query=list(query),panels=witnesses)
    return dict(status='UNCERTAIN')


if __name__=='__main__':
    report = search()
    print(report['status'],report.get('query'),[(x['bits'],x['pair']) for x in report.get('panels',[])])
    save(Path(sys.argv[1])/'report.json',report)
    from r713 import mixture, LOG, np
    from r710 import dense
    replay = []
    for scale in (None,10000,1000000000):
        case = search(scale)
        for p in case.get('panels',[]):
            x = mixture(dense([list(zip(BAGS,p['bits']))]*32))
            v = np.exp(dense([list(zip(BAGS,case['query']))])[0]@LOG)
            s = np.array([row@(x[:5]/5 if i in SELF else x[5:10]/10)
                          for i,row in enumerate(v)])
            rounded = np.log(s).round(10)
            p['rounded_maxima'] = np.flatnonzero(rounded==rounded.max()).tolist()
            if scale:
                assert p['rounded_maxima']==[p['key']]
        replay.append(case)
        print(case['status'],[(p['bits'],p['pair'],p['rounded_maxima'],
                               int(p['margin'])/int(p['total'])) for p in case.get('panels',[])])
    save(Path(sys.argv[1])/"replay.json",replay[:2])
    save(Path(sys.argv[1])/"sensitivity.json",replay[2])
