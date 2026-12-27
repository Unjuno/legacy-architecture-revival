// Non-majority bank. Decode one leading symbol and 23 triples per word.
static int triples237(const uint8_t *p,const char *input,uint8_t *out) {
    int n=p[0];
    uint8_t next[16][40];
    int64_t w[16],total=0;
    for(int i=0;i<n;i++) {
        const uint8_t *t=p+2+19*i;
        for(int j=0;j<10;j++) if(t[j]>=5) return -1;
        if(t[10]>=32) return -1;
        for(int j=0;j<40;j++)
            next[i][j]=t[2*t[2*t[j/4]+((j/2)&1)]+(j&1)];
        memcpy(w+i,t+11,8);
        if(w[i]<1 || w[i]>2213314919066161LL) return -1;
        total+=w[i];
    }
    for(int base=0;base<64;base+=8) {
        uint8_t codes[24][8];
        for(int k=0;k<8;k++) {
            const char *in=input+(base+k)*70;
            unsigned lead=(unsigned char)*in++-'a';
            if(lead>1) return -2;
            codes[0][k]=lead;
            for(int j=1;j<=23;j++,in+=3) {
                unsigned a=(unsigned char)in[0]-'a';
                unsigned b=(unsigned char)in[1]-'a';
                unsigned c=(unsigned char)in[2]-'a';
                if((a|b|c)>1) return -2;
                codes[j][k]=4*a+2*b+c;
            }
        }
        int64_t margin[8]={0},remaining=total;
        unsigned first[8];
        for(int i=0;i<n;i++) {
            const uint8_t *t=p+2+19*i;
            unsigned h[8];
            for(int k=0;k<8;k++) h[k]=t[codes[0][k]];
            for(int j=1;j<=23;j++)
                for(int k=0;k<8;k++) h[k]=next[i][8*h[k]+codes[j][k]];
            remaining-=w[i];
            int done=1;
            for(int k=0;k<8;k++) {
                unsigned yes=(t[10]>>h[k])&1;
                if(!i) first[k]=yes;
                margin[k]+=yes?w[i]:-w[i];
                int64_t v=margin[k];
                if(v>remaining || (v==remaining && first[k])) out[base+k]=1;
                else if(v< -remaining || (v== -remaining && !first[k])) out[base+k]=0;
                else done=0;
            }
            if(done) break;
        }
    }
    return 0;
}
