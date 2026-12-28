#include <cassert>
// Compare degenerate and moving sign boundaries on the full packed index.
#include "r364.cpp"
int main() {
    using namespace transposed;
    int panel[24],trace[72]={},stats[8]={};
    for(int i=0;i<36;i++) {
        trace[2*i]=i*13;
        if(i<24) panel[i]=trace[2*i];
    }
    assert(build314(panel)>0);
    Byte baseline[12288],direct[12288],grouped[12288];
    for(int n=0;n<=24;n++) {
        for(int i=0;i<36;i++) trace[2*i+1]=i<24 ? (i*7%24<n) : ((n+i)&1);
        assert(decode364(36,trace,baseline,stats)==1024);
        assert((scan222<true,true,false,36,Partial,false,true,false,false,1>(trace,direct,stats)==1024));
        assert((scan222<true,true,false,36,Partial,false,true,false,false,2>(trace,grouped,stats)==1024));
        assert(equal(baseline,baseline+12288,direct));
        assert(equal(baseline,baseline+12288,grouped));
    }
}
