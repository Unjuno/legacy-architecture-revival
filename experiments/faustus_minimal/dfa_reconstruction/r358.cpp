#include "r350.cpp"

// Trusted R358 inputs: full permutation, prefix indicators and positive priorities.
extern "C" int acquire358(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,int* used) {
    int sizes[12];
    for(int j=0;j<9;j++) if(factors[j]<1 || factors[j]>1000000) return -1;
    for(int j=0;j<511;j++) if(unsigned(order[j])>=511 || unsigned(used[j])>1) return -1;
    return acquire_lazy<true,false,512,true>(1024,bank,order,511,12,ask,sizes,
                                            used,nullptr,nullptr,factors);
}
