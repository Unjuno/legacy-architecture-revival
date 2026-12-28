#define R367_LIBRARY
#include "r367.cpp"
using Byte=unsigned char;
#include "incumbent383.hpp"

int main() {
    Search s;
    for(int j=0;j<48;j++) {
        s.q[j]=1;
        s.y[j]=0;
        s.w[j]=1;
    }
    Byte row[]={0,1,1,2,2,3,3,4,4,0,0,1};
    assert(cost383(s,row)==48);
    row[1]=5;
    assert(cost383(s,row)==-1);
    row[1]=row[2]=0;
    assert(cost383(s,row)==-1);
    row[1]=row[2]=1;
    row[9]=row[10]=4; // every state except start rejects all suffixes
    assert(cost383(s,row)==-1);
    row[11]=31;
    assert(cost383(s,row)==-1);
}
