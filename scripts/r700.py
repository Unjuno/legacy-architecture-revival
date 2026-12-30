"""Enumerate conditional error risks using products of independent binomials."""
from math import comb,fsum
from pathlib import Path
import sys
from r699 import CHANNELS,REGIMES,fits,route,save


def risk(seed,k,size):
    w = fits(seed)
    n = size//2
    def pmf(p):
        return [comb(n,i)*p**i*(1-p)**(n-i) for i in range(n+1)]
    miss,alarm = map(pmf,CHANNELS[REGIMES[k]])
    mass = [[],[]]
    for i,p in enumerate(miss):
        for j,q in enumerate(alarm):
            for current in (0,1):
                mass[current].append((route(w,n,i,j,current)!=k)*p*q)
    assert abs(fsum(miss)*fsum(alarm)-1)<1e-12
    return [fsum(mass[k]),fsum(mass[1-k])]


if __name__=='__main__':
    result = {}
    for size in (8,32,128):
        rows = [risk(s,k,size) for s in range(69901,69906) for k in range(2)]
        result[str(size)] = rows
        print(size,min(map(min,rows)),max(map(max,rows)))
    result['status'] = 'PASS' if max(map(max,result['32']))<=.05 else 'FAIL'
    save(Path(sys.argv[1]),result)
