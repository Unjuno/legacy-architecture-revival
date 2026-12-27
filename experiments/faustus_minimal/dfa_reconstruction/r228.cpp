#include "r186.cpp"

// Score only the eight requested words. No full prediction matrix.
extern "C" int random228(int, const U *pool, Answer answer, int *trace, int *stats) {
    int loss[1024];
    for(int i=0;i<1024;i++) {
        const U *p=pool+12*i;
        if(p[0]>40 || p[11]>=32) return -1;
        for(int j=1;j<=10;j++) if(p[j]>=5) return -1;
        loss[i]=p[0];
    }
    for(int j=0;j<8;j++) {
        int q=trace[2*j];
        if(unsigned(q)>=511) return -2;
        int y=answer(q,j);
        if(unsigned(y)>1) return -3;
        trace[2*j+1]=y;
        int leading=1;
        while(2*leading<=q+1) leading*=2;
        for(int i=0;i<1024;i++) {
            const U *t=pool+12*i+1;
            int h=0;
            for(int bit=leading/2;bit;bit/=2) h=t[2*h+bool((q+1)&bit)];
            loss[i]+=((t[10]>>h)&1)!=y;
        }
    }
    stats[0]=0;
    stats[1]=8192;
    stats[2]=0;
    return int(std::min_element(loss,loss+1024)-loss);
}
