#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

int classify5(const uint8_t *,const char *,unsigned,uint8_t *);
typedef float vec __attribute__((vector_size(16)));

int soft5(const float *model,const char *input,unsigned length,uint8_t *output) {
    vec rows[10];
    for(int i=0;i<10;i++) memcpy(&rows[i],model+5*i,sizeof(vec));
    for(int i=0;i<64;i++) {
        vec x = {1,0,0,0};
        float y = 0;
        for(unsigned j=0;j<length;j++) {
            unsigned s=(unsigned char)*input++ - 'a';
            if(s>1) return -2;
            const vec *w=rows+5*s;
            const float *v=model+25*s+4;
            vec next=((x[0]*w[0]+x[1]*w[1])+(x[2]*w[2]+x[3]*w[3]))+y*w[4];
            y=((x[0]*v[0]+x[1]*v[5])+(x[2]*v[10]+x[3]*v[15]))+y*v[20];
            x=next;
        }
        const float *a=model+50;
        output[i]=((x[0]*a[0]+x[1]*a[1])+(x[2]*a[2]+x[3]*a[3]))+y*a[4]>=0.5f;
    }
    return 0;
}

#ifdef MEASURE
#ifdef R234
enum { models=256, length=70 };
#else
enum { models=128, length=69 };
#endif
int main(int argc,char **argv) {
    if(argc!=2) return 1;
    int soft=argv[1][0]=='S'||argv[1][0]=='A';
    size_t width=soft?220:11;
    uint8_t *data=malloc(width*models),output[64];
    char input[length*64],line[256];
    if(!data || fread(data,width,models,stdin)!=models) return 2;
    for(int i=0;i<models;i++) {
        if(fread(input,1,sizeof input,stdin)!=sizeof input) return 3;
        uint8_t *model=data+width*i;
        if(soft?soft5((const float *)model,input,length,output):classify5(model,input,length,output)) return 4;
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
