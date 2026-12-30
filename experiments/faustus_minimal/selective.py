"""R841 specialization. Edge 01 unknown. Diagonals require degree >=2."""
from itertools import combinations, combinations_with_replacement

edges = list(combinations(range(5),2))
incident = [[i for i,e in enumerate(edges) if u in e] for u in range(5)]
queries = [tuple(dict.fromkeys(10+a if a==b else edges.index((a,b))
                              for a,b in combinations(t,2)))
           for t in combinations_with_replacement(range(5),3)]


def hit(x,q,bit):
    # A None means both truth values remain possible for this monotone OR.
    uncertain = False
    for k in queries[q]:
        if k<10:
            value = x[k] if k else bit
            if value:
                return True
            if value is None:
                uncertain = True
        else:
            node = k-10
            count = 0
            for i in incident[node]:
                if i:
                    count += x[i]
            if count>=2:
                return True
            if count==1 and node<2:
                if bit:
                    return True
                if bit is None:
                    uncertain = True
    return None if uncertain else False


def run(x,requests,read,key,selective):
    bit = None if selective else read(key)
    out = []
    for q in requests:
        result = hit(x,q,bit)
        if result is None:
            bit = read(key)
            result = bool(bit)
        out.append(result)
    return out
