// Direct expected number correct under the two possible noisy replies.
// Fixed dimensions: 256 candidates, 511 queries, 64 probes.
#include <algorithm>
#include <cstdint>
using I = __int128;
using B = uint8_t;

extern "C" int check255(const B *loss,const B *queries,const B *probes,uint64_t *out) {
    int worst=*std::max_element(loss,loss+256);
    I w[256],total=0,prior[64]={};
    for(int i=0;i<256;i++) {
        if(worst-loss[i]>22) return -1;
        w[i]=1;
        for(int k=loss[i];k<worst;k++) w[i]*=19;
        total+=w[i];
        for(int p=0;p<64;p++) if(probes[64*i+p]) prior[p]+=w[i];
    }
    I best=-1,imbalance=0;
    int index=-1,ties=0;
    for(int q=0;q<511;q++) {
        I joint[64]={},yes=0;
        for(int i=0;i<256;i++) if(queries[511*i+q]) {
            yes+=w[i];
            for(int p=0;p<64;p++) if(probes[64*i+p]) joint[p]+=w[i];
        }
        I delta=0;
        for(int p=0;p<64;p++) {
            I pos=prior[p]+18*joint[p];
            I neg=19*prior[p]-18*joint[p];
            delta+=std::max(pos,total+18*yes-pos)+std::max(neg,19*total-18*yes-neg)
                -20*std::max(prior[p],total-prior[p]);
        }
        I margin=std::max(total-2*yes,2*yes-total);
        if(delta>best) ties=0;
        if(delta>=best) ties++;
        if(delta>best || (delta==best && margin<imbalance)) {
            index=q;
            imbalance=margin;
            best=delta;
        }
    }
    out[0]=best; out[1]=best>>64;
    out[2]=imbalance; out[3]=imbalance>>64; out[4]=ties;
    return index;
}
