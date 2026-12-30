#include "r185.cpp"

extern "C" int refresh48(const int *trace, Byte *out, int *stats) {
    if (masks.empty()) return -2;
    for (int i=0; i<24; ++i) if (trace[2*i]!=panel[i]) return -2;
    fill(stats,stats+6,0);
    return run<true,true,true,48>(trace,out,stats,masks.data());
}
