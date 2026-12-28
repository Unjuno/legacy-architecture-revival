#include "r360.cpp"

// Same contract as acquire360, plus count of materialized prediction rows.
// Final winner is independently selected by select348 in both paths.
template<int batch> static int acquire_batch(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    vector<Byte> votes;
    votes.reserve(1024*512);
    int costs[1024]={},done[1024]={},slot[1024]={};
    int queries[48],answers[48],lengths[48];
    int floor=*min_element(weight,weight+9);
    for(int j=0;j<36;j++) {
        queries[j]=prefix[2*j];
        answers[j]=prefix[2*j+1];
        lengths[j]=31-__builtin_clz(unsigned(queries[j]+1));
    }
    for(int step=0;step<12;step+=batch) {
        int best=INT_MAX-7624,n=0;
        for(;n<1024;n++) {
            const auto* r=bank+12*n;
            if(r[0]*floor>best+7624) break;
            int& c=costs[n];
            if(c>best+7624) continue;
            int& j=done[n];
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
        int yes[512]={},total=0;
        for(int i=0;i<n;i++) {
            int gap=costs[i]-best;
            if(gap>7624) continue;
            if(!slot[i]) {
                const auto* r=bank+12*i;
                Byte h[511]={};
                slot[i]=int(votes.size())+1;
                votes.resize(votes.size()+512);
                auto* v=votes.data()+slot[i]-1;
                for(int q=0;q<511;q++) {
                    if(q) h[q]=r[1+2*h[(q-1)/2]+(q-1)%2];
                    v[q]=(r[11]>>h[q])&1;
                }
            }
            int mass=int(lround(1024*exp(-gap/1000.0)));
            total+=mass;
            const auto* v=votes.data()+slot[i]-1;
            for(int q=0;q<512;q++) yes[q]+=mass*v[q];
        }
        for(int offset=0;offset<batch;offset++) {
        long long high=-1;
        int idx=-1;
        for(int j=0;j<475;j++) {
            int q=order[j];
            if(q<0) continue;
            int len=31-__builtin_clz(unsigned(q+1));
            long long score=1LL*yes[q]*(total-yes[q])*factors[len];
            if(score>high) {high=score; idx=j;}
        }
        int q=order[idx];
        order[idx]=-1;
        queries[36+step+offset]=q;
        lengths[36+step+offset]=31-__builtin_clz(unsigned(q+1));
        answers[36+step+offset]=ask(q);
        }
    }
    *count=int(votes.size()/512);
    return 0;
}

extern "C" int acquire361(const uint8_t* bank,int* order,int (*ask)(int),
                          const int* factors,const int* prefix,const int* weight,int* count) {
    return acquire_batch<1>(bank,order,ask,factors,prefix,weight,count);
}
