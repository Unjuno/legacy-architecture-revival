#include "r340.cpp"

extern "C" int acquire347(int n,const unsigned char* rows,int* order,int count,
                          int rounds,int (*ask)(int),int* sizes,const uint16_t* extra) {
    if(!extra || count>950 || rounds!=12) return -1;
    for(int j=0;j<count;++j)
        if(unsigned(order[j])>=986) return -1;
    return acquire_lazy<false,false,1024>(n,rows,order,count,rounds,ask,sizes,
                                         nullptr,nullptr,extra);
}
