#include "r186.cpp"

extern "C" int select232(int lazy,const U *pool,Answer answer,int *trace,int *stats) {
    return lazy ? run<true,4>(pool,answer,trace,stats) : run<false,4>(pool,answer,trace,stats);
}
