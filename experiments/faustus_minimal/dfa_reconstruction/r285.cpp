#include "r240.cpp"

extern "C" int three285(const U *pool, Answer answer, int *trace, int *stats, U *updated) {
    return run<true,3,40>(pool,answer,trace,stats,updated);
}
