#include "r186.cpp"

using Stop275 = int (*)(const U*,int);

extern "C" int ask275(const U *pool,Answer answer,Stop275 stop,int *trace) {
    Row rows[256];
    U loss[256];
    for(int i=0;i<256;i++) {
        const U *p=pool+12*i;
        if(p[0]>48 || p[11]>=32) return -1;
        for(int k=1;k<=10;k++) if(p[k]>=5) return -1;
        loss[i]=p[0];
    }
    auto bounds=std::minmax_element(loss,loss+256);
    // At most three prior answers at the last scoring step.
    // 256 * 19^26 fits a signed 128-bit accumulator.
    if(*bounds.second-*bounds.first>23) return -2;
    using Wide=__int128_t;
    Wide power[27]={1};
    for(int i=1;i<=26;i++) power[i]=19*power[i-1];
    for(int j=0;j<4;j++) {
        if(stop(loss,4-j)) return j;
        int hi=*std::max_element(loss,loss+256);
        Wide margin[511]={};
        for(int i=0;i<256;i++) {
            if(!j) expand(pool+12*i+1,rows[i]);
            Wide w=power[hi-loss[i]];
            for(int q=0;q<511;q++) margin[q]+=rows[i][q]?w:-w;
        }
        int q=0;
        for(int k=0;k<511;k++) {
            if(margin[k]<0) margin[k]=-margin[k];
            if(margin[k]<margin[q]) q=k;
        }
        int y=answer(q,j);
        if(unsigned(y)>1) return -3;
        trace[2*j]=q;
        trace[2*j+1]=y;
        for(int i=0;i<256;i++) loss[i]+=rows[i][q]!=y;
    }
    return 4;
}
