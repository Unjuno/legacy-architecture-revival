#include <type_traits>
#include "r185.cpp"
#include <immintrin.h>

namespace transposed {
constexpr size_t width=256;
struct Item {
    array<Byte,10> t;
    uint32_t valid;
};
static vector<Byte> endpoints;
static vector<Item> items;

extern "C" size_t transpose222(int release) {
    if(graphs.empty() || !items.empty()) return 0;
    items.resize(graphs.size());
    endpoints.resize(((graphs.size()+width-1)/width)*511*width);
    for(size_t j=0;j<graphs.size();++j) {
        const Graph& g=graphs[j];
        items[j].t=g.t;
        items[j].valid=0;
        for(int m:g.masks) items[j].valid|=1u<<m;
        auto dest=endpoints.data()+(j/width)*511*width+j%width;
        for(int q=0;q<511;++q) dest[q*width]=g.endpoint[q];
    }
    if(release) vector<Graph>().swap(graphs);
    return endpoints.capacity()+sizeof(Item)*items.capacity();
}

extern "C" size_t baseline_bytes() {
    size_t n=graphs.capacity()*sizeof(Graph);
    for(const auto& g:graphs) n+=g.masks.capacity()*sizeof(int);
    return n+groups.capacity()*sizeof(Group)+masks.capacity()*sizeof(Panel)+sizeof(panel);
}

template<bool parallel, bool conserve, bool instrument=false, int observations=40, class Layout=void, bool weighted=false, bool panel_check=false, bool sparse=false, bool profile=false, int panel_mode=0>
static int scan222(const int *trace,Byte *out,int *stats,const int *weights=nullptr) {
    if(items.empty()) return -1;
    static_assert(!panel_check || (conserve && !weighted && observations==36));
    int panel_ones=0;
#ifdef R394
    int by_sign[24];
    if constexpr(panel_mode) {
        static_assert(panel_check && Layout::cached==24 && Layout::columns==68);
        int zero=0,one=23;
        for(int i=0;i<24;i++) {
            assert(unsigned(trace[2*i])<511 && Layout::direct_col[trace[2*i]]==111+i);
            by_sign[trace[2*i+1] ? one-- : zero++]=i;
        }
    }
#endif
    if constexpr(panel_check) {
        stats[3]=stats[4]=0;
        for(int i=0;i<24;i++) panel_ones+=trace[2*i+1];
    }
    int offset[observations],total=0,mass=0;
    __m256i signs[observations];
    for(int i=0;i<observations;i++) {
        if(unsigned(trace[2*i])>=511 || unsigned(trace[2*i+1])>1) return -2;
        offset[i]=trace[2*i]*width;
        int w=weighted ? weights[31-__builtin_clz(unsigned(trace[2*i]+1))] : 1;
        if(w<1 || w>3) return -2;
        mass+=w;
        total+=w*trace[2*i+1];
        signs[i]=_mm256_set1_epi8(w*(2*trace[2*i+1]-1));
    }
    array<vector<uint32_t>,observations*(weighted?3:1)+1> bins;
    int cutoff=mass,kept=0,visits=0;
    const auto ids=_mm256_setr_epi8(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,
                                    16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31);
    if constexpr(instrument) stats[1]=stats[2]=0;
    for(size_t j=0;j<items.size();j+=32) {
        constexpr int columns=[](){
            if constexpr(is_void_v<Layout>) return 511;
            else return Layout::columns;
        }();
        const Byte* base=endpoints.data()+(j/width)*columns*width+j%width;
        __m256i d[5]={};
        auto update=[&](int i) {
            __m256i v;
            if constexpr(is_void_v<Layout>)
                v=_mm256_loadu_si256(reinterpret_cast<const __m256i*>(base+offset[i]));
            else v=Layout::load(base,trace[2*i]);
            for(int s=0;s<(conserve?4:5);s++) {
                auto equal=_mm256_cmpeq_epi8(v,_mm256_set1_epi8(s));
                d[s]=_mm256_sub_epi8(d[s],_mm256_and_si256(equal,signs[i]));
            }
        };
        unsigned active=~0u;
        bool narrow=false;
        if constexpr(panel_check) {
            ++stats[3];
#ifdef R394
            if constexpr(panel_mode) {
                auto load_panel=[&](int i) {
                    int col=111+i;
                    auto x=_mm256_loadu_si256((const __m256i*)(base+(col/2)*width));
                    if(col&1) x=_mm256_srli_epi16(x,4);
                    return _mm256_and_si256(x,_mm256_set1_epi8(15));
                };
                if constexpr(panel_mode==1) {
                    for(int i=0;i<24;i++) {
                        auto v=load_panel(i);
                        for(int s=0;s<4;s++) {
                            auto eq=_mm256_cmpeq_epi8(v,_mm256_set1_epi8(s));
                            d[s]=_mm256_sub_epi8(d[s],_mm256_and_si256(eq,signs[i]));
                        }
                    }
                } else {
                    for(int i=0;i<24-panel_ones;i++) {
                        auto v=load_panel(by_sign[i]);
                        for(int s=0;s<4;s++)
                            d[s]=_mm256_sub_epi8(d[s],_mm256_cmpeq_epi8(v,_mm256_set1_epi8(s)));
                    }
                    for(int i=24-panel_ones;i<24;i++) {
                        auto v=load_panel(by_sign[i]);
                        for(int s=0;s<4;s++)
                            d[s]=_mm256_add_epi8(d[s],_mm256_cmpeq_epi8(v,_mm256_set1_epi8(s)));
                    }
                }
            } else
#endif
            for(int i=0;i<24;i++) update(i);
            auto unseen=_mm256_set1_epi8(24-2*panel_ones);
            auto partial=_mm256_set1_epi8(panel_ones);
            for(int s=0;s<4;s++) {
                unseen=_mm256_sub_epi8(unseen,d[s]);
                partial=_mm256_add_epi8(partial,_mm256_min_epi8(d[s],_mm256_setzero_si256()));
            }
            partial=_mm256_add_epi8(partial,_mm256_min_epi8(unseen,_mm256_setzero_si256()));
            if(kept>=1024) active=_mm256_movemask_epi8(_mm256_cmpgt_epi8(
                    _mm256_set1_epi8(cutoff),partial));
            if constexpr(sparse || profile) {
                if(items.size()-j<32) active&=(1u<<(items.size()-j))-1;
                if constexpr(profile) ++stats[5+__builtin_popcount(active)];
                narrow=sparse && __builtin_popcount(active)<=2;
            }
            if(!active) {
                ++stats[4];
                continue;
            }
            if(!narrow) for(int i=24;i<observations;i++) update(i);
        } else {
            for(int i=0;i<observations;i++) update(i);
        }
        if constexpr(conserve) {
            auto sum=_mm256_add_epi8(_mm256_add_epi8(d[0],d[1]),_mm256_add_epi8(d[2],d[3]));
            int balance=narrow ? 24-2*panel_ones : mass-2*total;
            d[4]=_mm256_sub_epi8(_mm256_set1_epi8(balance),sum);
        }
        // d = zeros minus ones. Predicting all zeros costs total.
        __m256i bound=_mm256_set1_epi8(total);
        alignas(32) int8_t delta[5][32];
        for(int s=0;s<5;s++) {
            bound=_mm256_add_epi8(bound,_mm256_min_epi8(d[s],_mm256_setzero_si256()));
            _mm256_store_si256(reinterpret_cast<__m256i*>(delta[s]),d[s]);
        }
        unsigned lanes=_mm256_movemask_epi8(_mm256_cmpgt_epi8(
            _mm256_set1_epi8(cutoff+(kept<1024)),bound));
        if constexpr(sparse) {
            if(narrow) {
                lanes=active;
                for(unsigned left=active;left;left&=left-1) {
                    int lane=__builtin_ctz(left);
                    const Byte* col=base+lane;
                    auto scalar=[&](int k) {
#ifdef R382_PACKED
                        return (col[(k/2)*width]>>(4*(k%2)))&15;
#else
                        return int(col[k*width]);
#endif
                    };
                    for(int i=24;i<36;i++) {
                        int q=trace[2*i],k=Layout::direct_col[q];
                        if(k<0) k=31+5*((q+1)&15)+scalar(((q+1)>>4)-1);
                        delta[scalar(k)][lane]+=1-2*trace[2*i+1];
                    }
                    int lower=total;
                    for(int st=0;st<5;st++) lower+=min(0,int(delta[st][lane]));
                    if(lower>=cutoff) lanes&=~(1u<<lane);
                }
            }
        }
        while(lanes) {
            int lane=__builtin_ctz(lanes);
            lanes&=lanes-1;
            if(j+lane>=items.size()) break;
            ++visits;
            unsigned bits=items[j+lane].valid;
            if constexpr(instrument) stats[1]+=__builtin_popcount(bits);
            using Loss=std::conditional_t<parallel,int8_t,int>;
            alignas(32) Loss loss[32];
            if constexpr(parallel) {
                auto values=_mm256_set1_epi8(total);
                for(int s=0;s<5;s++) {
                    auto flag=_mm256_set1_epi8(1<<s);
                    auto on=_mm256_cmpeq_epi8(_mm256_and_si256(ids,flag),flag);
                    auto shift=_mm256_set1_epi8(delta[s][lane]);
                    values=_mm256_add_epi8(values,_mm256_and_si256(shift,on));
                }
                _mm256_store_si256(reinterpret_cast<__m256i*>(loss),values);
                auto limit=_mm256_set1_epi8(cutoff+(kept<1024));
                bits&=_mm256_movemask_epi8(_mm256_cmpgt_epi8(limit,values));
            } else {
                loss[0]=total;
                for(int m=1;m<31;m++) loss[m]=loss[m&(m-1)]+delta[__builtin_ctz(m)][lane];
            }
            if constexpr(instrument) stats[2]+=__builtin_popcount(bits);
            for(;bits;bits&=bits-1) {
                int m=__builtin_ctz(bits),k=loss[m];
                if(k>cutoff || bins[k].size()==1024) continue;
                bins[k].push_back(uint32_t((j+lane)*32+m));
                ++kept;
                while(cutoff && kept-int(bins[cutoff].size())>=1024) {
                    kept-=bins[cutoff].size();
                    --cutoff;
                }
            }
        }
    }
    stats[0]=visits;
    int n=0;
    for(int k=0;k<=cutoff;k++) for(auto code:bins[k]) {
        *out++=k;
        for(Byte x:items[code>>5].t) *out++=x;
        *out++=code&31;
        if(++n==1024) return n;
    }
    return n;
}

extern "C" int decode222(const int *trace,Byte *out,int *stats) {
    return scan222<false,false>(trace,out,stats);
}
}
