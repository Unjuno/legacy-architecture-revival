#include <type_traits>
#include "r223.cpp"

namespace transposed {
template<bool instrument>
static int dispatch(int mode,const int* trace,Byte* out,int* stats) {
    switch(mode) {
        case 0:return scan222<false,false,instrument>(trace,out,stats);
        case 1:return scan222<true,false,instrument>(trace,out,stats);
        case 2:return scan222<false,true,instrument>(trace,out,stats);
        case 3:return scan222<true,true,instrument>(trace,out,stats);
        default:return -3;
    }
}

extern "C" int decode225(int mode,int measure,const int* trace,Byte* out,int* stats) {
    return measure ? dispatch<true>(mode,trace,out,stats) : dispatch<false>(mode,trace,out,stats);
}
}
