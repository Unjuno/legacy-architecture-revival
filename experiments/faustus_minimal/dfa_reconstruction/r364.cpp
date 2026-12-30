#include "r361.cpp"
static thread_local int blocks,skipped;
extern "C" int blocks364() { return blocks; }
extern "C" int skipped364() { return skipped; }
extern "C" int decode364(int n,const int* trace,Byte* out,int* stats) {
    using namespace transposed;
    if(n!=36) return -1;
    int result=scan222<true,true,false,36,Partial,false,true>(trace,out,stats);
    blocks=stats[3];
    skipped=stats[4];
    return result;
}
