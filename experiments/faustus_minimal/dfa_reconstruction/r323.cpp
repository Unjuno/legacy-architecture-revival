#include "r314.cpp"

namespace transposed {
extern "C" int decode323(int n,const int* trace,Byte* out,int* stats) {
    switch(n) {
        case 32: return scan222<true,true,false,32,Partial>(trace,out,stats);
        case 36: return scan222<true,true,false,36,Partial>(trace,out,stats);
        case 40: return decode314(3,0,trace,out,stats);
        default: return -1;
    }
}
}
