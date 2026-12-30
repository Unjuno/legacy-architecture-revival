// Exhaust all words through length eight by scalar execution from state zero.
#include "../experiments/faustus_minimal/dfa_reconstruction/r314.cpp"
#include <iostream>

int main() {
    using namespace transposed;
    int fixed[24];
    for(int &v:fixed) if(!(cin>>v)) return 1;
    if(!build314(fixed)) return 2;
    size_t checked=0;
    for(size_t j=0;j<items.size();j+=32) {
        auto base=endpoints.data()+(j/width)*Partial::columns*width+j%width;
        for(int v=1;v<=511;v++) {
            alignas(32) Byte result[32];
            _mm256_store_si256(reinterpret_cast<__m256i*>(result),Partial::load(base,v-1));
            for(int lane=0;lane<32 && j+lane<items.size();lane++) {
                int s=0;
                for(int bit=30-__builtin_clz(unsigned(v));bit>=0;bit--)
                    s=items[j+lane].t[2*s+((v>>bit)&1)];
                if(result[lane]!=s) return 3;
                ++checked;
            }
        }
    }
    cout<<"Verified "<<checked<<" endpoint values\n";
    return checked!=160675*511;
}
