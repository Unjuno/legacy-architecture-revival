#include "r340.cpp"

namespace transposed {
extern "C" int reopen345(const int *trace, Byte *out, int *stats) {
    return scan222<true,true,false,48,Partial>(trace,out,stats);
}
}
