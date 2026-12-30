// Packed bank layout and input contract as in vote188. Counts are for untimed replay.
static int word_vote(const uint8_t *p,const char *input,uint8_t *out,uint8_t *counts) {
    if(!p[0] || p[0]>16 || p[1]>1) return -1;
    if(p[1]) {
        if(counts) memset(counts,1,64);
        return classify5(p+2,input,70,out);
    }
    int64_t weights[16], total=0;
    for(int i=0;i<p[0];i++) {
        const uint8_t *t=p+2+19*i;
        for(int j=0;j<10;j++) if(t[j]>=5) return -1;
        if(t[10]>=32) return -1;
        memcpy(weights+i,t+11,8);
        if(weights[i]<1 || weights[i]>2213314919066161LL) return -1;
        total+=weights[i];
    }
    for(int k=0;k<64;k++,input+=70) {
        int64_t margin=0, remaining=total;
        unsigned first=0;
        for(int i=0;i<p[0];i++) {
            const uint8_t *t=p+2+19*i;
            unsigned h=0;
            for(int j=0;j<70;j++) {
                unsigned symbol=(unsigned char)input[j]-'a';
                if(symbol>1) return -1;
                h=t[2*h+symbol];
            }
            unsigned yes=(t[10]>>h)&1;
            if(!i) first=yes;
            margin+=yes?weights[i]:-weights[i];
            remaining-=weights[i];
            // Resolve ties toward the first table even at exact equality.
            if(margin>remaining || (margin==remaining && first)) out[k]=1;
            else if(margin < -remaining || (margin == -remaining && !first)) out[k]=0;
            else continue;
            if(counts) counts[k]=i+1;
            break;
        }
    }
    return 0;
}

int count198(const uint8_t *p,const char *input,uint8_t *out,uint8_t *counts) {
    return word_vote(p,input,out,counts);
}
