// Internal scorer for trusted, validated R348 arrays in prefix-loss order.
#include <algorithm>
#include <climits>
#include <cstdint>

extern "C" int select348(const uint8_t* bank,const int* trace,
                         const int* weights,int* visits) {
    int floor = *std::min_element(weights,weights+9);
    if (floor<0 || *std::max_element(weights,weights+9)>INT_MAX/48) return -1;
    int lengths[48];
    for(int j=0;j<48;j++) {
        if(unsigned(trace[2*j])>=511 || unsigned(trace[2*j+1])>1) return -1;
        lengths[j]=31-__builtin_clz(unsigned(trace[2*j]+1));
    }
    int best=INT_MAX, winner=-1;
    *visits=0;
    for(int i=0;i<1024;i++) {
        const uint8_t* row=bank+i*12;
        if(row[0]*floor>=best) break;
        ++*visits;
        int loss=0;
        for(int j=0;j<48 && loss<best;j++) {
            int word=trace[2*j]+1, h=0;
            for(int bit=lengths[j]-1;bit>=0;bit--)
                h=row[1+2*h+((word>>bit)&1)];
            if(((row[11]>>h)&1)!=trace[2*j+1]) loss+=weights[lengths[j]];
        }
        if(loss<best) {best=loss; winner=i;}
    }
    return winner;
}
