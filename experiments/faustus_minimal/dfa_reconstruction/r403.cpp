#define R403_LIBRARY
#include "r401.cpp"

// Always solve the full objective. Only observed rows determine the objective.
// A repeated observation with zero weight pads the legacy fixed-size arrays.
extern "C" int solve403(int n,const int* trace,const int* w,const uint8_t* bank,
                        uint8_t* out,int cap,int* cost) {
    assert(n==42 || n==47 || n==48);
    Search s;
    Search::Slot slots[128]={};
    s.slots=slots;
    int padded[96];
    for(int j=0;j<48;j++) {
        int k=j<n ? j : 0;
        padded[2*j]=trace[2*k];
        padded[2*j+1]=trace[2*k+1];
        s.q[j]=trace[2*k]+1;
        s.y[j]=trace[2*k+1];
        s.w[j]=j<n ? w[31-__builtin_clz(unsigned(s.q[j]))] : 0;
    }
    // A duplicated positive-weight row in this upper bound is conservative.
    int loss[1024];
    losses(bank,padded,w,loss);
    s.best=1+*min_element(loss,loss+1024);
    s.visit(0,1);
    *cost=s.best-1;
    int size=int(s.ties.size());
    for(int i=0;i<min(size,cap);i++)
        copy_n(s.ties[i].begin(),11,out+11*i);
    return size;
}
