#include <cstdint>
extern "C" void losses(const uint8_t* bank,const int* trace,const int* w,int* loss) {
    for(int i=0;i<1024;i++) {
        auto t=bank+12*i+1;
        int cost=0;
        for(int j=0;j<48;j++) {
            int q=trace[2*j]+1,h=0,len=31-__builtin_clz(unsigned(q));
            for(int b=len-1;b>=0;b--) h=t[2*h+((q>>b)&1)];
            if(((t[10]>>h)&1)!=trace[2*j+1]) cost+=w[len];
        }
        loss[i]=cost;
    }
}
