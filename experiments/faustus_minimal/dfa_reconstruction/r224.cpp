#include "r223.cpp"

namespace transposed {
constexpr size_t bytes224=((topology_count+width-1)/width)*width*511;
static vector<Byte> packed;

// Portable 14-byte records. No compiler padding is serialized.
extern "C" Byte* records224(int write) {
    packed.resize(14*topology_count);
    if(write) {
        if(items.size()!=topology_count) return nullptr;
        for(size_t i=0;i<items.size();i++) {
            auto p=packed.data()+14*i;
            copy(items[i].t.begin(),items[i].t.end(),p);
            for(int j=0;j<4;j++) p[10+j]=Byte(items[i].valid>>(8*j));
        }
    }
    return packed.data();
}

extern "C" Byte* endpoints224() {
    endpoints.resize(bytes224);
    return endpoints.data();
}

extern "C" size_t unpack224(int full) {
    if(!items.empty() || packed.size()!=14*topology_count ||
       (full && endpoints.size()!=bytes224)) return 0;
    items.resize(topology_count);
    for(size_t i=0;i<items.size();i++) {
        auto p=packed.data()+14*i;
        copy(p,p+10,items[i].t.begin());
        items[i].valid=0;
        for(int j=0;j<4;j++) items[i].valid|=uint32_t(p[10+j])<<(8*j);
        if((items[i].valid&0x80000001U) || *max_element(p,p+10)>4) return 0;
    }
    vector<Byte>().swap(packed);
    if(!full) {
        endpoints.resize(bytes224);
        for(size_t i=0;i<items.size();i+=width) {
            auto dest=endpoints.data()+i*511;
            size_t n=min(width,items.size()-i);
            for(int q=1;q<511;q++) {
                auto parent=dest+((q-1)/2)*width;
                auto row=dest+q*width;
                for(size_t j=0;j<n;j++)
                    row[j]=items[i+j].t[2*parent[j]+(q-1)%2];
            }
        }
    }
    return endpoints.capacity()+sizeof(Item)*items.capacity();
}
}
