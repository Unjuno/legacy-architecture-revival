#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef float vec __attribute__((vector_size(16)));
void indexed(const uint8_t *,const char *,unsigned,uint8_t *);
void learned(const vec *,const char *,unsigned,uint8_t *);

int main(int argc,char **argv) {
    if (argc!=2) return 1;
    int hard = argv[1][0]=='H';
    size_t width = hard ? 9 : 144;
    uint8_t *models = malloc(256*width);
    char input[67*64], line[256];
    uint8_t output[64];
    if (!models || fread(models,width,256,stdin)!=256) return 2;
    for (int i=0;i<256;i++) {
        if (fread(input,1,sizeof input,stdin)!=sizeof input) return 3;
        if (hard) indexed(models+i*width,input,67,output);
        else learned((const vec *)(models+i*width),input,67,output);
        if (fwrite(output,1,sizeof output,stdout)!=sizeof output) return 4;
    }
    FILE *f=fopen("/proc/self/status","r");
    if (!f) return 5;
    while (fgets(line,sizeof line,f)) {
        unsigned long peak;
        if (sscanf(line,"VmHWM: %lu",&peak)==1) {
            fprintf(stderr,"%lu\n",peak);
            fclose(f);
            free(models);
            return 0;
        }
    }
    return 6;
}
