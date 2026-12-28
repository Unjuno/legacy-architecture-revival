// Standalone constructor. No catalogue or external solver.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <sstream>
using namespace std;
using Table=array<int,11>;
#ifdef R401
#include <vector>
#endif
struct Search {
#ifdef R401
    vector<Table> ties;
#endif
    Table t{},winner{};
    int q[48],y[48],w[48],best=1000000000,visited=0,leaves=0;
    bool minimal(int mask) const {
        int label[5];
        for(int i=0;i<5;i++) label[i]=(mask>>i)&1;
        for(int j=0;j<3;j++) {
            int next[5];
            for(int i=0;i<5;i++) next[i]=(label[i]&1)|(label[t[2*i]]<<1)|
                (label[t[2*i+1]]<<(1<<(j+1)));
            copy_n(next,5,label);
        }
        for(int i=0;i<5;i++) for(int j=0;j<i;j++) if(label[i]==label[j]) return false;
        return true;
    }
#ifdef R391
    struct Pending { int stamp,weight[2]; };
    Pending* pending=nullptr;
#ifdef R392
    struct Slot { Pending group; unsigned key; };
    Slot* slots=nullptr;
    Pending& lookup(unsigned key) {
        if(!slots) return pending[key];
        unsigned i=(key*2654435769u)>>25;
        while(slots[i].group.stamp==visited && slots[i].key!=key)
            i=(i+1)&127;
        slots[i].key=key;
        return slots[i].group;
    }
#endif
#endif
    void visit(int pos,int seen) {
        ++visited;
        int count[2][5]={},bound=0;
        for(int j=0;j<48;j++) {
            int h=0,b=30-__builtin_clz(unsigned(q[j]));
            for(;b>=0;b--) {
                int k=2*h+((q[j]>>b)&1);
                if(k>=pos) break;
                h=t[k];
            }
            if(b>=0) {
#ifdef R391
#ifdef R392
                if(pending || slots) {
#else
                if(pending) {
#endif
                    // Include the leading sentinel to distinguish suffix lengths.
                    int start=1<<(b+1);
                    int key=h*512+start+(q[j]&(start-1));
#ifdef R392
                    Pending& g=lookup(key);
#else
                    Pending& g=pending[key];
#endif
                    if(g.stamp!=visited) g={visited,{0,0}};
                    int& own=g.weight[y[j]];
                    int opposing=g.weight[1-y[j]];
                    bound-=min(own,opposing);
                    own+=w[j];
                    bound+=min(own,opposing);
                    if(bound>=best) return;
                }
#endif
                continue;
            }
            int& a=count[y[j]][h];
            int other=count[1-y[j]][h];
            bound-=min(a,other);
            a+=w[j];
            bound+=min(a,other);
            if(bound>=best) return;
        }
        if(pos<10) {
            if(pos/2>=seen) return;
            for(int k=0;k<=min(seen,4);k++) {
                int n=max(seen,k+1);
                if(n+9-pos<5) continue;
                t[pos]=k;
                visit(pos+1,n);
            }
            return;
        }
        assert(seen==5);
        ++leaves;
        for(int m=1;m<31;m++) {
            int cost=0;
            for(int i=0;i<5;i++) cost+=count[1-((m>>i)&1)][i];
            if(cost<best && minimal(m)) {
#ifdef R401
                if(cost+1<best) ties.clear();
                best=cost+1;
                t[10]=m;
                ties.push_back(t);
#else
                best=cost;
                winner=t;
                winner[10]=m;
#endif
            }
        }
    }
};
#ifndef R367_LIBRARY
int main() {
    for(int i=0;i<128;i++) {
        Search s;
        for(int j=0;j<48;j++) {
            cin>>s.q[j]>>s.y[j]>>s.w[j];
            assert(cin && unsigned(s.q[j])<511 && unsigned(s.y[j])<2 && s.w[j]>0 && s.w[j]<10000);
            ++s.q[j];
        }
        auto tick=chrono::steady_clock::now();
        s.visit(0,1);
        auto elapsed=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-tick);
        cout<<elapsed.count()<<" "<<s.visited<<" "<<s.leaves<<" "<<s.best;
        for(auto v:s.winner) cout<<" "<<v;
        cout<<"\n";
    }
    ifstream f("/proc/self/status");
    string line;
    while(getline(f,line)) if(line.find("VmHWM:")==0) {
        cout<<sizeof(Search)<<" "<<line.substr(6)<<"\n";
        return 0;
    }
    return 1;
}

#endif
