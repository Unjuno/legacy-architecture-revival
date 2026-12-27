#include "r364.cpp"
extern "C" int graphs365() { return int(transposed::items.size()); }
extern "C" int decode365(int n,const int* trace,Byte* out,int* stats) {
    using namespace transposed;
    if(n!=36) return -1;
    return scan222<true,true,false,36,Partial,false,true,true>(trace,out,stats);
}
// Caller supplies 38 zeroed integers. Histogram indexes count valid passing lanes.
extern "C" int profile365(const int* trace,Byte* out,int* stats) {
    using namespace transposed;
    return scan222<true,true,false,36,Partial,false,true,false,true>(trace,out,stats);
}
