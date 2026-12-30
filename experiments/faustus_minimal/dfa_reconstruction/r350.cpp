#include "r340.cpp"
#include "r348_score.cpp"

extern "C" int acquire350(const uint8_t* bank,int* order,int (*ask)(int),const int* factors) {
    int sizes[12];
    for(int j=0;j<9;j++) if(factors[j]<1 || factors[j]>1000000) return -1;
    for(int j=0;j<475;j++) if(unsigned(order[j])>=511) return -1;
    return acquire_lazy<false,false,512,true>(1024,bank,order,475,12,ask,sizes,
                                             nullptr,nullptr,nullptr,factors);
}
