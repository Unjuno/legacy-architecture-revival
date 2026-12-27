#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "r238.h"

int execute235(int,const void *,const char *,unsigned,uint8_t *);

// Trusted offline serialization, little endian. A zero count encodes
// a certified majority. Otherwise total weight precedes sorted records.
static int count(const uint8_t *p) { return p[0]+256*p[1]; }

static inline int wide(const uint8_t *p,const char *input,uint8_t *out,int lanes) {
    int n=count(p);
    if(!n) return single238(p+2,input,out);
    if(n>1024) return -1;
    int64_t total;
    memcpy(&total,p+2,8);
    if(total<1 || total>n*2213314919066161LL) return -1;
    uint8_t next[1024][40];
    int built=0;
    for(int base=0;base<64;base+=lanes) {
        uint8_t code[24][8];
        for(int k=0;k<lanes;k++) {
            const char *in=input+(base+k)*70;
            unsigned lead=(unsigned char)*in++-'a';
            if(lead>1) return -2;
            code[0][k]=lead;
            for(int j=1;j<24;j++,in+=3) {
                unsigned a=(unsigned char)in[0]-'a';
                unsigned b=(unsigned char)in[1]-'a';
                unsigned c=(unsigned char)in[2]-'a';
                if((a|b|c)>1) return -2;
                code[j][k]=4*a+2*b+c;
            }
        }
        int64_t margin[8]={0},remaining=total;
        unsigned first[8]={0};
        for(int i=0;i<n;i++) {
            const uint8_t *t=p+10+19*i;
            if(i==built) {
                for(int j=0;j<10;j++) if(t[j]>=5) return -1;
                if(t[10]>=32) return -1;
                for(int j=0;j<40;j++)
                    next[i][j]=t[2*t[2*t[j/4]+((j/2)&1)]+(j&1)];
                built++;
            }
            int64_t w;
            memcpy(&w,t+11,8);
            if(w<1 || w>remaining || w>2213314919066161LL) return -1;
            remaining-=w;
            unsigned h[8];
            for(int k=0;k<lanes;k++) h[k]=t[code[0][k]];
            for(int j=1;j<24;j++)
                for(int k=0;k<lanes;k++) h[k]=next[i][8*h[k]+code[j][k]];
            int done=1;
            for(int k=0;k<lanes;k++) {
                unsigned yes=(t[10]>>h[k])&1;
                if(!i) first[k]=yes;
                margin[k]+=yes?w:-w;
                int64_t v=margin[k];
                if(v>remaining || (v==remaining && first[k])) out[base+k]=1;
                else if(v< -remaining || (v== -remaining && !first[k])) out[base+k]=0;
                else done=0;
            }
            if(done) break;
            if(i+1==n) return -1;
        }
    }
    return 0;
}

int vote188(int arm,const uint8_t *p,const char *input,uint8_t *out) {
    if(arm=='G') return wide(p,input,out,1);
    if(arm=='J') return wide(p,input,out,8);
    if(arm=='d'||arm=='c') return single238(p,input,out);
    if(arm=='D'||arm=='C') return execute235('B',p,input,70,out);
    return -1;
}
#ifdef MEASURE
#ifndef PEAK_MODELS
#define PEAK_MODELS 256
#endif
int main(int argc,char **argv) {
    if(argc!=2) return 1;
    int arm=argv[1][0];
    uint8_t *models[PEAK_MODELS],out[64];
    char input[4480],line[256];
    for(int i=0;i<PEAK_MODELS;i++) {
        uint8_t header[2];
        if(fread(header,1,2,stdin)!=2) return 2;
        size_t width=11;
        if(arm=='G'||arm=='J') {
            int n=count(header);
            if(n>1024) return 3;
            width=n?10+19*n:13;
        }
        models[i]=malloc(width);
        if(!models[i]) return 4;
        memcpy(models[i],header,2);
        if(fread(models[i]+2,1,width-2,stdin)!=width-2) return 5;
    }
    for(int i=0;i<PEAK_MODELS;i++) {
        if(fread(input,1,sizeof input,stdin)!=sizeof input) return 6;
        if(vote188(arm,models[i],input,out)) return 7;
        if(fwrite(out,1,64,stdout)!=64) return 8;
    }
    FILE *f=fopen("/proc/self/status","r");
    if(!f) return 9;
    while(fgets(line,sizeof line,f)) {
        unsigned long peak;
        if(sscanf(line,"VmHWM: %lu",&peak)==1) {
            fprintf(stderr,"%lu\n",peak);
            return 0;
        }
    }
    return 10;
}
#endif
