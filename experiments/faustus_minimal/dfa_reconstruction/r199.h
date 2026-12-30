// Build temporary length-two transitions for this request only.
static int pairs(int arm,const uint8_t *p,const char *input,uint8_t *out) {
    uint8_t next[16][20], accept[16];
    int64_t w[16], total=0;
    int n=1;
    if(arm=='t') {
        if(!p[0] || p[0]>16 || p[1]>1) return -1;
        if(!p[1]) n=p[0];
        p+=2;
    }
    for(int i=0;i<n;i++) {
        const uint8_t *t=p+19*i;
        for(int j=0;j<10;j++) if(t[j]>=5) return -1;
        if(t[10]>=32) return -1;
        accept[i]=t[10];
        for(int j=0;j<20;j++) next[i][j]=t[2*t[j/2]+(j%2)];
        w[i]=1;
        if(n>1) memcpy(w+i,t+11,8);
        if(w[i]<1 || w[i]>2213314919066161LL) return -1;
        total+=w[i];
    }
    for(int k=0;k<64;k++,input+=70) {
        uint8_t codes[35];
        for(int j=0;j<35;j++) {
            unsigned a=(unsigned char)input[2*j]-'a';
            unsigned b=(unsigned char)input[2*j+1]-'a';
            if((a|b)>1) return -1;
            codes[j]=2*a+b;
        }
        int64_t margin=0, remaining=total;
        unsigned first=0;
        for(int i=0;i<n;i++) {
            unsigned h=0;
            for(int j=0;j<35;j++) h=next[i][4*h+codes[j]];
            unsigned yes=(accept[i]>>h)&1;
            if(!i) first=yes;
            margin+=yes?w[i]:-w[i];
            remaining-=w[i];
            if(margin>remaining || (margin==remaining && first)) out[k]=1;
            else if(margin < -remaining || (margin == -remaining && !first)) out[k]=0;
            else continue;
            break;
        }
    }
    return 0;
}
