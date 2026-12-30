// Exact refinement for at most five probes. Input is the R743 incidence matrix.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using Mask = std::uint64_t;
int size_of(Mask x) { return __builtin_popcountll(x); }
#ifdef LAST_BIT
constexpr int terminal = 2;
#else
constexpr int terminal = 1;
#endif
std::array<Mask,126> masks;
std::array<int,5> selected;
std::vector<int> ids;
bool separate(const Mask *cells,int n,int depth,int start) {
    if (!n) {
        std::fill(selected.begin(),selected.begin()+depth,0);
        return true;
    }
    if (!depth) return false;
    // Distinct d-bit signatures need at least one 1 for all but one
    // member and at least two for all but d+1 members of each cell.
    int needed=0;
    Mask active=0;
    for (int i=0;i<n;i++) {
        int count=size_of(cells[i]);
        if(count>(terminal<<depth)) return false;
        needed+=count-terminal+std::max(0,count-terminal*(depth+1));
        active|=cells[i];
    }
    int top[5]={};
    for(int j=start;j<(int)ids.size();j++){
        int value=size_of(active&masks[ids[j]]);
        for(int k=0;k<depth && value;k++) if(value>top[k]) std::swap(value,top[k]);
    }
    for(int k=0;k<depth;k++) needed-=top[k];
    if(needed>0) return false;
    for(int j=start;j<(int)ids.size();j++){
        Mask next[35];
        int used=0;
        bool changed=false;
        for(int i=0;i<n;i++){
            Mask a=cells[i]&masks[ids[j]], b=cells[i]^a;
            if(a && b) changed=true;
            if(size_of(a)>terminal) next[used++]=a;
            if(size_of(b)>terminal) next[used++]=b;
        }
        if(changed && separate(next,used,depth-1,j+1)){
            selected[depth-1]=ids[j];
            return true;
        }
    }
    return false;
}
int main(){
    for(auto &m:masks) if(!(std::cin>>m)) return 1;
    Mask cell;
    while(std::cin>>cell){
        ids.clear();
        for(int i=0;i<126;i++){
            Mask a=masks[i]&cell;
            if(!a || a==cell) continue;
            bool same=false;
            for(int j:ids) if(((masks[j]^a)&cell)==0 || ((masks[j]^a)&cell)==cell) same=true;
            if(!same) ids.push_back(i);
        }
        std::sort(ids.begin(),ids.end(),[cell](int i,int j){
            return size_of(masks[i]&cell)>size_of(masks[j]&cell);
        });
        if(separate(&cell,size_of(cell)>terminal,6-terminal,0)){
            for(int i=0;i<6-terminal;i++) std::cout<<selected[i]<<" ";
            std::cout<<"\n";
        } else std::cout<<"-\n";
    }
}
