#include "r365.cpp"

extern "C" int acquire371B(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<4>(bank,order,ask,factors,prefix,weight,count);
}

extern "C" int acquire371F(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<12>(bank,order,ask,factors,prefix,weight,count);
}
