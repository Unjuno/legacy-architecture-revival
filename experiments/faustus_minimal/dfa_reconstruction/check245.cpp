// Independent scalar replay of each vote, including majority shortcuts.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
using Byte = unsigned char;

static int accept(const Byte *model, const Byte *word, int length) {
    int state=0;
    for (int i=0;i<length;i++) state=model[2*state+word[i]-'a'];
    return (model[10]>>state)&1;
}

extern "C" void verify245(const Byte pool[1024][12], const Byte *words,
                          const Byte *questions, int count, Byte *out) {
    std::array<int,1024> ids{},loss{};
    std::iota(ids.begin(),ids.end(),0);
    for (int k:ids) {
        loss[k]=pool[k][0];
        for(int q=0;q<count;q++) {
            const Byte *p=questions+10*q;
            loss[k]+=accept(pool[k]+1,p+2,p[0])!=p[1];
        }
    }
    std::stable_sort(ids.begin(),ids.end(),[&](int a,int b){return loss[a]<loss[b];});
    std::array<int,4> caps{16,64,256,1024};
    std::array<std::array<int,16>,4> errors{};
    std::array<int64_t,13> powers{1};
    for(int k=1;k<=12;k++) powers[k]=19*powers[k-1];
    for(int j=0;j<320;j++) {
        int64_t score=0;
        int c=0, first[16]={};
        for(int i=0;i<1024;i++) {
            int k=ids[i], gap=loss[k]-loss[ids[0]];
            if(gap<=12) {
                int bit=accept(pool[k]+1,words+70*j,70);
                if(i<16) first[i]=bit;
                score+=(2*bit-1)*powers[12-gap];
            }
            if(i+1==caps[c]) {
                int y=score==0 ? first[0] : score>0;
                if(j<256) {
                    for(int t=0;t<16;t++) errors[c][t]+=first[t]!=y;
                } else out[65*c+j-256]=y;
                c++;
            }
        }
    }
    for(int c=0;c<4;c++) {
        auto &v=errors[c];
        out[65*c+64]=std::min_element(v.begin(),v.end())-v.begin();
    }
}
