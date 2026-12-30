#include "r228.cpp"

// Four additional observations. The input losses are copied out after updating.
extern "C" int extend240(int mode,const U *pool,Answer answer,int *trace,int *stats,U *updated) {
    switch(mode) {
        case 'B': return run<true,4,40>(pool,answer,trace,stats,updated);
        case 'A': return run<true,4,44>(pool,answer,trace,stats,updated);
        case 'X': return run<true,4,44,true>(pool,answer,trace,stats,updated);
        case 'W': return run<true,4,44,true,false,-1,false>(pool,answer,trace,stats,updated);
        case 'R': {
            for(int i=0;i<1024;i++) {
                if(pool[12*i]>44 || pool[12*i+11]>=32) return -1;
                for(int j=1;j<=10;j++) if(pool[12*i+j]>=5) return -1;
                updated[i]=pool[12*i];
            }
            for(int j=0;j<4;j++) {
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
                    updated[i]+=((t[10]>>h)&1)!=y;
                }
            }
            return int(std::min_element(updated,updated+1024)-updated);
        }
        default: return -4;
    }
}
