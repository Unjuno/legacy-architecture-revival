#include "r373.cpp"

extern "C" int acquire374B(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<6>(bank,order,ask,factors,prefix,weight,count);
}

extern "C" int acquire374M(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<6,false,true>(bank,order,ask,factors,prefix,weight,count);
}

extern "C" int acquire374R(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<12,false,true,true>(bank,order,ask,factors,prefix,weight,count);
}
