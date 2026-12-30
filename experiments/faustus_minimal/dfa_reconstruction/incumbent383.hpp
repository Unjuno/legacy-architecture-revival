#pragma once
// Validate a canonical feasible table and derive its exact integer loss.
static int cost383(const Search& search,const Byte* row) {
    Search candidate;
    int seen=1;
    for(int k=0;k<10;k++) {
        int dest=row[1+k];
        if(k/2>=seen || dest>seen || dest>=5) return -1;
        candidate.t[k]=dest;
        seen=max(seen,dest+1);
    }
    int mask=row[11];
    if(seen!=5 || mask<1 || mask>30 || !candidate.minimal(mask)) return -1;
    int cost=0;
    for(int j=0;j<48;j++) {
        int q=search.q[j],h=0;
        for(int bit=30-__builtin_clz(unsigned(q));bit>=0;bit--)
            h=candidate.t[2*h+((q>>bit)&1)];
        if(((mask>>h)&1)!=search.y[j]) cost+=search.w[j];
    }
    return cost;
}
