// Untimed replay only. Count every native table execution without changing the benchmark.
#include "dfa5.c"
static unsigned calls;
static int counted(const uint8_t *t,const char *input,unsigned length,uint8_t *out) {
    ++calls;
    return classify5(t,input,length,out);
}
#define classify5 counted
#define R197
#include "r188.c"

int prefix197(const uint8_t *bank,const char *input,uint8_t *out) {
    calls=0;
    if(vote188('T',bank,input,out)) return -1;
    return (int)calls;
}
