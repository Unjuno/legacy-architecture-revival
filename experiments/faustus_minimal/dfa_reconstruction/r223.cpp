#include "r222.cpp"

namespace transposed {
// Bit m denotes acceptance mask m. Propagate distinguishability for
// suffixes of lengths 0 through 3, sufficient for five states.
static uint32_t valid_masks(const array<Byte,10>& t) {
    constexpr uint32_t states[]={0xaaaaaaaaU,0xccccccccU,0xf0f0f0f0U,0xff00ff00U,0xffff0000U};
    uint32_t pairs[2][5][5]={};
    for(int i=0;i<5;i++) for(int j=0;j<5;j++)
        pairs[0][i][j]=states[i]^states[j];
    for(int k=0;k<3;k++) {
        auto &src=pairs[k%2], &dst=pairs[1-k%2];
        for(int i=0;i<5;i++) for(int j=0;j<5;j++)
            dst[i][j]=src[i][j] | src[t[2*i]][t[2*j]] | src[t[2*i+1]][t[2*j+1]];
    }
    uint32_t result=0x7ffffffeU;
    for(int i=0;i<5;i++) for(int j=0;j<i;j++) result&=pairs[1][i][j];
    return result;
}

constexpr size_t topology_count=160675;

static void append(const Graph& g,uint32_t valid) {
    size_t j=items.size();
    assert(j<topology_count);
    items.push_back(Item{g.t,valid});
    auto col=endpoints.data()+(j/width)*511*width+j%width;
    for(int q=0;q<511;q++) col[q*width]=g.endpoint[q];
}

static void direct(Graph& g,int pos,int seen) {
    if(pos==10) {
        if(seen!=5) return;
        for(int q=1;q<511;q++)
            g.endpoint[q]=g.t[2*g.endpoint[(q-1)/2]+(q-1)%2];
        append(g,valid_masks(g.t));
        return;
    }
    if(pos/2>=seen) return;
    for(int v=0;v<=min(seen,4);v++) {
        g.t[pos]=v;
        direct(g,pos+1,max(seen,v+1));
    }
}

extern "C" size_t build223(int fast) {
    if(!items.empty() || !graphs.empty()) return 0;
    items.reserve(topology_count);
    endpoints.resize(((topology_count+width-1)/width)*511*width);
    Graph g;
    if(fast) direct(g,0,1);
    else {
        auto emit=[](const Graph& row) {
            uint32_t valid=0;
            for(int m:row.masks) valid|=1u<<m;
            append(row,valid);
        };
        enumerate_graphs(g,0,1,emit);
    }
    assert(items.size()==topology_count);
    return endpoints.capacity()+items.capacity()*sizeof(Item);
}

extern "C" int audit223() {
    if(graphs.size()!=items.size() || items.size()!=topology_count) return -1;
    for(size_t j=0;j<items.size();j++) {
        uint32_t valid=0;
        for(int m:graphs[j].masks) valid|=1u<<m;
        if(items[j].t!=graphs[j].t || items[j].valid!=valid) return -2;
        for(int q=0;q<511;q++)
            if(endpoints[((j/width)*511+q)*width+j%width]!=graphs[j].endpoint[q]) return -3;
    }
    return int(items.size());
}
}
