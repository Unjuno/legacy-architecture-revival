#include <algorithm>
#include <cstdlib>
#include <cstdint>

// Trusted, contiguous arrays from r302.py. Return index in supplied order.
extern "C" int score302(int prune,int n,int count,const uint8_t *votes,
                        const int64_t *weights,const int32_t *order,int32_t *stats) {
    if(n<1 || n>1024 || count<1 || count>511) return -1;
    int ids[1024],active=0,a=0,b=0;
    for(int i=0;i<n;i++) {
        if(weights[i]==19) ++a;
        else if(weights[i]==1) ++b;
        else if(weights[i]!=0) return -2;
        if(!prune || weights[i]) ids[active++]=i;
    }
    int total=19*a+b,lower=total;
    if(prune) {
        for(int i=0;i<=a;i++) {
            int j=std::clamp(total/2-19*i,0,b);
            lower=std::min(lower,std::abs(2*(19*i+j)-total));
        }
    }
    int best=total+1,pos=-1;
    for(int k=0;k<count;k++) {
        int q=order[k],yes=0;
        if(q<0 || q>=511) return -3;
        for(int j=0;j<active;j++) {
            int i=ids[j];
            yes+=weights[i]*votes[511*i+q];
        }
        int margin=std::abs(2*yes-total);
        if(margin<best) {
            best=margin;
            pos=k;
        }
        stats[0]=k+1;
        if(prune && best==lower) break;
    }
    stats[1]=active;
    return pos;
}
