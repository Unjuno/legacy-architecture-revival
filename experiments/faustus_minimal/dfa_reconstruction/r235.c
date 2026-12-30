#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int classify5(const uint8_t *,const char *,unsigned,uint8_t *);
int soft5(const float *,const char *,unsigned,uint8_t *);

// S and K use one stored column per row and implicit unit coefficients.
int execute235(int arm,const void *model,const char *input,unsigned length,uint8_t *out) {
    const uint8_t *t=model;
    if(arm=='M') return soft5(model,input,length,out);
    if(arm=='D') return classify5(t,input,length,out);
    for(int i=0;i<10;++i) if(t[i]>=5) return -1;
    if(t[10]>=32) return -1;
    if(arm=='B') {
        for(int i=0;i<64;i+=8) {
            unsigned h[8]={0};
            for(unsigned j=0;j<length;j++) {
                for(int k=0;k<8;k++) {
                    unsigned s=(unsigned char)input[(size_t)(i+k)*length+j]-'a';
                    if(s>1) return -2;
                    h[k]=t[2*h[k]+s];
                }
            }
            for(int k=0;k<8;k++) out[i+k]=(t[10]>>h[k])&1;
        }
    } else if(arm=='K') {
        for(int i=0;i<64;i++) {
            unsigned h=0;
            for(unsigned j=0;j<length;j++) {
                unsigned s=(unsigned char)*input++-'a';
                if(s>1) return -2;
                h=t[5*s+h];
            }
            out[i]=(t[10]>>h)&1;
        }
    } else if(arm=='S') {
        for(int i=0;i<64;i++) {
            uint8_t x[5]={1};
            for(unsigned j=0;j<length;j++) {
                unsigned s=(unsigned char)*input++-'a';
                if(s>1) return -2;
                uint8_t next[5]={0};
                for(int k=0;k<5;k++) next[t[5*s+k]]+=x[k];
                memcpy(x,next,5);
            }
            out[i]=0;
            for(int k=0;k<5;k++) out[i]|=x[k]&((t[10]>>k)&1);
        }
    } else return -3;
    return 0;
}

#ifdef PEAK235
int main(int argc,char **argv) {
    if(argc!=2) return 1;
    int arm=argv[1][0];
    size_t width=arm=='M'?220:11;
    uint8_t *data=malloc(width*256),out[64];
    char input[64*70],line[256];
    if(!data || fread(data,width,256,stdin)!=256) return 2;
    for(int i=0;i<256;i++) {
        if(fread(input,1,sizeof input,stdin)!=sizeof input) return 3;
        if(execute235(arm,data+i*width,input,70,out)) return 4;
        if(fwrite(out,1,64,stdout)!=64) return 5;
    }
    FILE *f=fopen("/proc/self/status","r");
    if(!f) return 6;
    while(fgets(line,sizeof line,f)) {
        unsigned long peak;
        if(sscanf(line,"VmHWM: %lu",&peak)==1) {
            fprintf(stderr,"%lu\n",peak);
            fclose(f);
            free(data);
            return 0;
        }
    }
    return 7;
}
#endif
