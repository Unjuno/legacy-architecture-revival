#include "r374.cpp"

extern "C" int rounds375(int midpoint,const uint8_t* bank,int* order,
                         int (*deliver)(int,const int*,int*),const int* factors,
                         const int* prefix,const int* weight) {
    int count;
    return midpoint ?
        acquire_batch<6,false,true,false,true>(bank,order,nullptr,factors,prefix,weight,&count,deliver) :
        acquire_batch<1,false,false,false,true>(bank,order,nullptr,factors,prefix,weight,&count,deliver);
}
