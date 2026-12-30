#include <algorithm>
#include <cstdint>
#include <chrono>
#include <limits>

using Byte=uint8_t;
static int count(int x) {return __builtin_popcount(x);}
static int pack(int a,int b,int c) {return a|(b<<3)|(c<<6);}

// Each cut is a four-bit column with its high bit normalized to zero.
static int split(int mask,int group) {
    int first=0;
    for(int c=1;c<=7;c++) if(mask&(1<<(c-1))) {
        if(!first) first=c;
        if((group&c) && (group&~c)) return c;
    }
    return first;
}

static int greedy(int mask) {
    int a=0;
    for(int c=1;c<=7;c++) if(mask&(1<<(c-1))) {
        if(!a) a=c;
        if(count(c)==2) {a=c;break;}
    }
    return pack(a,split(mask,15^a),split(mask,a));
}

static int search(int mask) {
    int best=0,code=0;
    for(int a=1;a<=7;a++) if(mask&(1<<(a-1)))
    for(int b=1;b<=7;b++) if(mask&(1<<(b-1)))
    for(int c=1;c<=7;c++) if(mask&(1<<(c-1))) {
        int left=15^a;
        int score=2+int((left&b)&&(left&~b))+int((a&c)&&(a&~c));
        if(score>best) {best=score;code=pack(a,b,c);}
    }
    return code;
}

static int linear(int mask,const double *w) {
    int code=0;
    for(int j=0;j<3;j++) {
        double best=-std::numeric_limits<double>::infinity();
        int id=0;
        for(int c=0;c<7;c++) if(mask&(1<<c)) {
            const double *row=w+8*(7*j+c);
            double score=row[7];
            for(int k=0;k<7;k++) score+=row[k]*((mask>>k)&1);
            if(score>best) {best=score;id=c+1;}
        }
        code|=id<<(3*j);
    }
    return code;
}

static int encode(const Byte *t,int *ids) {
    Byte states[4][511]={};
    int mask=0;
    for(int q=0;q<511;q++) {
        int col=0;
        for(int i=0;i<4;i++) {
            auto table=t+11*i;
            if(q) states[i][q]=table[2*states[i][(q-1)/2]+((q-1)%2)];
            col=2*col+((table[10]>>states[i][q])&1);
        }
        int cut=col>=8 ? 15^col : col;
        if(!cut || (mask&(1<<(cut-1)))) continue;
        ids[cut]=q|(int(col>=8)<<9);
        mask|=1<<(cut-1);
        if(mask==127) break;
    }
    return mask;
}

extern "C" uint64_t bench(int mode,int full,int n,int repeats,const Byte *inputs,
                           const uint16_t *lut,const double *w,uint32_t *out) {
    using Clock=std::chrono::steady_clock;
    auto start=Clock::now();
    for(int r=0;r<repeats;r++) for(int i=0;i<n;i++) {
        int ids[8]={};
        int mask=full ? encode(inputs+44*i,ids) : inputs[i];
        int code=mode==0 ? lut[mask] : mode==1 ? greedy(mask) :
                 mode==2 ? search(mask) : linear(mask,w);
        if(full) {
            int a=ids[code&7],b=ids[(code>>3)&7],c=ids[(code>>6)&7];
            if(a>>9) std::swap(b,c);
            code=(a&511)|((b&511)<<9)|((c&511)<<18);
        }
        out[r*n+i]=code;
    }
    return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
}
