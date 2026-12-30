#include <algorithm>
#include <array>
#include <vector>
#include <cstdint>
using namespace std;
using Table = array<uint8_t,10>;
struct Node {
    Table t{};
    int seen=1, prior=0, score=0;
};
struct Item {
    Table t;
    int mask, loss;
};

static bool minimal(const Table &t,int mask) {
    unsigned h[5], next[5];
    for(int i=0;i<5;i++) h[i]=(mask>>i)&1;
    for(int shift:{1,3,7}) {
        for(int i=0;i<5;i++)
            next[i]=(h[i]&1)|(h[t[2*i]]<<1)|(h[t[2*i+1]]<<(1+shift));
        copy(next,next+5,h);
    }
    for(int i=0;i<5;i++) for(int j=0;j<i;j++) if(h[i]==h[j]) return false;
    return true;
}

extern "C" int scheduled(int flags,const int *trace,const int *cost,uint8_t *out,int *counts) {
    vector<Node> active(1), next;
    vector<Item> items;
    int symbols[40][8],len[40]={};
    for(int i=0;i<40;i++) {
        int q=trace[2*i];
        if(q<0 || q>510 || unsigned(trace[2*i+1])>1) return -1;
        while(q) {symbols[i][len[i]++]=(q-1)%2; q=(q-1)/2;}
    }
    for(int j=0;j<10;j++) {
        next.clear();
        counts[j]=0;
        for(const Node& node:active) for(int v=0;v<=min(4,node.seen);v++) {
            Node child=node;
            child.t[j]=v;
            child.seen+=v==node.seen;
            if(j<9 && (j+1)/2>=child.seen) continue;
            counts[j]++;
            child.prior+=cost[5*j+v];
            int n[5][2]={}, missing=0;
            for(int i=0;i<40;i++) {
                int state=0;
                for(int k=len[i]-1;k>=0;k--) {
                    int edge=2*state+symbols[i][k];
                    if(edge>j) {state=-1;break;}
                    state=child.t[edge];
                }
                if(state<0) missing++;
                else n[state][trace[2*i+1]]++;
            }
            if(j<9) {
                int score=missing;
                for(auto &row:n) score+=4*min(row[0],row[1]);
                child.score=1000*score+child.prior;
                next.push_back(child);
            } else {
                for(int a=1;a<=30;a++) {
                    int loss=0;
                    for(int s=0;s<5;s++) loss+=n[s][1-((a>>s)&1)];
                    items.push_back({child.t,a,loss});
                }
            }
        }
        if(j==9) break;
        sort(next.begin(),next.end(),[](const Node& a,const Node& b){
            return a.score!=b.score?a.score<b.score:a.t<b.t;
        });
        size_t width=(flags & (1<<(j+1))) ? 768 : 256;
        if(next.size()>width) next.resize(width);
        active.swap(next);
    }
    sort(items.begin(),items.end(),[](const Item& a,const Item& b){
        if(a.loss!=b.loss) return a.loss<b.loss;
        return a.t!=b.t?a.t<b.t:a.mask<b.mask;
    });
    int k=0;
    for(const auto& x:items) if(minimal(x.t,x.mask)) {
        *out++=x.loss;
        for(auto v:x.t) *out++=v;
        *out++=x.mask;
        if(++k==1024) break;
    }
    return k;
}

extern "C" int beam(const int *trace,const int *cost,uint8_t *out,int *counts) {
    return scheduled(0,trace,cost,out,counts);
}
