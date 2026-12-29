#include <array>
#include <cassert>
#include <random>
using X=std::array<int,8>;
#include "graph_r529.hpp"

int main(){
    std::mt19937 rng(52900);
    for(int t=0;t<100000;t++){
        X g;
        for(int& row:g) row=rng()&255;
        X a=g;
        close_rows(a);
        for(int u=0;u<8;u++) for(int v=0;v<8;v++){
            X updated=a,reference=g;
            insert_edge(updated,u,v);
            reference[u]|=1<<v;
            close_rows(reference);
            assert(updated==reference);
        }
        auto in=transpose_rows(a);
        for(int i=0;i<8;i++){
            int seen=0,todo=g[i];
            while(todo){
                int j=__builtin_ctz(todo);
                seen|=1<<j;
                todo=(todo|g[j])&~seen;
            }
            assert(a[i]==seen);
            for(int j=0;j<8;j++) assert(((in[j]>>i)&1)==((seen>>j)&1));
        }
    }
}
