#include "r285.cpp"

extern "C" int weighted286(const U *pool, Answer answer, int *trace, int *stats, U *updated) {
    return run<true,3,40,true>(pool,answer,trace,stats,updated);
}
