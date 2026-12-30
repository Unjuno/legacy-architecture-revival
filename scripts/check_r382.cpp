// Compare every vectorized lookup against direct scalar traversal.
#include "r314.cpp"
int main() {
    using namespace transposed;
    int fixed[24];
    for(int& q:fixed) if(!(cin>>q)) return 1;
    size_t bytes=build314(fixed);
    size_t checks=0;
    for(size_t j=0;j<items.size();j+=32) {
        const Byte* base=endpoints.data()+(j/width)*Partial::columns*width+j%width;
        for(int q=0;q<511;q++) {
            alignas(32) Byte found[32];
            _mm256_store_si256(reinterpret_cast<__m256i*>(found),Partial::load(base,q));
            for(int lane=0;lane<32 && j+lane<items.size();lane++) {
                int h=0;
                const auto& t=items[j+lane].t;
                for(int bit=30-__builtin_clz(unsigned(q+1));bit>=0;bit--)
                    h=t[2*h+(((q+1)>>bit)&1)];
                if(found[lane]!=h) {
                    cerr<<"Mismatch at graph "<<j+lane<<" query "<<q<<"\n";
                    return 2;
                }
                ++checks;
            }
        }
    }
    cout<<checks<<" "<<bytes<<"\n";
}
