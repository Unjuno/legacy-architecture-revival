// Compress the R511 ranking subject to the R512 co-occurrence constraints.
#include "closures_r511.hpp"
#include <algorithm>
#include <bitset>
#include <cassert>
#include <vector>
constexpr int N=693;
struct Record {
    int rank[24];
    bool live[24]{};
};
Record rows[N];
bitset<N> lower[24][N];
int level[24][N];
map<unsigned,int> ids;

int main(){
    for(int j=0;j<N;j++){
        unsigned key;
        cin>>key;
        ids[key]=j;
        for(auto& r:rows[j].rank){cin>>r; assert(cin && r>=0 && r<N);}
    }
    auto collect=[](Row,const auto& keys,int count,int budget){
        Record* r[28];
        for(int i=0;i<count;i++) r[i]=&rows[ids.at(keys[i])];
        for(int a=0;a<24;a++){
            int threshold=-1,n=0,opt[28];
            for(int i=0;i<count;i++){
                int v=r[i]->rank[a];
                if(keys[i]>>24&1) opt[n++]=v;
                else threshold=max(threshold,v);
            }
            if(n>budget){
                nth_element(opt,opt+budget,opt+n,greater<int>());
                threshold=max(threshold,opt[budget]);
            }
            for(int i=0;i<count;i++){
                int v=r[i]->rank[a];
                if(v<threshold) continue;
                r[i]->live[a]=true;
                for(int j=0;j<count;j++){
                    int w=r[j]->rank[a];
                    if(w<v) lower[a][v].set(w);
                }
            }
        }
    };
    visit(0,{},collect);
    assert(valid==735918);
    for(int a=0;a<24;a++){
        bitset<N> live;
        for(auto& r:rows) if(r.live[a]) live.set(r.rank[a]);
        for(int v=0;v<N;v++) if(live[v]){
            level[a][v]=1;
            for(int w=0;w<v;w++) if(lower[a][v][w])
                level[a][v]=max(level[a][v],1+level[a][w]);
        }
    }
    auto score=[](int i,int a){
        return rows[i].live[a]?level[a][rows[i].rank[a]]:0;
    };
    total=valid=0;
    auto verify=[&](Row,const auto& keys,int count,int budget){
        int ix[28];
        for(int i=0;i<count;i++) ix[i]=ids.at(keys[i]);
        for(int a=0;a<24;a++) for(int i=0;i<count;i++){
            int v=rows[ix[i]].rank[a],h=0;
            for(int j=0;j<count;j++) if(rows[ix[j]].rank[a]>v){
                if(!(keys[j]>>24&1)){h=29;break;}
                ++h;
            }
            if(h>budget) continue;
            int winner=score(ix[i],a);
            assert(winner>0);
            for(int j=0;j<count;j++){
                int w=rows[ix[j]].rank[a];
                if(w<v) assert(score(ix[j],a)<winner);
                if(w==v) assert(score(ix[j],a)==winner);
            }
        }
    };
    visit(0,{},verify);
    assert(valid==735918);
    for(auto [key,i]:ids){
        cout<<key;
        for(int a=0;a<24;a++) cout<<" "<<score(i,a);
        cout<<"\n";
    }
}
