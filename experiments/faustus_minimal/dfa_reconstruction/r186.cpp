#include <type_traits>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>

using U = uint8_t;
using Answer = int (*)(int,int);
using Row = std::array<U,511>;

// Input rows: observed loss, 10 state-major destinations, five-bit mask.
static void expand(const U *t, Row& votes) {
    U state[511];
    state[0]=0;
    for(int i=0;i<255;i++) {
        state[2*i+1]=t[2*state[i]];
        state[2*i+2]=t[2*state[i]+1];
    }
    for(int i=0;i<511;i++) votes[i]=(t[10]>>state[i])&1;
}

template<bool lazy,int steps=16,int initial=40,bool weighted=false,bool learned=false,int gate=-1,bool separate=true>
static int run(const U *pool,Answer answer,int *trace,int *stats,U *updated=nullptr,U *used=nullptr,const int *prior=nullptr) {
    constexpr int capacity=lazy ? 256 : 1024;
    Row rows[capacity];
    int filled=0, single=0, slot[1024], loss[1024];
    std::fill(slot,slot+1024,-1);
    auto cache=[&](int i) {
        if(slot[i]<0) {
            slot[i]=filled++;
            expand(pool+12*i+1,rows[slot[i]]);
        }
    };
    for(int i=0;i<1024;i++) {
        const U *p=pool+12*i;
        if(p[0]>initial || p[11]>=32) return -1;
        for(int j=1;j<=10;j++) if(p[j]>=5) return -1;
        loss[i]=p[0];
        if(!lazy) cache(i);
    }
    for(int step=0;step<steps;step++) {
        // Counting sort only the first 16 positions, retaining initial rank on ties.
        int start[initial+steps+1]={},top[16],offset=0;
        for(int x:loss) start[x]++;
        for(int& count:start) {
            int n=count;
            count=offset;
            offset+=n;
        }
        for(int i=0;i<1024;i++) {
            int pos=start[loss[i]]++;
            if(pos<16) top[pos]=i;
        }
        using Count = std::conditional_t<weighted, int64_t, int>;
        Count sum[511]={}, total=0;
        int rank=0;
        for(int i:top) {
            cache(i);
            const Row& row=rows[slot[i]];
            Count weight=1;
            if constexpr(learned) weight=prior[rank++];
            if constexpr(gate==1) {
                weight=prior[(loss[top[0]]==loss[top[1]] ? 32 : 16)+rank++];
            }
            if constexpr(gate==2) {
                if(loss[top[0]]!=loss[top[1]]) weight=prior[rank++];
            }
            if constexpr(weighted) {
                int excess=loss[i]-loss[top[0]];
                if(excess>12) weight=0;
                for(int j=excess;j<12;j++) weight*=19;
            }
            if constexpr(gate==3) {
                if(loss[top[0]]==loss[top[1]]) weight=1;
            }
            total+=weight;
            for(int q=0;q<511;q++) sum[q]+=weight*row[q];
        }
        Count best=total+1;
        int word=-1;
        for(int q=0;q<511;q++) {
            if(separate && rows[slot[top[0]]][q]==rows[slot[top[1]]][q]) continue;
            Count gap=std::abs(2*sum[q]-total);
            if(gap<best || (used && gap==best && used[word] && !used[q])) {best=gap; word=q;}
        }
        if(word<0) return -2;
        if(used) used[word]=1;
        int y=answer(word,step);
        if(unsigned(y)>1) return -3;
        trace[2*step]=word;
        trace[2*step+1]=y;
        // A word's heap index plus one is a leading 1 followed by its symbols.
        int leading=1;
        while(2*leading<=word+1) leading*=2;
        for(int i=0;i<1024;i++) {
            int prediction;
            if(lazy && slot[i]<0) {
                const U *t=pool+12*i+1;
                int h=0;
                for(int bit=leading/2;bit;bit/=2) h=t[2*h+bool((word+1)&bit)];
                prediction=(t[10]>>h)&1;
                single++;
            } else prediction=rows[slot[i]][word];
            loss[i]+=prediction!=y;
        }
    }
    if(updated) std::copy(loss,loss+1024,updated);
    stats[0]=filled;
    stats[1]=single;
    stats[2]=sizeof(rows);
    return int(std::min_element(loss,loss+1024)-loss);
}

extern "C" int select186(int lazy,const U *pool,Answer answer,int *trace,int *stats) {
    return lazy ? run<true>(pool,answer,trace,stats) : run<false>(pool,answer,trace,stats);
}

extern "C" int extend189(const U *pool,Answer answer,int *trace,int *stats,U *updated) {
    return run<true,8,56>(pool,answer,trace,stats,updated);
}

extern "C" int extend194(const U *pool,Answer answer,int *trace,int *stats,U *updated) {
    return run<true,8,56,true>(pool,answer,trace,stats,updated);
}

extern "C" int extend195(const U *pool,Answer answer,int *trace,int *stats,U *updated,U *used) {
    return run<true,8,56>(pool,answer,trace,stats,updated,used);
}

extern "C" int select196(int lazy,const U *pool,Answer answer,int *trace,int *stats) {
    return lazy ? run<true,8>(pool,answer,trace,stats) : run<false,8>(pool,answer,trace,stats);
}

extern "C" int extend206(const U *pool,Answer answer,int *trace,int *stats,U *updated) {
    return run<true,3,48>(pool,answer,trace,stats,updated);
}

extern "C" int extend210(const U *pool,Answer answer,int *trace,int *stats,U *updated,const int *prior) {
    for(int i=0;i<16;i++) if(prior[i]<1 || prior[i]>1153) return -4;
    return run<true,8,56,false,true>(pool,answer,trace,stats,updated,nullptr,prior);
}

extern "C" int extend211(const U *pool,Answer answer,int *trace,int *stats,U *updated,const int *prior,int mode) {
    if(mode==3) return run<true,8,56,true,false,3>(pool,answer,trace,stats,updated);
    for(int i=0;i<48;i++) if(prior[i]<1 || prior[i]>1153) return -4;
    if(mode==0) return extend210(pool,answer,trace,stats,updated,prior);
    if(mode==1) return run<true,8,56,false,false,1>(pool,answer,trace,stats,updated,nullptr,prior);
    if(mode==2) return run<true,8,56,false,false,2>(pool,answer,trace,stats,updated,nullptr,prior);
    return -5;
}
