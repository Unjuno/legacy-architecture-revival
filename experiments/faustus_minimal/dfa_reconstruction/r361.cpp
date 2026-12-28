#include "r360.cpp"
#include "pair_coverage.hpp"
#ifdef R393
#include "r393.hpp"
#endif
#ifdef R387
#include "r387.hpp"
#endif

// Same contract as acquire360, plus count of materialized prediction rows.
// Final winner is independently selected by select348 in both paths.
template<int batch, bool diverse=false, bool cover=false, bool reset=false, bool bulk=false, int limit=1024, int later=limit, int top=0, bool early=false, int reuse=0> static int acquire_batch(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count, int (*deliver)(int,const int*,int*)=nullptr, const int* predictions=nullptr) {
    vector<Byte> votes;
    static_assert(later>0 && later<=limit && limit>0 && limit<=1024);
    votes.reserve(limit*512);
    int costs[1024]={},done[1024]={},slot[1024]={};
    int queries[48],answers[48],lengths[48];
    int floor=*min_element(weight,weight+9);
    for(int j=0;j<36;j++) {
        queries[j]=prefix[2*j];
        answers[j]=prefix[2*j+1];
        lengths[j]=31-__builtin_clz(unsigned(queries[j]+1));
    }
    int base=0,correction[36],size=0;
    if constexpr(reuse) {
        int freq[9]={};
        for(int len=0;len<36;len++)
            for(int k=0;k<9;k++) freq[k]+=weight[lengths[len]]==weight[k];
        base=weight[max_element(freq,freq+9)-freq];
        for(int j=0;j<36;j++) if(weight[lengths[j]]!=base) correction[size++]=j;
    }
    for(int step=0;step<12;step+=batch) {
        int best=INT_MAX-7624,n=0;
        for(;n<(step ? later : limit);n++) {
            const auto* r=bank+12*n;
            if(r[0]*floor>best+7624) break;
            int& c=costs[n];
            if(c>best+7624) continue;
            int& j=done[n];
            if constexpr(reuse) if(!j) {
                c=r[0]*base;
                for(int i=0;i<size;i++) {
                    int u=correction[i],h=0,q=queries[u]+1;
                    for(int b=lengths[u]-1;b>=0;b--) h=r[1+2*h+((q>>b)&1)];
                    if(((r[11]>>h)&1)!=answers[u]) c+=weight[lengths[u]]-base;
                }
                j=36;
            }
            while(j<36+step && c<=best+7624) {
                int y;
                if(slot[n]) y=votes[slot[n]-1+queries[j]];
                else {
                    int h=0,q=queries[j]+1;
                    for(int b=lengths[j]-1;b>=0;b--) h=r[1+2*h+((q>>b)&1)];
                    y=(r[11]>>h)&1;
                }
                if(y!=answers[j]) c+=weight[lengths[j]];
                ++j;
            }
            if(c<best) best=c;
        }
        // Only completed rows within the vote window have nonzero mass.
        bool excluded387[early ? limit : 1]={};
        pair<int,int> cutoff{INT_MAX,INT_MAX};
        if constexpr(top>0) {
            static_assert(top<=limit && later==limit);
            if((early ? !step : step) && n>top) {
                pair<int,int> ranking[limit];
                for(int i=0;i<n;i++) ranking[i]={costs[i],i};
                nth_element(ranking,ranking+top-1,ranking+n);
                cutoff=ranking[top-1];
#ifdef R387
                if constexpr(early) if(predictions && cutoff.first<=best+7624) {
                    int below=0,ties=0;
                    for(int i=0;i<n;i++) {
                        below+=costs[i]<cutoff.first;
                        if(costs[i]==cutoff.first)
                            ranking[ties++]={disagreement387(bank+12*i,predictions),i};
                    }
                    sort(ranking,ranking+ties);
                    for(int j=top-below;j<ties;j++) excluded387[ranking[j].second]=true;
                    cutoff.second=INT_MAX;
                }
#endif
            }
        }
        PairCoverage pairs;
        static_assert(!cover || !diverse);
        static_assert(!reset || (cover && batch==12));
        int yes[512]={},total=0;
        for(int i=0;i<n;i++) {
            int gap=costs[i]-best;
            if constexpr(early) if(excluded387[i]) continue;
            if(gap>7624) continue;
            if constexpr(top>0) if(make_pair(costs[i],i)>cutoff) continue;
            if(!slot[i]) {
                const auto* r=bank+12*i;
                Byte h[511]={};
                slot[i]=int(votes.size())+1;
                votes.resize(votes.size()+512);
                auto* v=votes.data()+slot[i]-1;
#ifdef R393
                if constexpr(reuse==2) votes393(r,v);
                else
#endif
                for(int q=0;q<511;q++) {
                    if(q) h[q]=r[1+2*h[(q-1)/2]+(q-1)%2];
                    v[q]=(r[11]>>h[q])&1;
                }
            }
            int mass=int(lround(1024*exp(-gap/1000.0)));
            if constexpr(cover) {
                // Rows cached at earlier updates can now have zero mass.
                int row=(slot[i]-1)/512;
                if(row>=int(pairs.mass.size())) pairs.mass.resize(row+1);
                pairs.mass[row]=mass;
            }
            total+=mass;
            const auto* v=votes.data()+slot[i]-1;
            for(int q=0;q<512;q++) yes[q]+=mass*v[q];
        }
        // In the fixed batch all materialized rows have positive mass.
        static_assert(!diverse || batch==12);
        if constexpr(cover) pairs.initialize();
        bool deferred[511]={};
        for(int offset=0;offset<batch;offset++) {
            if constexpr(reset) {
                if(offset==6) pairs.initialize();
            }
            long long gains[511]={};
            if constexpr(cover) pairs.score(votes.data(),gains);
            long long high=-1, fallback=-1;
            int idx=-1, backup=-1;
            for(int j=0;j<475;j++) {
                int q=order[j];
                if(q<0) continue;
                int len=31-__builtin_clz(unsigned(q+1));
                long long score=1LL*yes[q]*(total-yes[q])*factors[len];
                if constexpr(cover) {
                    if(score>fallback) {fallback=score; backup=j;}
                    score=gains[q]*factors[len];
                    if(!score) continue;
                }
                if constexpr(diverse) {
                    if(score>fallback) {fallback=score; backup=j;}
                    if(deferred[q] || !yes[q] || yes[q]==total) continue;
                }
                if(score>high) {high=score; idx=j;}
            }
            if(idx<0) idx=backup;
            int q=order[idx];
            if constexpr(diverse) {
                for(int j=0;j<475;j++) {
                    int k=order[j];
                    if(k<0 || deferred[k]) continue;
                    if(yes[k]!=yes[q] && yes[k]!=total-yes[q]) continue;
                    int parity=votes[k]^votes[q];
                    size_t i=512;
                    while(i<votes.size() && (votes[i+k]^votes[i+q])==parity) i+=512;
                    deferred[k]=(i==votes.size());
                }
            }
            if constexpr(cover) pairs.split(votes.data(),q);
            order[idx]=-1;
            queries[36+step+offset]=q;
            lengths[36+step+offset]=31-__builtin_clz(unsigned(q+1));
            if constexpr(!bulk) answers[36+step+offset]=ask(q);
        }
        if constexpr(bulk) {
            if(deliver(batch,queries+36+step,answers+36+step)!=0) return -1;
        }
    }
    *count=int(votes.size()/512);
    return 0;
}

extern "C" int acquire361(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<1>(bank,order,ask,factors,prefix,weight,count);
}
