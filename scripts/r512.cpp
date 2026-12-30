// Compare mandatory and removable competitors for every candidate type.
#include "closures_r511.hpp"
#include <algorithm>
#include <cassert>
struct Entry {unsigned key; unsigned short ranks[24]; bool live[24];};
int main(){
    map<unsigned,Entry> data;
    for(unsigned i=0;i<693;i++){
        unsigned key;
        cin>>key;
        Entry& item=data[key];
        item.key=key;
        for(auto& r:item.ranks) cin>>r;
        assert(cin);
    }
    auto analyze=[&](Row,const auto& keys,int count,int budget){
        Entry* candidates[28];
        int removable[28],fixed[28];
        int nr=0,nf=0;
        for(int j=0;j<count;j++){
            candidates[j]=&data.at(keys[j]);
            if(keys[j]>>24&1) removable[nr++]=j;
            else fixed[nf++]=j;
        }
        assert(count>=14);
        for(int a=0;a<24;a++){
            int best=-1;
            for(int j=0;j<nf;j++) best=max(best,int(candidates[fixed[j]]->ranks[a]));
            int opt[28];
            for(int j=0;j<nr;j++) opt[j]=candidates[removable[j]]->ranks[a];
            if(nr>budget){
                sort(opt,opt+nr,greater<int>());
                best=max(best,opt[budget]);
            }
            for(int j=0;j<count;j++){
                int score=candidates[j]->ranks[a];
                int higher=0;
                for(int k=0;k<count;k++) if(candidates[k]->ranks[a]>score){
                    if(!(keys[k]>>24&1)){higher=29;break;}
                    ++higher;
                }
                assert((higher<=budget)==(score>=best));
                if(higher<=budget) candidates[j]->live[a]=true;
            }
        }
    };
    visit(0,{},analyze);
    cout<<total<<" "<<valid<<"\n";
    for(const auto& pair:data){
        cout<<pair.first;
        for(bool v:pair.second.live) cout<<" "<<v;
        cout<<"\n";
    }
}
