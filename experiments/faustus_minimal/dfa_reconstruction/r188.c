#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

int classify5(const uint8_t *,const char *,unsigned,uint8_t *);

#ifdef R199
#define R198
#include "r199.h"
#endif
#ifdef R198
#define R197
#include "r198.h"
#endif

#ifdef R236
#include "r236.h"
#ifdef R238
#include "r238.h"
#endif
#endif
// Packed banks are produced and validated offline. Weight sums fit int64.
int vote188(int arm,const uint8_t *p,const char *input,uint8_t *out) {
#ifdef R236
#ifdef R238
    if(arm=='d'||arm=='c') return single238(p,input,out);
    if(arm=='J') {
        if(!p[0] || p[0]>16 || p[1]>1) return -1;
        return p[1] ? single238(p+2,input,out) : triples237(p,input,out);
    }
#endif
    if(arm=='G'||arm=='I'||arm=='P'||arm=='D'||arm=='C') return interleaved236(arm,p,input,out);
#endif
#ifdef R199
    if(arm=='A') arm=p[1]?'T':'t';
    if(arm=='d'||arm=='c'||arm=='t') return pairs(arm,p,input,out);
#endif
#ifdef R198
    if(arm=='T') return word_vote(p,input,out,NULL);
    if(arm=='B') arm='T';
#endif
    if(arm=='D'||arm=='C') return classify5(p,input,70,out);
    if((arm!='T'&&arm!='U')||!p[0]||p[0]>16||p[1]>1) return -1;
    if(arm=='T'&&p[1]) return classify5(p+2,input,70,out);
#ifdef R197
    int64_t remaining=0;
    if(arm=='T') for(int i=0;i<p[0];i++) {
        int64_t w;
        memcpy(&w,p+2+19*i+11,8);
        if(w<1||w>2213314919066161LL) return -1;
        remaining+=w;
    }
#endif
    int64_t margin[64]={};
    uint8_t votes[64];
    for(int i=0;i<p[0];i++) {
        const uint8_t *t=p+2+19*i;
        int64_t w;
        memcpy(&w,t+11,8);
        if(w<1||w>2213314919066161LL) return -1;
        if(classify5(t,input,70,votes)) return -1;
        if(!i) memcpy(out,votes,64);
        for(int k=0;k<64;k++) margin[k]+=votes[k]?w:-w;
#ifdef R197
        if(arm=='T' && i+1<p[0]) {
            remaining-=w;
            int k=0;
            for(;k<64;k++) {
                // Equality is safe only when a final tie preserves this sign.
                if(margin[k]>remaining || margin[k]<-remaining) continue;
                if(margin[k]==remaining && out[k]) continue;
                if(margin[k]==-remaining && !out[k]) continue;
                break;
            }
            if(k==64) break;
        }
#endif
    }
    for(int k=0;k<64;k++) if(margin[k]) out[k]=margin[k]>0;
    return 0;
}
#ifdef MEASURE
#ifdef R197
#define MODELS 256
#else
#define MODELS 128
#endif
int main(int argc,char **argv) {
    if(argc!=2) return 1;
    int arm=argv[1][0];
    size_t width=(arm=='C'||arm=='D'||arm=='c'||arm=='d')?11:306;
    uint8_t *data=malloc(width*MODELS),output[64];
    char input[70*64],line[256];
    if(!data || fread(data,width,MODELS,stdin)!=MODELS) return 2;
    for(int i=0;i<MODELS;i++) {
        if(fread(input,1,sizeof input,stdin)!=sizeof input) return 3;
        if(vote188(arm,data+width*i,input,output)) return 4;
        if(fwrite(output,1,64,stdout)!=64) return 5;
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
