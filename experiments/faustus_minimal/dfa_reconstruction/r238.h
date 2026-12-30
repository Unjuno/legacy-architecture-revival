// Unit transitions composed for one request. No persistent auxiliary table.
static int single238(const uint8_t *t,const char *input,uint8_t *out) {
    for(int i=0;i<10;i++) if(t[i]>=5) return -1;
    if(t[10]>=32) return -1;
    uint8_t next[40];
    for(int j=0;j<40;j++)
        next[j]=t[2*t[2*t[j/4]+((j/2)&1)]+(j&1)];
    for(int base=0;base<64;base+=8) {
        unsigned h[8];
        for(int k=0;k<8;k++) {
            unsigned x=(unsigned char)input[(base+k)*70]-'a';
            if(x>1) return -2;
            h[k]=t[x];
        }
        for(int j=1;j<70;j+=3) {
            for(int k=0;k<8;k++) {
                const char *p=input+(base+k)*70+j;
                unsigned a=(unsigned char)p[0]-'a';
                unsigned b=(unsigned char)p[1]-'a';
                unsigned c=(unsigned char)p[2]-'a';
                if((a|b|c)>1) return -2;
                h[k]=next[8*h[k]+4*a+2*b+c];
            }
        }
        for(int k=0;k<8;k++) out[base+k]=(t[10]>>h[k])&1;
    }
    return 0;
}
