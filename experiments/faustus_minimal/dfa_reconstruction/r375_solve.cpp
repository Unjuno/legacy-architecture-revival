#define R367_LIBRARY
#include "r367.cpp"
extern "C" int solve375(const int* trace,const int* weights,unsigned char* out) {
    Search s;
    for(int j=0;j<48;++j) {
        s.q[j]=trace[2*j]+1;
        s.y[j]=trace[2*j+1];
        if(unsigned(s.q[j]-1)>=511 || unsigned(s.y[j])>=2) return -1;
        s.w[j]=weights[31-__builtin_clz(unsigned(s.q[j]))];
    }
    s.visit(0,1);
    copy_n(s.winner.begin(),11,out);
    return s.best;
}
