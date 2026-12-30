#include "r225.cpp"

extern "C" int refresh230(int scalar,const int *trace,Byte *out,int *stats) {
    if(scalar) return transposed::scan222<false,false,false,48>(trace,out,stats);
    return transposed::scan222<true,true,false,48>(trace,out,stats);
}

// Apply observed answers without changing the original tie order.
extern "C" int update230(const int *trace,Byte *pool) {
    for(int j=0;j<8;j++) {
        int q=trace[2*j],y=trace[2*j+1];
        if(unsigned(q)>=511 || unsigned(y)>1) return -1;
        int leading=1;
        while(2*leading<=q+1) leading*=2;
        for(int i=0;i<1024;i++) {
            Byte *p=pool+12*i;
            int h=0;
            for(int bit=leading/2;bit;bit/=2) {
                h=p[1+2*h+bool((q+1)&bit)];
                if(h>=5) return -2;
            }
            p[0]+=((p[11]>>h)&1)!=y;
        }
    }
    return 0;
}
