#include "check245.cpp"

// Replay every probe error using a fixed integer scale and scalar DFA walks.
extern "C" void verify246(const Byte tables[][11], const Byte *loss, int n,
                          const Byte *words, int *errors) {
    int64_t powers[13]={1};
    for(int k=1;k<=12;k++) powers[k]=19*powers[k-1];
    Byte labels[1024];
    for(int j=0;j<256;j++) {
        int64_t score=0;
        for(int i=0;i<n;i++) {
            labels[i]=accept(tables[i],words+70*j,70);
            score+=(2*labels[i]-1)*powers[12-(loss[i]-loss[0])];
        }
        int y=score==0 ? labels[0] : score>0;
        for(int i=0;i<n;i++) errors[i]+=labels[i]!=y;
    }
}
