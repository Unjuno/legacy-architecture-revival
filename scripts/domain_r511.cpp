// Enumerate all naturally labelled partial orders, including redundant-edge choices.
#include <array>
#include <iostream>
#include <map>
using namespace std;
using Row=array<int,8>;
int pc(int x){return __builtin_popcount(unsigned(x));}
long long total,valid;
map<unsigned,Row> witness;
void visit(int n,Row in){
    if(n<8){
        for(int mask=0;mask<(1<<n);mask++){
            bool ok=true;
            for(int i=0;i<n;i++) if((mask>>i&1) && (in[i]&~mask)) ok=false;
            if(ok){in[n]=mask;visit(n+1,in);}
        }
        return;
    }
    ++total;
    Row out{},covers=in,s{};
    int edges=0,required=0;
    for(int j=0;j<8;j++){
        edges+=pc(in[j]);
        for(int i=0;i<j;i++) if(in[j]>>i&1){
            out[i]|=1<<j;
            covers[j]&=~in[i];
        }
        required+=pc(covers[j]);
    }
    if(edges<14 || required>14) return;
    ++valid;
    for(int i=0;i<8;i++) s[i]=pc(in[i])-pc(out[i]);
    for(int i=0;i<8;i++) for(int j=i+1;j<8;j++){
        int rel=in[j]>>i&1;
        if((covers[j]>>i&1) || (rel && edges==14)) continue;
        unsigned key=abs(s[i]-s[j])*16+rel;
        for(auto a:{in,out}){
            key=16*key+pc(a[i]|a[j]);
            key=16*key+pc(a[i]&a[j]);
            key=16*key+abs(pc(a[i])-pc(a[j]));
        }
        witness.emplace(key,in);
    }
}
int main(){
    visit(0,{});
    cout<<total<<" "<<valid<<" "<<witness.size()<<"\n";
    for(auto [key,row]:witness){
        cout<<key;
        for(int a:row) cout<<" "<<a;
        cout<<"\n";
    }
}
