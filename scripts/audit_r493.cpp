// Flat enumeration followed by bottom-up reduction, independent of R488.
#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using ll = long long;
using Wide = __int128;
int main() {
    int depth;
    cin >> depth;
    assert(depth==6 || depth==7);
    ll gain[1024],cost[1024];
    for(auto& a:gain) cin >> a;
    for(auto& a:cost) cin >> a;
    array<int,48> digits[26];
    for(int z=0;z<26;++z) for(auto& a:digits[z]) cin >> a;
    int n=1;
    for(int d=depth;d<10;++d) n*=26;
    vector<array<unsigned short,48>> suffix(n);
    for(int j=0;j<n;++j){
        int code=j;
        for(int d=9;d>=depth;--d,code/=26)
            for(int i=0;i<48;++i) suffix[j][i]+=digits[code%26][i]<<d;
    }
    vector<ll> scores(n);
    for(int row=0;row<(1<<depth);++row){
        int prefix[48];
        for(auto& a:prefix) cin >> a;
        assert(cin);
        for(int j=0;j<n;++j){
            Wide sum=0,top=0;
            for(int i=0;i<48;++i){
                int m=prefix[i]|suffix[j][i];
                sum+=cost[m];
                top=max(top,Wide(gain[m]));
            }
            scores[j]=max(Wide(0),top-99*sum);
        }
        for(int size=n;size>1;size/=26){
            for(int j=0;j<size;j+=26){
                ll best=0;
                for(int a=0;a<26;a+=2) best=max(best,scores[j+a]+scores[j+a+1]);
                scores[j/26]=best;
            }
        }
        cout<<scores[0]<<'\n';
    }
}
