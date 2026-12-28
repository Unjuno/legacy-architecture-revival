#define R401
#define R367_LIBRARY
#define R391
#define R392
#include "r367.cpp"
#include "r396.cpp"

#ifndef R403_LIBRARY
int main() {
    for(int i=0;i<384;i++) {
        int trace[96],w[9],loss[1024];
        uint8_t bank[12288];
        cin.read((char*)trace,sizeof trace);
        cin.read((char*)w,sizeof w);
        cin.read((char*)bank,sizeof bank);
        assert(cin);
        auto start=chrono::steady_clock::now();
        Search s;
        Search::Slot slots[128]={};
        s.slots=slots;
        losses(bank,trace,w,loss);
        s.best=1+*min_element(loss,loss+1024);
        for(int j=0;j<48;j++) {
            s.q[j]=trace[2*j]+1;
            s.y[j]=trace[2*j+1];
            s.w[j]=w[31-__builtin_clz(unsigned(s.q[j]))];
        }
        s.visit(0,1);
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        assert(!s.ties.empty());
        cout<<ns<<" "<<s.best-1<<" "<<s.ties.size();
        for(auto& t:s.ties) for(int v:t) cout<<" "<<v;
        cout<<"\n";
    }
}
#endif
