#include <stdint.h>

int vote188(int,const uint8_t *,const char *,uint8_t *);

int stream289(int arm,const uint8_t *model,const char *input,uint8_t *out) {
    for (int i=0;i<16;i++) {
        int status=vote188(arm,model,input+4480*i,out+64*i);
        if (status) return status;
    }
    return 0;
}
