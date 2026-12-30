#include "r371.cpp"

extern "C" int acquire372D(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<12,true>(bank,order,ask,factors,prefix,weight,count);
}
