#include "r350.cpp"

extern "C" int decode359(const int* trace,unsigned char* out,int* stats,const int* weights) {
    using namespace transposed;
    int n=scan222<true,true,false,36,Partial,true>(trace,out,stats,weights);
    if(n!=1024) return -1;
    // Restore the prefix-loss invariant required by lazy voting and selection.
    using Row=array<Byte,12>;
    array<Row,1024> rows;
    for(int i=0;i<n;i++) {
        auto& r=rows[i];
        copy_n(out+12*i,12,r.begin());
        r[0]=0;
        for(int j=0;j<36;j++) {
            int q=trace[2*j]+1,h=0;
            for(int bit=30-__builtin_clz(unsigned(q));bit>=0;--bit)
                h=r[1+2*h+((q>>bit)&1)];
            r[0]+=((r[11]>>h)&1)!=trace[2*j+1];
        }
    }
    sort(rows.begin(),rows.end());
    for(auto& r:rows) out=copy(r.begin(),r.end(),out);
    return n;
}
